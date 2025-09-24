"""Adaptador SNMP que implementa MetricsProviderPort.
Requiere pysnmp: pip install pysnmp
"""
from typing import Optional
from pysnmp.hlapi import (
    SnmpEngine, CommunityData, UdpTransportTarget, ContextData,
    ObjectType, ObjectIdentity, getCmd
)
from ..domain.ports import MetricsProviderPort

# OIDs de ejemplo (varían según modelo/fabricante del switch)
# CPU (Cisco 5s average): 1.3.6.1.4.1.9.2.1.57.0  (ejemplo)
# Temperature (Cisco): 1.3.6.1.4.1.9.2.1.58.0 (depende del equipo, a veces CISCO-ENVMON-MIB)
# Memory used / free: vendor specific; ejemplo genérico HOST-RESOURCES-MIB
# hrMemorySize: 1.3.6.1.2.1.25.2.2.0 (KB total)
# hrStorageTable (ram): 1.3.6.1.2.1.25.2.3.1
# System uptime: 1.3.6.1.2.1.1.3.0

CPU_OID = '1.3.6.1.4.1.9.2.1.57.0'
TEMP_OID = '1.3.6.1.4.1.9.2.1.58.0'
UPTIME_OID = '1.3.6.1.2.1.1.3.0'
# Ejemplo simple memoria: usaremos hrMemorySize (total) y un storage allocation para usado podría necesitar más queries.
# Para simplificar, se deja None o un mock.

class SNMPMetricsProvider(MetricsProviderPort):
    def __init__(self, community: str = 'public', port: int = 161, timeout: int = 2, retries: int = 1):
        self.community = community
        self.port = port
        self.timeout = timeout
        self.retries = retries

    def _get_single_value(self, host: str, oid: str) -> Optional[float]:
        iterator = getCmd(
            SnmpEngine(),
            CommunityData(self.community, mpModel=0),  # SNMPv1/v2c
            UdpTransportTarget((host, self.port), timeout=self.timeout, retries=self.retries),
            ContextData(),
            ObjectType(ObjectIdentity(oid))
        )
        errorIndication, errorStatus, errorIndex, varBinds = next(iterator)
        if errorIndication:
            return None
        if errorStatus:
            return None
        for varBind in varBinds:
            # varBind is a tuple (ObjectIdentity, value)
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
        # TODO: Implementar correctamente usando HOST-RESOURCES-MIB.
        return None

    def get_uptime(self, host: str) -> Optional[int]:
        val = self._get_single_value(host, UPTIME_OID)
        if val is None:
            return None
        # sysUpTime se reporta en centésimas de segundo
        return int(val / 100)
