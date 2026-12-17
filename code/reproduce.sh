#!/usr/bin/env bash
# Reproduce the main results. Run from this directory.
#   ./reproduce.sh small   # n = 3..5: optima, bidir check, degree-only barrier  (~1 min)
#   ./reproduce.sh n6      # n = 6: enumeration, bidir check, exact 3/4 and 9/13 certificates (~15 min)
#   ./reproduce.sh local   # local lower bounds for Conjecture A (~10 min)
set -euo pipefail
make -s
case "${1:-small}" in
  small)
    echo "== exact optima (at most 2 / exactly 2), n=3,4"
    for n in 3 4; do python3 lp.py $n; done
    echo "== n=5 (enumerate classes, then LP)"
    python3 viewtab.py 5 >/dev/null && ./enum 5 2>/dev/null
    python3 solverows.py 5 atmost | grep RESULT
    python3 solverows.py 5 exact  | grep RESULT
    echo "== bidir below 3/4 on n=5 graphs (expect only the 2-leaf star)"
    ./evalb 5 0.75
    echo "== in-degree-only mechanisms: LP value and dual certificate (expect 2/3)"
    python3 degcert.py
    ;;
  n6)
    echo "== canonical views and all 1,540,944 digraph classes on 6 vertices"
    python3 viewtab.py 6
    ./enum 6 2>/dev/null
    echo "== bidir and bidir-null on every 6-vertex class (expect only the star below 3/4)"
    ./evalb 6 0.75 | tail -n 3
    NULLV=1 ./evaln 6 0.75 | tail -n 3
    ./evalc 6
    echo "== build the patched 3/4 mechanism and verify it exactly"
    ./bprobs 6 0 > bc6.bin
    python3 ipatch.py 6 > ipatch6.log && head -n 4 ipatch6.log
    python3 verify.py 6 patched6.npy
    echo "== verify the shipped certificate too"
    python3 verify.py 6 ../data/patched_mechanism_n6.npy
    echo "== the 9/13 mixture, exactly, on n=5,6"
    ./enum 5 2>/dev/null; python3 viewtab.py 5 >/dev/null; ./bprobs 5 0 > bc5.bin
    python3 ver913.py
    ;;
  local)
    python3 advlb2.py
    python3 advlb3.py
    ;;
  *) echo "usage: $0 {small|n6|local}"; exit 1;;
esac
