"""Shared settings and helper functions. Every parameter of Section 6 is set in this file."""
import csv, os, subprocess, argparse
from concurrent.futures import ThreadPoolExecutor
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SIM, EXACT = os.path.join(HERE, 'bin', 'sim'), os.path.join(HERE, 'bin', 'exact')

# model parameters (Section 6.1)
THETA, NU, DELTA, KAPPA = 1.0, 0.2, 0.4, 0.5

# arrival rates per server, chosen by calibrate.py so that P(Q > 1.2 s) = w
SIZES = [50, 100, 200, 400]
LOAD_SIZE = {50: 0.759961, 100: 0.784778, 200: 0.798008, 400: 0.804892}
WEIGHTS = [.02, .1, .5, .9, .98]
LOAD_WEIGHT = {0.02: 0.7898, 0.1: 0.795367, 0.5: 0.802487, 0.9: 0.8095, 0.98: 0.814842}

FIELDS = ['setting', 'method', 'seed', 'experiment', 'estimate', 'halfwidth', 'transitions', 'w_B', 'D_A', 'D_B',
          'levels_A', 'levels_B', 'share_cycles']
NAMES = {'S': 'Long run', 'B': 'Long run from B', 'R': 'Replications', 'C': 'Cycles without splitting',
         'E': 'Two-basin, equal', 'O': 'Two-basin, allocated', 'F': 'Two-basin, recycled start'}


def sets(s, lam):
    """Thresholds a and b of the sets A={q<=a} and B={q>=b}: the rounded stable points of the fluid model."""
    return round(s * lam), round(s * (1 + (lam - 1 + DELTA) / NU))


def service(scv):
    """Mixing probability and rates of the service law with mean 1 (balanced means for scv>1)."""
    if scv == 1:
        return 1, 1, 1
    p = .5 * (1 + ((scv - 1) / (scv + 1)) ** .5)
    return p, 2 * p, 2 * (1 - p)


def command(s, lam, budget, n, methods, seed, scv=1):
    a, b = sets(s, lam)
    x = [s, lam, THETA, NU, DELTA, KAPPA, *service(scv), a, b, budget, n, seed, methods]
    return [SIM] + [repr(v) if isinstance(v, float) else str(v) for v in x]


def simulate(jobs, path, workers, quick=False):
    """jobs: (setting, s, lam, budget, number of experiments, methods, seed, scv).
    Each job is split into two halves with seeds 10*seed and 10*seed+1. The split is fixed, so the results do not
    depend on the number of workers. With quick=True only the first five experiments of each half are run; they
    are identical to the corresponding experiments of the full run."""
    parts = []
    for name, s, lam, budget, n, methods, seed, scv in jobs:
        for i in range(2):
            parts.append((name, 10 * seed + i, command(s, lam, budget, min(5, n // 2) if quick else n // 2, methods, 10 * seed + i, scv)))

    def run(p):
        out = subprocess.run(p[2], capture_output=True, text=True, check=True).stdout
        rows, count = [], {}
        for line in out.splitlines():
            m, *v = line.split()
            count[m] = count.get(m, 0) + 1
            rows.append([p[0], m, p[1], count[m], *v])
        print('done', p[0], 'seed', p[1], flush=True)
        return rows
    with ThreadPoolExecutor(workers) as ex:
        rows = [r for part in ex.map(run, parts) for r in part]
    with open(path, 'w', newline='') as f:
        csv.writer(f).writerows([FIELDS] + rows)
    print('wrote', path)


def read(path):
    """Returns {setting: {method: array(estimate, half-width, transitions, w_B, D_A, D_B, levels_A, levels_B, share)}}."""
    out = {}
    with open(path) as f:
        for r in csv.DictReader(f):
            out.setdefault(r['setting'], {}).setdefault(r['method'], []).append([float(r[k]) for k in FIELDS[4:]])
    return {k: {m: np.array(v) for m, v in d.items()} for k, d in out.items()}


def reference(path):
    with open(path) as f:
        return {r['setting']: {k: float(v) for k, v in r.items() if k != 'setting'} for r in csv.DictReader(f)}


def summary(d, mu):
    """Coverage, bias, RMSE and median half-width (percent). An undefined estimate counts as not covering."""
    e, h = d[:, 0], d[:, 1]
    ok = np.isfinite(e)
    cover = np.where(ok & np.isfinite(h), abs(e - mu) <= h, False)
    return dict(cov=100 * np.mean(cover), bias=100 * np.nanmean(e - mu) / mu, rmse=100 * np.nanmean((e - mu) ** 2) ** .5 / mu,
                hw=100 * np.nanmedian(h) / mu, undefined=1 - ok.mean(), transitions=d[:, 2].mean())


def exact(s, lam, file=None):
    """Exact values from the GTH solver; orbit truncated at 2.4 s + 20, threshold 1.2 s."""
    x = [s, repr(lam), THETA, NU, DELTA, KAPPA, int(2.4 * s) + 20, int(1.2 * s)] + ([file] if file else [])
    v = [float(z) for z in subprocess.run([EXACT] + [str(z) for z in x], capture_output=True, text=True, check=True).stdout.split()]
    return dict(zip(['mean', 'w', 'mean_calm', 'mean_congested', 'truncation', 'mean_orbit'], v))


def data_folder():
    """Folder with the input of the table and figure scripts: results/ (default) or expected/ with --expected."""
    p = argparse.ArgumentParser()
    p.add_argument('--expected', action='store_true', help='use the archived results behind the paper')
    return os.path.join(HERE, 'expected' if p.parse_args().expected else 'results')


def save(name, text):
    os.makedirs(os.path.join(HERE, 'output'), exist_ok=True)
    with open(os.path.join(HERE, 'output', name), 'w') as f:
        f.write(text + '\n')
    print(text)


def sci(x):
    e = int(np.floor(np.log10(x)))
    return rf'{x / 10 ** e:.1f}\times10^{{{e}}}'


def num(x, d=1):
    t = f'{x:.{d}f}'
    if float(t) == 0:
        t = t.lstrip('-')
    return t.replace('-', '$-$')
