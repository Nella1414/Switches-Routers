"""Adaptador alternativo para SNMPv3 (authPriv) implementando MetricsProviderPort.

Compatibilidad con pysnmp:
- 4.x/6.x: hlapi clásico (getCmd)
- 7.x: v1arch asyncio (get_cmd) envuelto con asyncio.run
"""

from typing import Optional
import asyncio
from ...domain.ports import MetricsProviderPort
from .snmp_adapter import CPU_OID, TEMP_OID, UPTIME_OID


_USE_V1ARCH = False
try:
    from pysnmp.hlapi import (
        SnmpEngine,
        UsmUserData,
        UdpTransportTarget,
        ContextData,
        ObjectType,
        ObjectIdentity,
        getCmd,
        usmHMACSHAAuthProtocol,
        usmAesCfb128Protocol,
    )

    def _snmp_get_tuple_v3(user, target, context, obj):
        it = getCmd(SnmpEngine(), user, target, context, obj)
        return next(it)
except Exception:
    _USE_V1ARCH = True
    from pysnmp.hlapi.v1arch import (
        SnmpDispatcher,
        UsmUserData,
        UdpTransportTarget,
        ObjectType,
        ObjectIdentity,
        get_cmd,
        usmHMACSHAAuthProtocol,
        usmAesCfb128Protocol,
    )

    class ContextData:  # Compat placeholder
        def __init__(self) -> None:
            pass

    def _snmp_get_tuple_v3(user, target, context, obj):
        async def _run():
            return await get_cmd(SnmpDispatcher(), user, target, obj)

        return asyncio.run(_run())


class SNMPv3MetricsProvider(MetricsProviderPort):
    def __init__(
        self,
        username: str,
        auth_key: str,
        priv_key: str,
        auth_protocol=usmHMACSHAAuthProtocol,
        priv_protocol=usmAesCfb128Protocol,
        port: int = 161,
        timeout: int = 2,
        retries: int = 1,
    ):
        self.user = UsmUserData(
            username,
            auth_key,
            priv_key,
            authProtocol=auth_protocol,
            privProtocol=priv_protocol,
        )
        self.port = port
        self.timeout = timeout
        self.retries = retries

    def _get_single_value(self, host: str, oid: str) -> Optional[float]:
        iterator = getCmd(
            SnmpEngine(),
            self.user,
            UdpTransportTarget(
                (host, self.port), timeout=self.timeout, retries=self.retries
            ),
            ContextData(),
            ObjectType(ObjectIdentity(oid)),
        )
        errorIndication, errorStatus, errorIndex, varBinds = next(iterator)
        if errorIndication:
            return None
        if errorStatus:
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
