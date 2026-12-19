"""Compares results/ with the archived results in expected/, experiment by experiment."""
import csv, math, sys
from common import *

worst, total, missing = 0., 0, 0
for name in ('size', 'sweep', 'h2'):
    path = os.path.join(HERE, 'results', name + '.csv')
    if not os.path.exists(path):
        print(name, 'not run yet'); continue
    key = lambda r: (r['setting'], r['method'], r['seed'], r['experiment'])
    with open(os.path.join(HERE, 'expected', name + '.csv')) as f:
        old = {key(r): r for r in csv.DictReader(f)}
    n = same = 0; big = 0.
    with open(path) as f:
        for r in csv.DictReader(f):
            o = old.get(key(r)); n += 1
            if o is None:
                missing += 1; continue
            x, y = float(r['estimate']), float(o['estimate'])
            d = 0. if math.isnan(x) and math.isnan(y) else abs(x - y) / abs(y) if y == y and x == x else math.inf
            same += d < 1e-6; big = max(big, d)
    print(f'{name}: {n} of {len(old)} archived experiments repeated, {same} agree to six digits, largest relative difference {big:.2g}')
    worst = max(worst, big); total += n
if missing:
    print(missing, 'experiments have no archived counterpart')
print('RESULT:', 'all repeated experiments agree' if total and worst < 1e-6 and not missing else 'differences found, see README.md, section 6')
sys.exit(0)
