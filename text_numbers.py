"""Numbers quoted in the text of Section 6 that do not appear in a table. Output: output/text_numbers.txt."""
from common import *

D = data_folder()
P = lambda f: os.path.join(D, f)
size, sweep, h2, ref = read(P('size.csv')), read(P('sweep.csv')), read(P('h2.csv')), reference(P('reference.csv'))
L = []
add = L.append
slope = lambda y: np.polyfit(np.log(SIZES), np.log(y), 1)[0]
T = 2.093

add('Section 6.1')
add(f"  largest stationary probability of the truncation level: {max(r['truncation'] for r in ref.values()):.1e}")
over = max(summary(d[m], 1)['transitions'] / b - 1 for R, f in ((size, lambda k: 2000. * int(k[2:]) ** 2), (sweep, lambda k: 4e7))
           for k, d in R.items() for m in 'EO' for b in [f(k)])
add(f'  largest average excess over the budget, two-basin estimators: {100 * over:.1f} %')

add('Section 6.2')
trip, work, gain = {}, {}, {}
for s in SIZES:
    r, d = ref[f's={s}'], size[f's={s}']
    q, p = np.loadtxt(P(f'distribution_{s}.csv')).T
    k = (q > r['lambda'] * s) & (q < 1.8 * s)
    a = {m: summary(d[m], r['mean']) for m in d}
    trip[s] = (np.median(d['O'][:, 4]) + np.median(d['O'][:, 5])) * (2 * r['lambda'] * s + r['mean_orbit'])
    work[s] = a['O']['transitions'] * (a['O']['hw'] / 5) ** 2
    gain[s] = (a['E']['hw'] / a['O']['hw']) ** 2
    dist = r['mean_congested'] - r['mean_calm']
    phi = (T ** 2 / 19) / (1 + T ** 2 / 19)
    add(f"  s={s}: least likely value between the modes {p[k].min():.1e}; round trip {trip[s]:.2g} transitions = {trip[s] / (2000. * s * s):.2g} budgets; "
        f"MSE ratio long run / two-basin allocated {(a['S']['rmse'] / a['O']['rmse']) ** 2:.1f}; equal/allocated {gain[s]:.1f}")
    add(f"         replications: predicted bias {100 * ((r['mean_calm'] + r['mean_congested']) / 2 - r['mean']) / r['mean']:.1f} %, half-width "
        f"{100 * T * .5 / 19 ** .5 * dist / r['mean']:.1f} %; observed {a['R']['bias']:.1f} %, {a['R']['hw']:.1f} %; levels {np.median(d['O'][:, 6]):.0f} and {np.median(d['O'][:, 7]):.0f}")
add(f'  interval of weights covered by replications without a switch, 10 of 20 runs in each state: {.5 - T * .5 / 19 ** .5:.2f} to {.5 + T * .5 / 19 ** .5:.2f}')
x = size['s=200']['S']; mu = ref['s=200']['mean']; c = abs(x[:, 0] - mu) <= x[:, 1]
add(f'  s=200, long run: {c.sum()} of {len(c)} intervals cover' + (f'; smallest half-width among them {100 * x[c, 1].min() / mu:.1f} %' if c.any() else ''))
add(f"  s=200, cycles without splitting: undefined in {100 * summary(size['s=200']['C'], mu)['undefined']:.1f} % of the experiments")
add(f'  work for a 5 % half-width: {work[50]:.2g} to {work[400]:.2g}, factor {work[400] / work[50]:.0f}, growth exponent {slope(list(work.values())):.1f}')
add(f'  round trip: factor {trip[400] / trip[50]:.2g}')

add('Section 6.3')
g, cov = [], {'E': [], 'O': []}
for w in WEIGHTS:
    d, r = sweep[f'w={w}'], ref[f'w={w}']
    a = {m: summary(d[m], r['mean']) for m in d}
    g.append((a['E']['hw'] / a['O']['hw']) ** 2)
    for m in cov: cov[m].append(a[m]['cov'])
    add(f"  w={w}: equal/allocated {g[-1]:.1f}; share of cycles {100 * np.median(d['E'][:, 8]):.0f} % (equal), {100 * np.median(d['O'][:, 8]):.0f} % (allocated); "
        f"long run from B: median error {100 * np.median(abs(d['B'][:, 0] - r['mean'])) / r['mean']:.1f} %, half-width {a['B']['hw']:.2f} %")
add(f"  average coverage: equal {np.mean(cov['E']):.1f} %, allocated {np.mean(cov['O']):.1f} %")

add('Section 6.4')
p, m1, m2 = service(4)
add(f'  service phases: probability {1 - p:.3f} of a requirement with mean {1 / m2:.1f}')
d = h2['s=200']
add(f"  s=200: standard deviation of one estimate {d['S'][:, 0].std(ddof=1):.1f} (long run), {d['O'][:, 0].std(ddof=1):.1f} and {d['F'][:, 0].std(ddof=1):.1f} (two-basin); congested weight {np.median(d['O'][:, 3]):.2f}")
save('text_numbers.txt', '\n'.join(L))
