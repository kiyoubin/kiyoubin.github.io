#!/usr/bin/env python3
"""Battery thermal demo: lumped model, predictive vs reactive cooling."""
# lumped thermal model: C dT/dt = I^2 R - k_cool * u * (T - T_coolant)
C_TH, R_INT, T_COOL = 900.0, 0.002, 20.0   # J/K per cell group, ohm, degC

def simulate(strategy, minutes=30):
    T, energy = 25.0, 0.0
    peak = T
    for sec in range(minutes * 60):
        current = 180.0 if sec < 20 * 60 else 40.0     # fast charge then taper
        heat = current ** 2 * R_INT
        if strategy == "reactive":
            u = 1.0 if T > 38 else 0.2
        else:  # predictive: look ahead 5 min with full heat, pre-cool
            future = T + heat / C_TH * 300
            u = 1.0 if future > 38 else 0.2
        dT = (heat - 6.0 * u * (T - T_COOL)) / C_TH
        T += dT; peak = max(peak, T); energy += u
    return peak, T, energy / 3600

if __name__ == "__main__":
    for s in ("reactive", "predictive"):
        peak, final, kwh = simulate(s)
        print(f"{s:11s} peak={peak:.1f}C final={final:.1f}C cooling-energy={kwh:.2f}kWh-equiv")
