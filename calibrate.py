"""Recomputes the arrival rates in common.py: the load at which P(Q > 1.2 s) equals the target weight."""
import math
from common import *


def load(s, w):
    t = math.log(w / (1 - w))

    def f(lam):
        v = exact(s, lam)['w']
        return math.log(v / (1 - v)) - t
    x = [.776 if s == 50 else .80, .805 if s > 100 else .79]
    y = [f(v) for v in x]
    for _ in range(12):     # secant method on the logit scale
        x.append(x[-1] - y[-1] * (x[-1] - x[-2]) / (y[-1] - y[-2]))
        y.append(f(x[-1]))
        if abs(y[-1]) < 1e-4:
            break
    return round(x[-1], 6)


for s in SIZES:
    print(f's={s}, w=0.2: lambda={load(s, .2)}  (common.py: {LOAD_SIZE[s]})', flush=True)
for w in WEIGHTS:
    print(f's=200, w={w}: lambda={load(200, w)}  (common.py: {LOAD_WEIGHT[w]})', flush=True)
