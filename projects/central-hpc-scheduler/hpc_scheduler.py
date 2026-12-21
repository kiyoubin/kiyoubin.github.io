#!/usr/bin/env python3
"""Central HPC scheduler demo: EDF vs RM on a mixed-domain task set."""
from dataclasses import dataclass

@dataclass
class Task:
    name: str; period: int; wcet: int; deadline: int

TASKS = [Task("perception", 50, 14, 50), Task("planning", 100, 18, 80),
         Task("control", 20, 4, 20), Task("cockpit-ui", 33, 6, 33),
         Task("logging", 200, 10, 200)]

def simulate(tasks, horizon=1000, policy="EDF"):
    jobs = []  # [release, deadline, remaining, name, period]
    misses = busy = 0
    for t in range(horizon):
        for tk in tasks:
            if t % tk.period == 0:
                jobs.append([t, t + tk.deadline, tk.wcet, tk.name, tk.period])
        jobs = [j for j in jobs if j[2] > 0]
        if not jobs:
            continue
        if policy == "EDF":
            job = min(jobs, key=lambda j: j[1])
        else:  # RM: shortest period first
            job = min(jobs, key=lambda j: j[4])
        job[2] -= 1; busy += 1
        if job[2] == 0 and t + 1 > job[1]:
            misses += 1
    util = sum(tk.wcet / tk.period for tk in tasks)
    return util, busy / horizon, misses

if __name__ == "__main__":
    for policy in ("EDF", "RM"):
        util, load, misses = simulate(TASKS, policy=policy)
        print(f"{policy}: theoretical utilization={util:.1%} "
              f"simulated load={load:.1%} deadline misses={misses}")
    print("verdict:", "schedulable" if simulate(TASKS)[0] <= 1 else "overloaded")
