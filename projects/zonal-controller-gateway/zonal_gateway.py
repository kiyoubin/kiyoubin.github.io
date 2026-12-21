#!/usr/bin/env python3
"""Zonal gateway demo: aggregate low-speed signals onto an Ethernet backbone."""
from dataclasses import dataclass

@dataclass
class Signal:
    name: str; zone: str; period_ms: int; size_bytes: int; critical: bool

SIGNALS = [
    Signal("door-lock", "left", 20, 8, False), Signal("window-pos", "left", 20, 8, False),
    Signal("seat-motor", "right", 20, 8, False), Signal("lamp-state", "front", 20, 8, True),
    Signal("brake-pedal", "front", 10, 8, True), Signal("wheel-speed", "rear", 10, 16, True),
    Signal("hvac-temp", "rear", 100, 8, False), Signal("rain-sensor", "front", 20, 8, False),
]

def bandwidth_kbps(signals, pack_factor=1.0):
    return sum(s.size_bytes * 8 * 1000 / s.period_ms for s in signals) / 1000 * pack_factor

if __name__ == "__main__":
    raw = bandwidth_kbps(SIGNALS)
    # gateway: pack non-critical signals into 100ms bundles (header amortized),
    # forward critical signals immediately
    crit = [s for s in SIGNALS if s.critical]
    noncrit = [s for s in SIGNALS if not s.critical]
    packed = bandwidth_kbps(crit) + bandwidth_kbps(noncrit, pack_factor=0.25)
    for zone in sorted({s.zone for s in SIGNALS}):
        zs = [s for s in SIGNALS if s.zone == zone]
        print(f"zone {zone:6s} signals={len(zs)} raw={bandwidth_kbps(zs):7.1f} kbps")
    print(f"backbone raw={raw:.1f} kbps  after zonal aggregation={packed:.1f} kbps "
          f"saved={1-packed/raw:.0%}")
    print("critical signals forwarded immediately:",
          ", ".join(s.name for s in crit))
