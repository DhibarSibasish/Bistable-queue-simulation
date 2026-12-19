"""Exact stationary values for every load of Section 6 and the distributions shown in Figure 1 (left).
Writes results/reference.csv and results/distribution_<s>.csv."""
import csv
from concurrent.futures import ThreadPoolExecutor
from common import *

out = os.path.join(HERE, 'results')
os.makedirs(out, exist_ok=True)
jobs = [(f's={s}', s, LOAD_SIZE[s], os.path.join(out, f'distribution_{s}.csv')) for s in SIZES] \
     + [(f'w={w}', 200, LOAD_WEIGHT[w], None) for w in WEIGHTS]
with ThreadPoolExecutor(os.cpu_count()) as ex:
    res = list(ex.map(lambda j: exact(*j[1:]), jobs))
with open(os.path.join(out, 'reference.csv'), 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['setting', 's', 'lambda'] + list(res[0]))
    for j, r in zip(jobs, res):
        w.writerow(list(j[:3]) + [repr(v) for v in r.values()])
        print(j[0], r)
