"""Adaptador SNMP que implementa MetricsProviderPort.

Compatibilidad:
- pysnmp 4.x/6.x: usa pysnmp.hlapi con getCmd (sincrónico)
- pysnmp 7.x: usa pysnmp.hlapi.v1arch con get_cmd (asíncrono) y lo envuelve con asyncio.run

Nota: El usuario gestiona dependencias con UV, asegúrate de ejecutar dentro del entorno (Activate.ps1) o usar `uv run`.
"""
from typing import Optional, Tuple
import sys

from ..domain.ports import MetricsProviderPort

# Capa de compatibilidad con pysnmp
_USE_V1ARCH = False
try:
    # Ruta “clásica” (pysnmp 4.x/6.x)
    from pysnmp.hlapi import (
        SnmpEngine,
        CommunityData,
        UdpTransportTarget,
        ContextData,
        ObjectType,
        ObjectIdentity,
        getCmd,
    )

    def _snmp_get_tuple(
        community: "CommunityData",
        host: str,
        port: int,
        timeout: int,
        retries: int,
        context: "ContextData",
        obj: "ObjectType",
    ) -> Tuple[object, object, object, tuple]:
        target = UdpTransportTarget((host, port), timeout=timeout, retries=retries)
        iterator = getCmd(SnmpEngine(), community, target, context, obj)
        return next(iterator)

except Exception:  # ImportError u otras diferencias de versión
    # API nueva (pysnmp 7.x) – v1arch asyncio
    _USE_V1ARCH = True
    import asyncio
    from pysnmp.hlapi.v1arch import (
        SnmpDispatcher,
        CommunityData,
        UdpTransportTarget,
        ObjectType,
        ObjectIdentity,
        get_cmd,
    )

    class ContextData:  # Compat: no se usa en v1arch
        def __init__(self) -> None:
            pass

    def _snmp_get_tuple(
        community: "CommunityData",
        host: str,
        port: int,
        timeout: int,
        retries: int,
        context: "ContextData",
        obj: "ObjectType",
    ) -> Tuple[object, object, object, tuple]:
        async def _run():
            target = await UdpTransportTarget.create((host, port), timeout=timeout, retries=retries)
            return await get_cmd(SnmpDispatcher(), community, target, obj)

        return asyncio.run(_run())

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
        # Para v2c en pysnmp 4/6/7: usar mpModel=1 (v2c)
        mp_model = 1
        errorIndication, errorStatus, errorIndex, varBinds = _snmp_get_tuple(
            CommunityData(self.community, mpModel=mp_model),
            host,
            self.port,
            self.timeout,
            self.retries,
            ContextData(),
            ObjectType(ObjectIdentity(oid)),
        )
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
