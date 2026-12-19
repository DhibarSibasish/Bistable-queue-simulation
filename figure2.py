"""Figure 2: coverage (left) and work (right). Input: size.csv, reference.csv. Output: output/fig_results.pdf."""
from common import *
from style import *

D = data_folder()
res, ref = read(os.path.join(D, 'size.csv')), reference(os.path.join(D, 'reference.csv'))
fig, ax = plt.subplots(1, 2, figsize=(6.6, 2.6))
for m, c, mark, label in (('O', BLUE, 'o', 'two-basin, allocated'), ('S', RED, 's', 'long run'), ('R', GREY, '^', 'replications')):
    ax[0].plot(SIZES, [summary(res[f's={s}'][m], ref[f's={s}']['mean'])['cov'] for s in SIZES], color=c, marker=mark, ms=4.5, lw=1.3, label=label)
ax[0].axhline(95, color='k', ls=':', lw=.8)
ax[0].set_xscale('log')
ax[0].set(ylim=(-3, 105), xlabel='servers', ylabel='coverage (%)')
ax[0].legend(fontsize=7, handlelength=1.4, loc='lower left', bbox_to_anchor=(-.02, .08))
trip, work = [], []
for s in SIZES:
    d, r = res[f's={s}']['O'], ref[f's={s}']
    a = summary(d, r['mean'])
    trip.append((np.median(d[:, 4]) + np.median(d[:, 5])) * (2 * r['lambda'] * s + r['mean_orbit']))
    work.append(a['transitions'] * (a['hw'] / 5) ** 2)
ax[1].loglog(SIZES, trip, color=RED, marker='s', ms=4.5, lw=1.3)
ax[1].loglog(SIZES, work, color=BLUE, marker='o', ms=4.5, lw=1.3)
ax[1].text(255, 3e11, 'one round trip', color=RED, ha='right', fontsize=8)
ax[1].text(400, 2.5e5, 'two-basin, 5% half-width', color=BLUE, ha='right', fontsize=8)
ax[1].set(xlabel='servers', ylabel='transitions')
for x in ax:
    x.set_xticks(SIZES, [str(s) for s in SIZES]); x.minorticks_off()
fig.tight_layout()
os.makedirs(os.path.join(HERE, 'output'), exist_ok=True)
fig.savefig(os.path.join(HERE, 'output', 'fig_results.pdf'), metadata={'CreationDate': None})
print('wrote output/fig_results.pdf')
