#!/usr/bin/env python3
"""TSN 802.1Qbv demo: gate schedule and worst-case latency per stream."""
from dataclasses import dataclass
from math import gcd

@dataclass
class Stream:
    name: str; period_us: int; frame_bytes: int; priority: int

STREAMS = [Stream("camera-front", 20000, 1200, 7), Stream("lidar-points", 100000, 1400, 7),
           Stream("control-cmd", 10000, 256, 6), Stream("cockpit-media", 1000, 1500, 1)]
LINK_BPS = 1_000_000_000

def tx_us(frame_bytes): return frame_bytes * 8 * 1e6 / LINK_BPS

if __name__ == "__main__":
    periods = [s.period_us for s in STREAMS if s.priority > 1]
    hyper = 1
    for p in periods: hyper = hyper * p // gcd(hyper, p)
    print(f"hyperperiod = {hyper/1000:.0f} ms")
    total = 0.0
    for s in STREAMS:
        util = tx_us(s.frame_bytes) / s.period_us
        total += util
        # worst case: wait one gate cycle + own transmission + one guard band
        worst = (s.period_us if s.priority > 1 else 5000) + tx_us(s.frame_bytes) + 12
        print(f"{s.name:16s} prio={s.priority} util={util:6.2%} "
              f"tx={tx_us(s.frame_bytes):5.1f}us worst-latency<={worst/1000:.2f}ms")
    print(f"link utilization = {total:.1%}  (best-effort fills the rest)")
