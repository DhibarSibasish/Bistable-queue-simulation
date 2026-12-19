"""Run times and costs per path quoted in Section 6.2. Output: output/timing.txt with a description of the machine."""
import platform, time
from common import *

L = []
cpu = platform.processor()
if os.path.exists('/proc/cpuinfo'):
    cpu = next((l.split(':')[1].strip() for l in open('/proc/cpuinfo') if l.startswith('model name')), cpu)
L.append(f'processor: {cpu}, {os.cpu_count()} cores visible; system: {platform.platform()}')
L.append('compiler: ' + subprocess.run([os.environ.get('CC', 'gcc'), '--version'], capture_output=True, text=True).stdout.splitlines()[0])
L.append(f'python {platform.python_version()}, numpy {np.__version__}')
for m in 'SO':
    t = time.perf_counter()
    subprocess.run(command(400, LOAD_SIZE[400], 3.2e8, 3, m, 51), check=True, stdout=subprocess.DEVNULL)
    L.append(f'{NAMES[m]}, 400 servers, 3.2e8 transitions, one core: {(time.perf_counter() - t) / 3:.2f} seconds per experiment')
cost, env = [], dict(os.environ, COST='1')
for s in SIZES:
    c = []
    for i in range(2):
        e = subprocess.run(command(s, LOAD_SIZE[s], 2e6 * (s / 50) ** 2, 5, 'O', 770 + i), capture_output=True, text=True, env=env, check=True).stderr
        c += [[float(x) for x in l.split()] for l in e.splitlines()]
    cost.append(np.mean(c, 0))
    L.append(f'{s} servers, transitions per path: calm cycles {cost[-1][0]:.1f}, calm splitting {cost[-1][1]:.1f}, congested cycles {cost[-1][2]:.1f}, '
             f'congested splitting {cost[-1][3]:.1f}; levels {cost[-1][4]:.1f} and {cost[-1][5]:.1f}')
C = np.array(cost)
f = lambda y: np.polyfit(np.log(SIZES), np.log(y), 1)[0]
L.append(f'growth exponents: cost per splitting path {f(C[:, 1]):.1f} (calm), {f(C[:, 3]):.1f} (congested); '
         f'squared levels times cost {f(C[:, 4] ** 2 * C[:, 1]):.1f} (calm), {f(C[:, 5] ** 2 * C[:, 3]):.1f} (congested)')
save('timing.txt', '\n'.join(L))
