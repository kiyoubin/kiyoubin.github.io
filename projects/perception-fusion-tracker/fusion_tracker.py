#!/usr/bin/env python3
"""Perception fusion demo: Kalman filter fusing camera position + radar velocity."""
import random

class KalmanCV:
    """Constant-velocity Kalman filter, state [x, v]."""
    def __init__(self, x=0.0, v=0.0):
        self.x, self.v = x, v
        self.P = [[10.0, 0.0], [0.0, 10.0]]
    def predict(self, dt, q=0.5):
        self.x += self.v * dt
        p = self.P
        self.P = [[p[0][0] + dt*(p[1][0]+p[0][1]) + dt*dt*p[1][1] + q, p[0][1] + dt*p[1][1]],
                  [p[1][0] + dt*p[1][1], p[1][1] + q]]
    def update(self, z, h, r):
        p = self.P
        s = h[0]*(p[0][0]*h[0] + p[0][1]*h[1]) + h[1]*(p[1][0]*h[0] + p[1][1]*h[1]) + r
        k = [(p[0][0]*h[0] + p[0][1]*h[1]) / s, (p[1][0]*h[0] + p[1][1]*h[1]) / s]
        innov = z - (h[0]*self.x + h[1]*self.v)
        self.x += k[0] * innov; self.v += k[1] * innov
        self.P = [[p[0][0]-k[0]*(h[0]*p[0][0]+h[1]*p[1][0]), p[0][1]-k[0]*(h[0]*p[0][1]+h[1]*p[1][1])],
                  [p[1][0]-k[1]*(h[0]*p[0][0]+h[1]*p[1][0]), p[1][1]-k[1]*(h[0]*p[0][1]+h[1]*p[1][1])]]

if __name__ == "__main__":
    rng = random.Random(3)
    kf = KalmanCV()
    true_x, true_v, dt, errs = 0.0, 12.0, 0.1, []
    for step in range(100):
        true_x += true_v * dt
        kf.predict(dt)
        kf.update(true_x + rng.gauss(0, 1.2), [1, 0], r=1.44)   # camera position
        kf.update(true_v + rng.gauss(0, 0.4), [0, 1], r=0.16)   # radar velocity
        errs.append(abs(kf.x - true_x))
    print(f"final true x={true_x:.1f}m est x={kf.x:.1f}m est v={kf.v:.2f}m/s")
    print(f"mean |position error| last 50 steps = {sum(errs[-50:])/50:.2f}m")
