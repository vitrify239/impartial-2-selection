# Code guide

Run everything from `code/`. Run `make` first to build the C tools. Generated files (`*.bin`, `*.pkl`, `*.npy`) are written to the current directory and are git‑ignored. `./reproduce.sh {small|n6|local}` runs the main pipelines in order.

## Exact optima (LP)

| File | Usage | What it does |
|---|---|---|
| `lp.py` | `python3 lp.py N` | Builds the LP for $N\le 5$ in Python. It canonicalizes views, deduplicates graphs up to isomorphism, then solves for the best $\alpha$, up to 2 and exactly 2. `lp.get(N)` caches the data in `D{N}.pkl`. |
| `viewtab.py` | `python3 viewtab.py N` | Writes `view{N}.bin`, which maps each view code to its canonical id, and `vrep{N}.bin`, the representatives. Needed for $N=5,6$. About 4 minutes at $N=6$. |
| `enum.c` → `enum` | `./enum N` | Enumerates all $2^{N(N-1)}$ digraphs. Writes `rows{N}c.bin`: one deduplicated constraint row per isomorphism class (view ids, in‑degrees, a representative graph). About 4 minutes at $N=6$. |
| `solverows.py` | `python3 solverows.py N [atmost\|exact] [ipm\|simplex]` | Solves the full LP from `rows{N}c.bin`. At $N=6$ the up‑to‑2 LP needs about 10 minutes of interior point. The exactly‑2 LP at $N=6$ has not been solved: in a 16 GB container the interior‑point solver runs out of memory when it builds its basis (twice), and the first‑order solver (`pdlp`) had not converged when stopped after about 45 minutes (primal infeasibility $5\times10^{-4}$ at its last log). |
| `exact2cert.py` | `python3 exact2cert.py N`, `python3 exact2cert.py verify N` | Exact certificates for the exactly‑2 optima at $N=4,5$. It rebuilds the simplex vertex from its basis in rational arithmetic and writes `data/exact2_nN.txt`. `verify` rechecks the stored file without any solver: budgets exactly 2, $0\le p\le 1$, and the minimum ratio ($5/7$ at $N=4$, $3/4$ at $N=5$). |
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
| `verify.py` | `python3 verify.py N file.npy` | Exact check of a *transformed* floating‑point mechanism. It sets every in‑degree‑0 view to 0, replaces every entry within $10^{-9}$ of bidir's value by bidir's exact value, rationalizes the rest with `limit_denominator(20000)`, and checks the budget and the $3/4$ ratio in integer arithmetic. It does not check the stored floats themselves. |
| `verify_x720.py` | `python3 verify_x720.py N file.npy` | **Exact verification of stored integers.** The file holds $k_v$ with $p_v=k_v/N!$. No rounding or substitution. Checks $0\le k_v\le N!$, the budget and the $3/4$ ratio in integer arithmetic, and counts the views where it differs from bidir. |
| `ver913.py` | `python3 ver913.py` | Exact check of the $9/13$ mixture for $N=5,6$. |
| `mix.py` | `python3 mix.py` | Best mixture $\lambda\cdot$bidir $+(1-\lambda)M$, for $N\le 5$. |
| `m2.py`, `m2mip.py` | `python3 m2mip.py N [lambda]` | Smallest completing mechanism $M$ (LP), and the search for a deterministic $M$ (MIP, floating point). At $\lambda=3/4$, the only value that can work, it is feasible at $N=3$ (four views) and infeasible at $N=4,5$. |
| `minpatch.py` | `python3 minpatch.py N` | Fewest changed views (in‑degree $>0$) that patch bidir to $3/4$, for $N\le 5$. MIP (floating point), then an exact check of the patch found. Gives 3, 5, 7. |
| `patch.py` | `python3 patch.py N` | L1 patch over all views, for $N\le 5$. |

## Barriers and local bounds

| File | Usage | What it does |
|---|---|---|
| `feat.py` | `python3 feat.py` | Optimum for mechanisms that see only in‑degrees: full profile, top 2, or top 1. |
| `feat2.py` | `python3 feat2.py degvote …` | The same, plus which agents voted for me. |
| `degcert.py` | `python3 degcert.py` | Dual certificate for the $2/3$ barrier: the 2‑star and the 3‑cycle. |
| `advlb.py`, `advlb2.py` | `python3 advlb2.py` | Worst‑case local stealer bound (Theorem 4), by brute force over orders. |
| `advlb4.py` | `python3 advlb4.py [DMAX]`, `python3 advlb4.py check`, `python3 advlb4.py W DMAX` | The same bound, exactly, from the law of $(L_x,L_y)$; gives $t(D_2)$ for $D_2\le$ `DMAX`. `check` compares with `advlb.py`. `W` computes $W(D_1,D_2)$, the worst case of Conjecture B's right‑hand side, for every open pair with $D_2\le$ `DMAX` (§4.2; `W 12` takes about 3 minutes). |
| `advlb3.py` | `python3 advlb3.py` | Right‑hand side of Conjecture B: the $LB^*$ bound with fixed (independent) stealer values. Conjecture B is false, so in general these values prove nothing about bidir. They do in the separated case of Proposition 8. |
| `conjB_check.py` | `python3 conjB_check.py [N]`, `python3 conjB_check.py edges` | Exhaustive check of Conjecture B for $n\le N$. Lists all 9 counterexamples at $n=5$, and the graphs where $\mathbb E[LB^*]<3/4$. `edges` checks that none has $\le 4$ arcs. `indep [N]` checks Proposition 8 on every pair that meets its hypotheses, $n\le N$. |
| `lbsweep.c` → `lbsweep` | `nauty-geng -q N \| nauty-directg -q -T \| ./lbsweep [list] [listw] [open]` | Exact $\mathbb E[LB^*]$ and bidir ratio for every class, by $(D_1,D_2)$, $N\le 8$. Counts the classes where Conjecture B′, Conjecture B and the variant $B_W$ fail (§4.2). `listw` lists the $B_W$ failures; `open` keeps only the open pairs. |
| `lbanneal.c` → `lbanneal` | `./lbanneal N D1 D2 yx xy k iters restarts seed ["u>v …"]` | Simulated annealing that tries to refute Conjecture B′ for a fixed $(D_1,D_2)$, $N\le 9$. Without the last argument it fixes the local configuration and starts at random; with it, it starts from the given graph. Each step is evaluated exactly over all $N!$ orders. A failed search is weak evidence (§4.2). |
| `padcheck.py` | `python3 padcheck.py` | Exact check that padding never changes bidir's value (Lemma 1). |
| `degvote4.py` | `python3 degvote4.py` | An exact $637/900$‑optimal mechanism at $n=4$ that sees in‑degrees and who voted for whom. |

## Data

`data/patched_mechanism_n6_x720.npy` holds the certified $3/4$‑optimal mechanism for $n=6$ as integers $k_v$ (int16), with $p_v=k_v/720$. Check it with `verify_x720.py 6`. `data/patched_mechanism_n6.npy` is the same mechanism as float64. 330 of its entries are not the double nearest to $k_v/720$, though all are within $2\times10^{-15}$ of it. Both are indexed by canonical view id; run `python3 viewtab.py 6` to regenerate the id map. Compared with bidir, the mechanism sets the 302 in‑degree‑0 views where bidir is positive to 0 and changes 41 other views: 343 views in all.
