"""Adaptador SNMP que implementa MetricsProviderPort.

Compatibilidad:
- Preferimos pysnmp 7.x (hlapi.v1arch, asyncio) para soportar Python 3.13+ sin asyncore.
- Si no está disponible v1arch, caemos a la API clásica (hlapi) usada por pysnmp 4/6.

Nota: El usuario gestiona dependencias con UV, asegúrate de ejecutar dentro del entorno (Activate.ps1) o usar `uv run`.
"""

from typing import Optional, Tuple
import sys

from ...domain.ports import MetricsProviderPort

# Capa de compatibilidad con pysnmp
_USE_V1ARCH = True
try:
    # API nueva (pysnmp 7.x) – v1arch asyncio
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
            target = await UdpTransportTarget.create(
                (host, port), timeout=timeout, retries=retries
            )
            return await get_cmd(SnmpDispatcher(), community, target, obj)

        return asyncio.run(_run())

except Exception:
    # Ruta “clásica” (pysnmp 4.x/6.x)
    _USE_V1ARCH = False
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


"""
OIDs de ejemplo (varían según modelo/fabricante del switch)
- CPU (Cisco): preferir CISCO-PROCESS-MIB cpmCPUTotal5sec.1; fallback OLD-CISCO-CPU-MIB avgBusy5
- Temperatura (Cisco): CISCO-ENVMON-MIB ciscoEnvMonTemperatureStatusValue.<index> (si existe),
  fallback a OID antiguo 1.3.6.1.4.1.9.2.1.58.0; en muchos 2960 no hay sensor vía SNMP.
- Memory used / free: vendor specific; ejemplo genérico HOST-RESOURCES-MIB pendiente de implementar.
"""

CPU_OIDS = [
    "1.3.6.1.4.1.9.9.109.1.1.1.1.3.1",  # cpmCPUTotal5sec.1 (CISCO-PROCESS-MIB)
    "1.3.6.1.4.1.9.2.1.57.0",  # avgBusy5 (OLD-CISCO-CPU-MIB)
]
TEMP_OIDS = [
    "1.3.6.1.4.1.9.9.13.1.3.1.3.1",  # ciscoEnvMonTemperatureStatusValue.1 (si existe)
    "1.3.6.1.4.1.9.2.1.58.0",  # OID antiguo (no siempre presente)
]
UPTIME_OID = "1.3.6.1.2.1.1.3.0"
# Ejemplo simple memoria: usaremos hrMemorySize (total) y un storage allocation para usado podría necesitar más queries.
# Para simplificar, se deja None o un mock.


class SNMPMetricsProvider(MetricsProviderPort):
    def __init__(
        self,
        community: str = "public",
        port: int = 161,
        timeout: int = 2,
        retries: int = 1,
        debug: bool = False,
    ):
        self.community = community
        self.port = port
        self.timeout = timeout
        self.retries = retries
        self.debug = debug

    def _get_single_value(self, host: str, oid: str) -> Optional[float]:
        # Para v2c en pysnmp 4/6/7: usar mpModel=1 (v2c)
        mp_model = 1
        errorIndication, errorStatus, errorIndex, varBinds = _snmp_get_tuple(  # type: ignore
            CommunityData(self.community, mpModel=mp_model),  # type: ignore
            host,
            self.port,
            self.timeout,
            self.retries,
            ContextData(),
            ObjectType(ObjectIdentity(oid)),  # type: ignore
        )
        if errorIndication:
            if self.debug:
                print(f"SNMP errorIndication: {errorIndication}", file=sys.stderr)
            return None
        if errorStatus:
            if self.debug:
                print(
                    f"SNMP errorStatus: {errorStatus} at {errorIndex}", file=sys.stderr
                )
            return None
        for varBind in varBinds:  # type: ignore
            # varBind is a tuple (ObjectIdentity, value)
            try:
                return float(varBind[1])  # type: ignore
            except Exception:
                return None
        return None

    def _get_first_available(self, host: str, oids: list[str]) -> Optional[float]:
        for oid in oids:
            val = self._get_single_value(host, oid)
            if val is not None:
                return val
        return None

    def get_cpu_usage(self, host: str) -> Optional[float]:
        return self._get_first_available(host, CPU_OIDS)

    def get_temperature(self, host: str) -> Optional[float]:
        return self._get_first_available(host, TEMP_OIDS)

    def get_memory_usage(self, host: str) -> Optional[float]:
        # TODO: Implementar correctamente usando HOST-RESOURCES-MIB.
        return None

    def get_uptime(self, host: str) -> Optional[int]:
        val = self._get_single_value(host, UPTIME_OID)
        if val is None:
            return None
        # sysUpTime se reporta en centésimas de segundo
        return int(val / 100)
