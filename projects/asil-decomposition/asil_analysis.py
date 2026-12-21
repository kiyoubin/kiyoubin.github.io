#!/usr/bin/env python3
"""ASIL decomposition demo: PMHF for redundant architectures (ISO 26262 style)."""

# failure rates per hour (FIT = 1e-9/h), illustrative values
LAMBDA = {"sensor": 50e-9, "mcu": 30e-9, "actuator": 40e-9, "power": 5e-9}
CCF_BETA = 0.02          # common-cause fraction
PMHF_TARGET_D = 1e-8     # ASIL-D target: < 10 FIT

def pmhf_single():
    return sum(LAMBDA.values())

def pmhf_redundant():
    # dual channel: independent double failure over 1h exposure + common cause
    ch = LAMBDA["sensor"] + LAMBDA["mcu"] + LAMBDA["actuator"]
    independent = ch * ch * 1.0          # P(both fail within the hour)
    common = CCF_BETA * ch + LAMBDA["power"]
    return independent + common

if __name__ == "__main__":
    single, dual = pmhf_single(), pmhf_redundant()
    print(f"single channel PMHF = {single:.2e}/h  ({single/1e-9:.0f} FIT)")
    print(f"ASIL-D decomposed (B+D) PMHF = {dual:.2e}/h  ({dual/1e-9:.1f} FIT)")
    print(f"target < {PMHF_TARGET_D:.0e}/h ->",
          "PASS" if dual < PMHF_TARGET_D else "FAIL",
          f"(improvement {single/dual:.0f}x)")
