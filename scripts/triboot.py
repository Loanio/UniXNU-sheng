#!/usr/bin/env python3
"""Safe, offline triboot planning primitives for sheng.

This tool emits a capacity plan only. Device GPT identifiers and LBAs are
provided by a later hardware inspection and are never synthesized here.
"""
from __future__ import annotations
import argparse
import json
from dataclasses import dataclass, asdict

GIB = 1024 ** 3
MIB = 1024 ** 2

@dataclass(frozen=True)
class Layout:
    disk_bytes: int
    mac_bytes: int
    ipad_bytes: int
    hyperos_bytes: int
    unit: str = "bytes"
    hardware_tested: bool = False

def plan(disk_gib: int = 1024, mac_gib: int = 400, ipad_gib: int = 260) -> Layout:
    if min(disk_gib, mac_gib, ipad_gib) <= 0:
        raise ValueError("capacities must be positive")
    total, mac, ipad = disk_gib * GIB, mac_gib * GIB, ipad_gib * GIB
    if mac + ipad >= total:
        raise ValueError("Apple volumes must leave capacity for HyperOS and GPT metadata")
    return Layout(total, mac, ipad, total - mac - ipad)

def main() -> int:
    p = argparse.ArgumentParser(prog="triboot")
    sub = p.add_subparsers(dest="command", required=True)
    sub.add_parser("plan")
    sub.add_parser("doctor")
    sub.add_parser("inspect")
    sub.add_parser("test")
    for name in ("build", "backup", "install", "boot", "update", "rollback", "status"):
        q = sub.add_parser(name)
        if name == "build": q.add_argument("target", choices=["all", "macos", "ipados", "uefi"])
    a = p.parse_args()
    if a.command == "plan":
        print(json.dumps(asdict(plan()), indent=2))
        return 0
    if a.command == "doctor":
        print(json.dumps({"device_connected": False, "hardware_tested": False,
                          "device_binding": "pending hardware inspection"}, indent=2))
        return 0
    if a.command == "inspect":
        print(json.dumps({"device": "sheng", "gpt": "requires device inspection",
                          "unique_chip_id": "requires device inspection",
                          "hardware_tested": False}, indent=2))
        return 0
    if a.command == "test":
        assert plan().mac_bytes == 400 * GIB
        assert plan().ipad_bytes == 260 * GIB
        assert plan().hyperos_bytes == 364 * GIB
        for args in ((0, 400, 260), (1024, 512, 512)):
            try: plan(*args)
            except ValueError: pass
            else: raise AssertionError("invalid capacity accepted")
        print("offline planning checks passed; hardware_tested=false")
        return 0
    raise SystemExit(f"{a.command}: build and device operations require the upstream checkout and reviewed hardware binding")

if __name__ == "__main__":
    raise SystemExit(main())
