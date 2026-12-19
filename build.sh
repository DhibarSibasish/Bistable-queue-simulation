#!/bin/sh
# Compiles the simulator and the exact solver. No libraries other than libm are needed.
set -e
cd "$(dirname "$0")"
mkdir -p bin results
CC=${CC:-gcc}
CFLAGS=${CFLAGS:--O3 -ffp-contract=off}
$CC $CFLAGS src/sim.c -o bin/sim -lm
$CC $CFLAGS src/exact.c -o bin/exact -lm
echo "built bin/sim and bin/exact with: $CC $CFLAGS"
