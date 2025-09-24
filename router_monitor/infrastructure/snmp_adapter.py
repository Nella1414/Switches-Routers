"""Adaptador SNMP para routers (ejemplo simplificado)."""
from typing import Optional
from pysnmp.hlapi import (
    SnmpEngine, CommunityData, UdpTransportTarget, ContextData,
    ObjectType, ObjectIdentity, getCmd
)
from ..domain.ports import RouterMetricsProviderPort

# OIDs de ejemplo (ajustar según fabricante)
CPU_OID = '1.3.6.1.4.1.9.2.1.57.0'
TEMP_OID = '1.3.6.1.4.1.9.2.1.58.0'
UPTIME_OID = '1.3.6.1.2.1.1.3.0'
# Para ancho de banda podríamos usar ifInOctets / ifOutOctets de una interfaz específica.
IF_IN_OID = '1.3.6.1.2.1.2.2.1.10.1'   # ifInOctets.1
IF_OUT_OID = '1.3.6.1.2.1.2.2.1.16.1'  # ifOutOctets.1

class RouterSNMPMetricsProvider(RouterMetricsProviderPort):
    def __init__(self, community: str = 'public', port: int = 161, timeout: int = 2, retries: int = 1):
        self.community = community
        self.port = port
        self.timeout = timeout
        self.retries = retries

    def _get_single_value(self, host: str, oid: str) -> Optional[float]:
        iterator = getCmd(
            SnmpEngine(),
            CommunityData(self.community, mpModel=0),
            UdpTransportTarget((host, self.port), timeout=self.timeout, retries=self.retries),
            ContextData(),
            ObjectType(ObjectIdentity(oid))
        )
        errorIndication, errorStatus, errorIndex, varBinds = next(iterator)
        if errorIndication or errorStatus:
            return None
        for varBind in varBinds:
            try:
                return float(varBind[1])
            except Exception:
                return None
        return None

    def get_cpu_usage(self, host: str) -> Optional[float]:
        return self._get_single_value(host, CPU_OID)

    def get_temperature(self, host: str) -> Optional[float]:
        return self._get_single_value(host, TEMP_OID)

    def get_memory_usage(self, host: str) -> Optional[float]:
        return None

    def get_uptime(self, host: str) -> Optional[int]:
        val = self._get_single_value(host, UPTIME_OID)
        if val is None:
            return None
        return int(val / 100)

    def get_bandwidth_in(self, host: str) -> Optional[int]:
        # Valor absoluto de octetos acumulados; para bps real se debería tomar 2 muestras y calcular delta/tiempo.
        val = self._get_single_value(host, IF_IN_OID)
        return int(val) if val is not None else None

    def get_bandwidth_out(self, host: str) -> Optional[int]:
        val = self._get_single_value(host, IF_OUT_OID)
        return int(val) if val is not None else None
