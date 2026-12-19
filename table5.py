"""Table 5: hyperexponential service. Input: h2.csv. Output: output/table5.tex (table body and values of the note)."""
from common import *

res = read(os.path.join(data_folder(), 'h2.csv'))
se = lambda x: x.std(ddof=1) / len(x) ** .5
if 's=50 reference' in res:
    long = res['s=50 reference']['S'][:, 0]
    ref50, se50 = long.mean(), se(long)
else:                       # quick mode does not run the four long reference runs
    ref50, se50 = 50.98, float('nan')
pool = np.r_[res['s=200']['O'][:, 0], res['s=200']['F'][:, 0]]
name = {'S': 'Long run', 'R': 'Replications', 'O': 'Two-basin, repeated start', 'F': 'Two-basin, recycled start'}
t = ''
for s, mu in ((50, ref50), (200, pool.mean())):
    t += '\\midrule\n'
    left = [f'$s={s}$', f'reference {mu:.2f}', '', '']
    for i, m in enumerate('SROF'):
        d = res[f's={s}'][m]
        t += f"{left[i]} & {name[m]} & {d[:, 0].mean():.2f} & {se(d[:, 0]):.2f} & {100 * np.mean(abs(d[:, 0] - mu) <= d[:, 1]):.1f}\\\\\n"
t += f'% standard error of the reference for s=50: {se50:.3f}; of the pooled average for s=200: {se(pool):.2f}'
save('table5.tex', t)
