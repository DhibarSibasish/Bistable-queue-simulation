"""Figure 1: exact distributions (left) and two sample paths (right). Input: reference.csv, distribution_<s>.csv.
Output: output/fig_distribution.pdf. The two paths are simulated here in plain Python with fixed seeds."""
import random
from common import *
from style import *


def path(s, lam, start, horizon, seed):
    rnd = random.Random(seed)
    (n, r), t, nxt, ts, qs = start, 0., 0., [0.], [sum(start) / s]
    while t < horizon:
        done, retry, leave, arrive = n * (1 - DELTA * min(1, r / s / KAPPA)), THETA * r, NU * r, lam * s
        total = arrive + done + retry + leave
        t += rnd.expovariate(total)
        u = rnd.random() * total
        if u < arrive:
            if n < s: n += 1
            else: r += 1
        elif u < arrive + done: n -= 1
        elif u < arrive + done + retry:
            if n < s: n += 1; r -= 1
        else: r -= 1
        if t > nxt:
            ts.append(t); qs.append((n + r) / s); nxt += horizon / 1500
    return ts, qs


D = data_folder()
ref = reference(os.path.join(D, 'reference.csv'))
fig, ax = plt.subplots(1, 2, figsize=(6.6, 2.6))
for s, c in zip(SIZES, ('#9ecae1', '#4292c6', BLUE, '#08306b')):
    q, p = np.loadtxt(os.path.join(D, f'distribution_{s}.csv')).T
    ax[0].semilogy(q / s, s * p, color=c, lw=1.4, label=f'{s} servers')
ax[0].set(xlim=(.3, 2.8), ylim=(1e-14, 30), xlabel='customers in system per server', ylabel='stationary density')
ax[0].legend(fontsize=7.5, loc='lower right')
mean, lam = ref['s=200']['mean'] / 200, ref['s=200']['lambda']
for start, c, label, seed, y in (((160, 0), BLUE, 'calm start', 1, .46), ((200, 198), RED, 'congested start', 2, 2.45)):
    ax[1].plot(*path(200, lam, start, 1000, seed), color=c, lw=.7)
    ax[1].text(985, y, label, color=c, ha='right', fontsize=8)
ax[1].axhline(mean, color='k', ls='--', lw=1)
ax[1].text(985, mean + .05, 'true mean', ha='right', fontsize=8)
ax[1].set(ylim=(.4, 2.65), xlabel='time (mean service times)', ylabel='customers in system per server')
fig.tight_layout()
os.makedirs(os.path.join(HERE, 'output'), exist_ok=True)
fig.savefig(os.path.join(HERE, 'output', 'fig_distribution.pdf'), metadata={'CreationDate': None})
print('wrote output/fig_distribution.pdf')
