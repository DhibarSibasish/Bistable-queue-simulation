"""Table 3: effect of system size. Input: size.csv, reference.csv. Output: output/table3.tex (table body)."""
from common import *

D = data_folder()
res, ref = read(os.path.join(D, 'size.csv')), reference(os.path.join(D, 'reference.csv'))
t = ''
for s in SIZES:
    d, r = res[f's={s}'], ref[f's={s}']
    trip = (np.median(d['O'][:, 4]) + np.median(d['O'][:, 5])) * (2 * r['lambda'] * s + r['mean_orbit'])
    left = [f'$s={s}$, $\\lambda={r["lambda"]:.4f}$', f'true mean {r["mean"]:.2f}', f'budget ${sci(2000. * s * s)}$',
            f'round trip ${sci(trip)}$', '']
    t += '\\midrule\n'
    for i, m in enumerate([m for m in 'SRCEO' if m in d]):
        a = summary(d[m], r['mean'])
        x = '-- & -- & --' if a['undefined'] > 0 else f"{num(a['bias'])} & {a['rmse']:.1f} & {a['hw']:.{2 if a['hw'] < 1 else 1}f}"
        t += f"{left[i]} & {NAMES[m]} & {a['cov']:.1f} & {x}\\\\\n"
save('table3.tex', t.rstrip())
