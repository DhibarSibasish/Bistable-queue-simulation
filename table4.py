"""Table 4: effect of the stationary weight. Input: sweep.csv, reference.csv. Output: output/table4.tex (table body)."""
from common import *

D = data_folder()
res, ref = read(os.path.join(D, 'sweep.csv')), reference(os.path.join(D, 'reference.csv'))
t = ''
for w in WEIGHTS:
    r = ref[f'w={w}']
    a = [summary(res[f'w={w}'][m], r['mean']) for m in 'SBREO']
    t += f"{w:.2f} & {r['lambda']:.4f} & " + ' & '.join([f"{x['cov']:.1f}" for x in a] + [f"{x['rmse']:.1f}" for x in a]) + '\\\\\n'
save('table4.tex', t.rstrip())
