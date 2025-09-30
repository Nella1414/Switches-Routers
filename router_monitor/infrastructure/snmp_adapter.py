"""Adaptador SNMP para routers (ejemplo simplificado).

Notas Cisco Catalyst 2960:
- CPU: preferir CISCO-PROCESS-MIB (cpmCPUTotal5sec.1), con fallback a OLD-CISCO-CPU-MIB
    (avgBusy5). Los índices pueden variar por plataforma.
- Temperatura: muchos 2960 NO exponen temperatura vía CISCO-ENVMON-MIB. Cuando existe,
    suele estar en ciscoEnvMonTemperatureStatusValue.<index>. Usamos el índice 1 por defecto.
    Si devuelve None, tu equipo probablemente no expone el sensor.
"""
from typing import Optional
from pysnmp.hlapi import (
    SnmpEngine, CommunityData, UdpTransportTarget, ContextData,
    ObjectType, ObjectIdentity, getCmd
)
from ..domain.ports import RouterMetricsProviderPort

# OIDs de ejemplo (ajustar según fabricante/modelo)
# CPU (preferencia: CISCO-PROCESS-MIB cpmCPUTotal5sec.1; fallback: OLD-CISCO-CPU-MIB avgBusy5)
CPU_OIDS = [
    '1.3.6.1.4.1.9.9.109.1.1.1.1.3.1',  # cpmCPUTotal5sec.1 (CISCO-PROCESS-MIB)
    '1.3.6.1.4.1.9.2.1.57.0',            # avgBusy5 (OLD-CISCO-CPU-MIB)
]

# Temperatura (CISCO-ENVMON-MIB) - puede no existir en algunos 2960
# ciscoEnvMonTemperatureStatusValue.<index>
TEMP_OIDS = [
    '1.3.6.1.4.1.9.9.13.1.3.1.3.1',     # sensor 1
]

UPTIME_OID = '1.3.6.1.2.1.1.3.0'

# Para ancho de banda podríamos usar ifInOctets / ifOutOctets de una interfaz específica.
# Nota: el índice .1 es a modo de ejemplo. Ajusta al ifIndex real de tu interfaz.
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
            # SNMP v2c
            CommunityData(self.community, mpModel=1),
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

    def _get_first_available(self, host: str, oids: list[str]) -> Optional[float]:
        """Prueba una lista de OIDs y retorna el primer valor disponible."""
        for oid in oids:
            val = self._get_single_value(host, oid)
            if val is not None:
                return val
        return None

    def get_cpu_usage(self, host: str) -> Optional[float]:
        # Devuelve porcentaje de uso de CPU si está disponible
        return self._get_first_available(host, CPU_OIDS)

    def get_temperature(self, host: str) -> Optional[float]:
        # Devuelve temperatura en °C si el equipo publica sensores (puede ser None en 2960)
        return self._get_first_available(host, TEMP_OIDS)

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
