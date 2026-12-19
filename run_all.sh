#!/bin/sh
# Reproduces all computational results of the paper.
#   sh run_all.sh archived   tables and figures from the archived results
#   sh run_all.sh quick      ten new experiments per setting, compared with the archive
#   sh run_all.sh            everything from new simulations
set -e
cd "$(dirname "$0")"
sh build.sh
python3 checks.py
case "$1" in
  archived) F=--expected ;;
  quick) F=; python3 reference.py; python3 experiments.py all --quick ;;
  "") F=; python3 reference.py; python3 experiments.py all ;;
  *) echo "usage: sh run_all.sh [archived|quick]"; exit 1 ;;
esac
for x in table3 table4 table5 figure1 figure2 text_numbers; do echo "== $x"; python3 $x.py $F; done
[ "$1" = archived ] || python3 compare.py
[ -n "$1" ] || python3 timing.py
