# Code guide

Run everything from `code/`. Run `make` first to build the C tools. Generated files (`*.bin`, `*.pkl`, `*.npy`) are written to the current directory and are git‑ignored. `./reproduce.sh {small|n6|local}` runs the main pipelines in order.

## Exact optima (LP)

| File | Usage | What it does |
|---|---|---|
| `lp.py` | `python3 lp.py N` | Builds the LP for $N\le 5$ in Python. It canonicalizes views, deduplicates graphs up to isomorphism, then solves for the best $\alpha$, up to 2 and exactly 2. `lp.get(N)` caches the data in `D{N}.pkl`. |
| `viewtab.py` | `python3 viewtab.py N` | Writes `view{N}.bin`, which maps each view code to its canonical id, and `vrep{N}.bin`, the representatives. Needed for $N=5,6$. About 4 minutes at $N=6$. |
| `enum.c` → `enum` | `./enum N` | Enumerates all $2^{N(N-1)}$ digraphs. Writes `rows{N}c.bin`: one deduplicated constraint row per isomorphism class (view ids, in‑degrees, a representative graph). About 4 minutes at $N=6$. |
| `solverows.py` | `python3 solverows.py N [atmost\|exact] [ipm\|simplex]` | Solves the full LP from `rows{N}c.bin`. At $N=6$ this needs about 10 minutes of interior point. |
| `canon.py` | `python3 canon.py N` | Finds a $3/4$ mechanism that minimizes total probability, and prints it. |

## The bidirectional permutation mechanism

| File | Usage | What it does |
|---|---|---|
| `bidir.h`, `bidirnull.h` | (headers) | Exact bidir and bidir‑null probabilities, by enumerating all $N!$ orders. |
| `evalb.c` | `./evalb N thr` | Ratio of bidir on every class in `rows{N}c.bin`. Lists the graphs below `thr`. |
| `evaln.c` | `NULLV=1 ./evaln N thr` | Same, for bidir‑null. This covers all graphs with at most $N$ active agents, for every $n$. |
| `evalc.c` | `./evalc N` | Minimum bidir‑null ratio for each top in‑degree pair $(D_1,D_2)$. |
| `evalT.c` | `nauty-geng -q -d1 7 0:M \| nauty-directg -q -e0:M -T \| ./evalT 0.75 1` | Sweep over sparse 7‑vertex digraphs from nauty. |
| `anneal.c` | `./anneal N iters restarts seed` | Simulated annealing for low bidir ratios, excluding the star. Exact, $N\le 8$. |
| `mc.c` | `./mc N iters samples seed density` | Monte Carlo hill‑climbing on larger graphs, $N\le 48$. |
| `mech.py` | `python3 mech.py` | Python reference implementation of bidir, with an impartiality spot check. |
| `gs.c` | `./gs` | Spare selection budget in the family of graphs containing a star‑leaf view. |

## Patches, mixtures and certificates

| File | Usage | What it does |
|---|---|---|
| `bprobs.c`, `bprobsn.c` | `./bprobs N 0 > bcN.bin`, `./bprobsn N 0 > bcnN.bin` | Bidir and bidir‑null counts for each class. |
| `load.py` | (module) | Loads `rows{N}c.bin`, maps views, and attaches bidir probabilities. |
| `ipatch.py` | `python3 ipatch.py N` | Smallest change, in L1 distance, to bidir that reaches $3/4$. Grows the set of patched views until feasible. Writes `patched{N}.npy`. |
| `ipatchn.py`, `wpatch.py` | `python3 wpatch.py N null 6` | The same on bidir‑null, or with a penalty on large views. |
| `verify.py` | `python3 verify.py N file.npy` | **Exact verification** of a view‑based mechanism. Rationalizes it and checks the budget and the $3/4$ ratio in integer arithmetic. |
| `ver913.py` | `python3 ver913.py` | Exact check of the $9/13$ mixture for $N=5,6$. |
| `mix.py` | `python3 mix.py` | Best mixture $\lambda\cdot$bidir $+(1-\lambda)M$, for $N\le 5$. |
| `m2.py`, `m2mip.py` | `python3 m2mip.py N [lambda]` | Smallest completing mechanism $M$ (LP), and the search for a deterministic $M$ (MIP, infeasible). |
| `patch.py` | `python3 patch.py N` | L1 patch over all views, for $N\le 5$. |

## Barriers and local bounds

| File | Usage | What it does |
|---|---|---|
| `feat.py` | `python3 feat.py` | Optimum for mechanisms that see only in‑degrees: full profile, top 2, or top 1. |
| `feat2.py` | `python3 feat2.py degvote …` | The same, plus which agents voted for me. |
| `degcert.py` | `python3 degcert.py` | Dual certificate for the $2/3$ barrier: the 2‑star and the 3‑cycle. |
| `advlb.py`, `advlb2.py` | `python3 advlb2.py` | Worst‑case local stealer bound (Theorem 4). |
| `advlb3.py` | `python3 advlb3.py` | Tighter bound with independent stealers (Conjecture B). |

## Data

`data/patched_mechanism_n6.npy` holds the view probabilities of the certified $3/4$‑optimal mechanism for $n=6$. Entries are indexed by canonical view id: run `python3 viewtab.py 6` to regenerate the id map.
