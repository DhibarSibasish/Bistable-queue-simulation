# Steady-State Simulation of Bistable Queues

Code and data for the paper "Steady-State Simulation of Bistable Queues: Coverage Failure and Reliable Estimation" (manuscript, 2026).

Sibasish Dhibar, Center for Digital Transformation, TUM School of Management, Technical University of Munich, Heilbronn, Germany (sibasish.dhibar@tum.de)

## 1. Artifacts

| Artifact | Files | Purpose |
|---|---|---|
| Simulation model and estimators | `src/sim.c` | retrial queue, long run, replications, cycles, two-basin estimators |
| Exact solver | `src/exact.c` | stationary distribution by GTH elimination |
| Experiment scripts | `common.py`, `experiments.py`, `reference.py`, `calibrate.py` | all parameters, seeds, and runs |
| Table and figure scripts | `table3.py`, `table4.py`, `table5.py`, `figure1.py`, `figure2.py`, `text_numbers.py` | one script per table and figure |
| Checks | `checks.py`, `compare.py`, `timing.py` | exact checks, comparison with the archive, run times |
| Data | `expected/` | archived results of all 9,804 experiments behind the paper |

No external data are used. Tables 1 and 2 of the paper are literature comparisons and contain no computed values.

## 2. Requirements

- Linux or macOS with a C compiler (gcc or clang). Only the C standard library is used.
- Python 3.9 or later with `numpy` and `matplotlib`.
- About 2 GB of memory. Two or more processor cores are useful but not necessary.

Tested on Ubuntu 24.04, gcc 13.3.0, Python 3.13.18, numpy 2.5.3, matplotlib 3.11.2, on an Intel Xeon at 2.30 GHz with two cores. Other Python versions and macOS have not been tested.

On Ubuntu:

    sudo apt install gcc python3 python3-venv
    python3 -m venv env && . env/bin/activate
    pip install -r requirements.txt

## 3. Quick start

Download the repository (green button Code, then Download ZIP), or clone it:

    git clone https://github.com/DhibarSibasish/bistable-queue-simulation.git
    cd bistable-queue-simulation

Run all commands from this folder. Times refer to two cores.

| Command | What it does | Time |
|---|---|---|
| `sh run_all.sh archived` | tables and figures from the archived results | under 1 minute |
| `sh run_all.sh quick` | ten new experiments per setting, compared with the archive | about 4 minutes |
| `sh run_all.sh` | everything from new simulations | about 45 minutes |

New results are written to `results/`, tables and figures to `output/`. The quick mode tests the installation. Its tables are based on few experiments and therefore differ from the paper, but each of its experiments must agree with the archive. `compare.py` should end with `RESULT: all repeated experiments agree`.

## 4. Scripts by table and figure

First compile with `sh build.sh`. Each table and figure script reads `results/`, or the archive if `--expected` is added.

| Item in the paper | Simulation | Script | Output |
|---|---|---|---|
| Figure 1 | `reference.py` | `figure1.py` | `output/fig_distribution.pdf` |
| Figure 2 | `reference.py`, `experiments.py size` (20 min) | `figure2.py` | `output/fig_results.pdf` |
| Table 3 | `reference.py`, `experiments.py size` | `table3.py` | `output/table3.tex` |
| Table 4 | `reference.py`, `experiments.py sweep` (17 min) | `table4.py` | `output/table4.tex` |
| Table 5 | `experiments.py h2` (5 min) | `table5.py` | `output/table5.tex` |
| Numbers in the text of Section 6 | all of the above | `text_numbers.py` | `output/text_numbers.txt` |
| Exact checks in Section 6.1 | none | `checks.py` | screen |
| Run times and costs per path in Section 6.2 | none | `timing.py` | `output/timing.txt` |

The arrival rates in `common.py` were computed by `calibrate.py`, which can be run again in a few seconds.

## 5. Settings

| Setting | Value |
|---|---|
| Retry, abandonment, slowdown parameters | theta = 1, nu = 0.2, delta = 0.4, kappa = 0.5 |
| Sets | A = {n + r <= round(lambda s)}, B = {n + r >= round(s(1 + (lambda - 1 + delta)/nu))} |
| Batches, replications, macroreplications | 20 each, t quantile 2.093 |
| Pilot, per side | 40 cycles discarded, 200 paths per stage, levels at the 0.8 quantile |
| Variance of the cycle terms | 400 pilot cycles in 20 batches |
| Minimum share of a stage | one quarter of the average weight |
| Warm-up in each macroreplication | one tenth of the recorded cycles |
| Random numbers | xoshiro256+, state set by splitmix64 from (seed, experiment, method) |

Budgets, numbers of experiments, and seeds are listed at the top of `experiments.py`. Every setting is run in two halves with fixed seeds, so the results do not depend on the number of cores.

## 6. Reproducibility of the numbers

A full run with this package reproduced all 9,804 archived experiments exactly. The quick runs of `experiments.py size` with `clang -O2` and with `gcc -O3 -march=native` also agreed exactly. Other processors may round differently in the last digit. In rare cases this can change a sample path, and the affected experiment then differs from the archive. Run times depend on the machine.

## 7. Format of the result files

`size.csv`, `sweep.csv`, and `h2.csv` contain one row per experiment: setting, method, seed, number of the experiment, estimate, half-width, transitions used, estimated congested weight, mean phase durations D_A and D_B, numbers of levels on both sides, and share of the budget for cycles. Columns that do not apply to a method are zero. An undefined estimate is `nan`.

Methods: S long run from the calm state, B long run from the congested state, R replications, C cycles without splitting, E two-basin with equal division, O two-basin with allocation and repeated starting state, F two-basin with allocation and recycled starting state.

`reference.csv` contains the exact stationary mean, weight, local means, truncation probability, and mean orbit. `distribution_<s>.csv` contains the exact distribution of the number in system.

## 8. License

Code: MIT License, see `LICENSE`. Data in `expected/`: CC BY 4.0, see `expected/LICENSE.md`.

## 9. Citation

Please cite the paper if you use this code. The entry in `CITATION.cff` is shown by GitHub under "Cite this repository".
