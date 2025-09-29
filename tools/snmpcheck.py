#!/usr/bin/env python
r"""
SNMP v2c validation helper (GET and WALK) using pysnmp.

Examples (PowerShell):
  python .\tools\snmpcheck.py get --host 192.168.1.10 --community LAB-READ --oid 1.3.6.1.2.1.1.1.0
  python .\tools\snmpcheck.py get --host 192.168.1.10 --community LAB-READ --oid 1.3.6.1.4.1.9.2.1.57.0
  python .\tools\snmpcheck.py walk --host 192.168.1.10 --community LAB-READ --base-oid 1.3.6.1.2.1.1

Exit codes:
  0 = OK
  1 = SNMP/transport error (timeout, host unreachable, etc.)
  2 = SNMP agent returned an errorStatus
"""

import argparse
import sys
from pysnmp.hlapi.v3arch import (
     SnmpEngine,
    CommunityData,
    UdpTransportTarget,
    ContextData,
    ObjectType,
    ObjectIdentity,
    get_cmd,
    next_cmd
)


def snmp_get(host: str, community: str, oid: str, timeout: int = 2, retries: int = 2) -> int:
    iterator = get_cmd(
        SnmpEngine(),
        CommunityData(community, mpModel=1),  # v2c
        UdpTransportTarget((host, 161), timeout=timeout, retries=retries),
        ContextData(),
        ObjectType(ObjectIdentity(oid)),
    )
    errorIndication, errorStatus, errorIndex, varBinds = next(iterator)

    if errorIndication:
        print(f"ERROR: {errorIndication}", file=sys.stderr)
        return 1
    if errorStatus:
        idx = int(errorIndex) if errorIndex else 0
        print(
            f"ERROR: {errorStatus.prettyPrint()} at index {idx}",
            file=sys.stderr,
        )
        return 2
    for oid_obj, val in varBinds:
        print(f"{oid_obj.prettyPrint()} = {val.prettyPrint()}")
    return 0


def snmp_walk(
    host: str, community: str, base_oid: str, timeout: int = 2, retries: int = 2
) -> int:
    for (
        errorIndication,
        errorStatus,
        errorIndex,
        varBinds,
    ) in nextCmd(
        SnmpEngine(),
        CommunityData(community, mpModel=1),  # v2c
        UdpTransportTarget((host, 161), timeout=timeout, retries=retries),
        ContextData(),
        ObjectType(ObjectIdentity(base_oid)),
        lexicographicMode=False,
    ):
        if errorIndication:
            print(f"ERROR: {errorIndication}", file=sys.stderr)
            return 1
        if errorStatus:
            idx = int(errorIndex) if errorIndex else 0
            print(
                f"ERROR: {errorStatus.prettyPrint()} at index {idx}",
                file=sys.stderr,
            )
            return 2
        for oid_obj, val in varBinds:
            print(f"{oid_obj.prettyPrint()} = {val.prettyPrint()}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="SNMP v2c GET/WALK helper (pysnmp)",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_get = sub.add_parser("get", help="SNMP GET a single OID")
    p_get.add_argument("--host", required=True, help="Target host or IP")
    p_get.add_argument("--community", required=True, help="SNMP v2c community")
    p_get.add_argument("--oid", required=True, help="OID to GET (numeric)")
    p_get.add_argument("--timeout", type=int, default=2, help="Timeout seconds")
    p_get.add_argument("--retries", type=int, default=2, help="Retry count")

    p_walk = sub.add_parser("walk", help="SNMP WALK a base OID")
    p_walk.add_argument("--host", required=True, help="Target host or IP")
    p_walk.add_argument("--community", required=True, help="SNMP v2c community")
    p_walk.add_argument("--base-oid", required=True, help="Base OID to WALK (numeric)")
    p_walk.add_argument("--timeout", type=int, default=2, help="Timeout seconds")
    p_walk.add_argument("--retries", type=int, default=2, help="Retry count")

    args = parser.parse_args()

    if args.cmd == "get":
        return snmp_get(args.host, args.community, args.oid, args.timeout, args.retries)
    else:
        return snmp_walk(
            args.host, args.community, args.base_oid, args.timeout, args.retries
        )


if __name__ == "__main__":
    sys.exit(main())
