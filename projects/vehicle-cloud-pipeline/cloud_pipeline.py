#!/usr/bin/env python3
"""Vehicle-cloud pipeline demo: edge downsampling + anomaly-triggered upload."""
import math, random, statistics

def generate(seconds=60, hz=100):
    rng = random.Random(7)
    data = []
    for i in range(seconds * hz):
        t = i / hz
        v = 60 + 8 * math.sin(t / 9) + rng.gauss(0, 0.6)   # vehicle speed km/h
        if 30.0 < t < 30.4: v += 25                          # anomaly spike
        data.append(v)
    return data

if __name__ == "__main__":
    raw = generate()
    summaries, anomalies = [], []
    window = []
    for i, v in enumerate(raw):
        window.append(v)
        if len(window) == 100:                    # 1s summary at edge
            summaries.append((statistics.mean(window), max(window)))
            window = []
        if i > 200:
            hist = raw[i-200:i]
            z = abs(v - statistics.mean(hist)) / (statistics.pstdev(hist) + 1e-9)
            if z > 6: anomalies.append((i / 100, round(v, 1)))
    raw_bytes = len(raw) * 8
    up_bytes = len(summaries) * 16 + len(anomalies) * 8
    print(f"raw samples={len(raw)} ({raw_bytes}B)  summaries={len(summaries)}")
    print(f"anomaly points uploaded full-fidelity: {len(anomalies)} e.g. {anomalies[:3]}")
    print(f"uplink={up_bytes}B compression={raw_bytes/up_bytes:.0f}x")
