#!/usr/bin/env bash
# Reproduce the main results. Run from this directory.
#   ./reproduce.sh small   # n = 3..5: optima, bidir check, degree-only barrier  (~1 min)
#   ./reproduce.sh n6      # n = 6: enumeration, bidir check, exact 3/4 and 9/13 certificates (~15 min)
#   ./reproduce.sh local   # local bounds: Theorem 4 (LB), the refuted Conjecture B's right-hand side, W and Proposition 8 (~15 min)
#   ./reproduce.sh errata  # checks behind docs/errata.md (~10 min; needs nauty)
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
    echo "== exact certificates for the exactly-2 optima (5/7 at n=4, 3/4 at n=5)"
    python3 exact2cert.py verify 4; python3 exact2cert.py verify 5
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
    echo "== verify the shipped certificate too (integers, checked as stored)"
    python3 verify_x720.py 6 ../data/patched_mechanism_n6_x720.npy
    echo "== E[LB*] on every 6-vertex class (needs nauty)"
    nauty-geng -q 6 | nauty-directg -q -T | ./lbsweep list
    echo "== the 9/13 mixture, exactly, on n=5,6"
    ./enum 5 2>/dev/null; python3 viewtab.py 5 >/dev/null; ./bprobs 5 0 > bc5.bin
    python3 ver913.py
    ;;
  local)
    echo "== Theorem 4: worst E[LB]/(D1+D2); OK means Conjecture A holds for that pair"
    python3 advlb2.py
    python3 advlb4.py check
    python3 advlb4.py 12
    echo "== right-hand side of Conjecture B (FALSE; these values prove nothing about bidir in general)"
    python3 advlb3.py
    echo "== section 4.2: W(D1,D2) for every open pair with D2 <= 12 (Corollary 9), and Proposition 8 checked"
    python3 advlb4.py W 12 | tail -n 1
    python3 conjB_check.py indep 5
    ;;
  errata)
    echo "== E1: Conjecture B counterexamples (n <= 5) and edge-minimality"
    python3 conjB_check.py 5
    python3 conjB_check.py edges
    echo "== E1: E[LB*] on every 5-vertex class"
    nauty-geng -q 5 | nauty-directg -q -T | ./lbsweep list
    echo "== E2: fewest changed views for n = 3, 4, 5"
    for n in 3 4 5; do python3 minpatch.py $n > minpatch$n.log; head -n 3 minpatch$n.log; done
    echo "== E3: deterministic completing M at lambda = 3/4 (feasible at n=3, not at n=4)"
    python3 m2mip.py 3 0.75; python3 m2mip.py 4 0.75
    echo "== E4: in-degrees plus who voted for whom beats 2/3 at n=4"
    python3 degvote4.py
    echo "== E5: Theorem 4 range"
    python3 advlb4.py check; python3 advlb4.py 12 | grep proves
    echo "== E7: padding never changes bidir's value"
    python3 padcheck.py
    echo "== E9: in-degree-only optima (up to 2 / exactly 2)"
    python3 feat.py | grep full
    ;;
  *) echo "usage: $0 {small|n6|local|errata}"; exit 1;;
esac
