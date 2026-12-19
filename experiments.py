"""Runs the simulation experiments of Section 6.   usage: python3 experiments.py {size,sweep,h2,all} [--quick] [--workers N]"""
import argparse, os, time
from common import *

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('what', choices=['size', 'sweep', 'h2', 'all'])
p.add_argument('--quick', action='store_true', help='ten experiments per setting instead of 100 or 200')
p.add_argument('--workers', type=int, default=os.cpu_count())
A = p.parse_args()
out = os.path.join(HERE, 'results')
os.makedirs(out, exist_ok=True)

# (setting, s, lambda, budget in transitions, experiments, methods, seed, squared coefficient of variation)
JOBS = {
    # Section 6.2: Table 3, Figure 2
    'size': [(f's={s}', s, LOAD_SIZE[s], 2000. * s * s, 100 if s == 400 else 200, 'SREO' if s == 400 else 'SRCEO', 11 + i, 1)
             for i, s in enumerate(SIZES)],
    # Section 6.3: Table 4
    'sweep': [(f'w={w}', 200, LOAD_WEIGHT[w], 4e7, 200, 'SREO', 11 + i, 1) for i, w in enumerate(WEIGHTS)]
           + [(f'w={w}', 200, LOAD_WEIGHT[w], 4e7, 200, 'B', 500 + int(100 * w), 1) for w in WEIGHTS],
    # Section 6.4: Table 5 (the reference run is skipped in quick mode)
    'h2': ([] if A.quick else [('s=50 reference', 50, LOAD_SIZE[50], 4e9, 4, 'S', 901, 4)])
        + [('s=50', 50, LOAD_SIZE[50], 5e6, 200, 'SRO', 902, 4),
           ('s=50', 50, LOAD_SIZE[50], 5e6, 200, 'F', 905, 4),
           ('s=50 exponential', 50, LOAD_SIZE[50], 5e6, 200, 'F', 907, 1),
           ('s=200', 200, LOAD_SIZE[200], 8e7, 100, 'SRO', 903, 4),
           ('s=200', 200, LOAD_SIZE[200], 8e7, 100, 'F', 906, 4)]}

for k in JOBS if A.what == 'all' else [A.what]:
    t = time.time()
    simulate(JOBS[k], os.path.join(out, k + '.csv'), A.workers, A.quick)
    print(f'{k}: {time.time() - t:.0f} seconds with {A.workers} workers', flush=True)
