#!/usr/bin/env python3
"""Backtest engine demo: dual-MA strategy with fees/slippage, full metrics."""
import math, random, statistics

def gen_prices(n=750, seed=11):
    rng, price, out = random.Random(seed), 100.0, []
    for i in range(n):
        drift = 0.0006 + 0.0012 * math.sin(i / 90)
        price *= math.exp(drift + rng.gauss(0, 0.016))
        out.append(price)
    return out

def backtest(prices, fast=10, slow=40, fee=0.0003, slippage=0.0005):
    cash, shares, equity, trades = 100000.0, 0.0, [], 0
    for i, p in enumerate(prices):
        if i >= slow:
            ma_f = statistics.mean(prices[i-fast:i]); ma_s = statistics.mean(prices[i-slow:i])
            if ma_f > ma_s and shares == 0:
                shares = cash / (p * (1 + fee + slippage)); cash = 0.0; trades += 1
            elif ma_f <= ma_s and shares > 0:
                cash = shares * p * (1 - fee - slippage); shares = 0.0; trades += 1
        equity.append(cash + shares * p)
    rets = [equity[i]/equity[i-1]-1 for i in range(1, len(equity))]
    years = len(prices) / 250
    annual = (equity[-1]/equity[0]) ** (1/years) - 1
    sharpe = statistics.mean(rets) / (statistics.pstdev(rets) + 1e-12) * math.sqrt(250)
    peak, maxdd = equity[0], 0.0
    for e in equity:
        peak = max(peak, e); maxdd = min(maxdd, e/peak - 1)
    return annual, sharpe, maxdd, trades, equity[-1]

if __name__ == "__main__":
    prices = gen_prices()
    annual, sharpe, maxdd, trades, final = backtest(prices)
    bh = (prices[-1]/prices[0]) ** (250/len(prices)) - 1
    print(f"strategy annual={annual:.1%} sharpe={sharpe:.2f} maxDD={maxdd:.1%} trades={trades}")
    print(f"buy&hold annual={bh:.1%}  final equity={final:,.0f} (start 100,000)")
