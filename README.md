# Randomized impartial 2‑selection: closing in on 3/4

Computational and theoretical results on a question left open by
[Bjelde, Fischer & Klimm (2017)](https://doi.org/10.1145/3107922):

> How well can a randomized, impartial mechanism select up to two agents?
> The best known mechanism guarantees $2/3$, and for $n\ge 3$ no mechanism can beat $3/4$.

**Main findings**

| | Result | Status |
|---|---|---|
| 1 | The optimum is **exactly 3/4** for $n = 4, 5, 6$ agents. | Proven (computer‑certified) |
| 2 | The optimum for *exactly* two selections is $5/7$ at $n=4$ and $3/4$ at $n=5$. Both of BFK's upper bounds are tight. | Proven (exact certificates) |
| 3 | *Conjecture A:* the known $2/3$ mechanism is $3/4$‑optimal on every graph except one, the 2‑leaf star. | Open. Proven in some cases (§2); checked exhaustively for $n\le 6$ |
| 4 | A simple mechanism that is $\tfrac{9}{13}\approx 0.692 > \tfrac23$‑optimal for **all** $n$. | Conditional on 3 |
| 5 | Mechanisms that only look at in‑degrees can never beat $2/3$. | Proven |

---

## The problem

- **Votes.** $n$ agents vote for each other: a directed graph $G$ with no self‑loops, where an agent may vote for any number of others.
- **Mechanism.** A mechanism outputs a random set $S$ with $|S|\le 2$. An *exact* mechanism always outputs $|S|=2$.
- **Impartiality.** Agent $i$'s probability of being selected, $p_i(G)$, does not depend on $i$'s own votes.
- **α‑optimality.** For every graph,

$$\sum_i p_i(G)\,\delta_i(G)\ \ge\ \alpha\,\bigl(\delta_{(1)}+\delta_{(2)}\bigr),$$

where $\delta_i$ is $i$'s in‑degree and $\delta_{(1)}\ge\delta_{(2)}$ are the two largest in‑degrees.

**Prior work** ([Bjelde, Fischer, Klimm, *ACM TEAC* 2017](https://doi.org/10.1145/3107922)):
- No impartial mechanism is better than $3/4$‑optimal, for any $n\ge 3$. (For $n=2$, selecting both agents is $1$‑optimal.)
- For $n=3$, $3/4$ is achievable with up to two selections, but only $2/3$ with exactly two.
- For *exactly* two selections, Theorem 6.3 bounds $\alpha$ by $2/3$ at $n=3$, $5/7$ at $n=4$ and $3/4$ for $n\ge 5$; the 2‑partition mechanism guarantees $7/12$ for every $n$. (BFK's Table 1 gives $[7/12,\,2/3]$ for exact 2‑selection; by Theorem 6.3 its $2/3$ is the $n=3$ bound. Result 2 above shows the larger bounds are attained at $n=4,5$.)
- For general $n$, the best known mechanism is the randomized bidirectional permutation mechanism (**bidir**). It is $2/3$‑optimal, and tight on the 2‑leaf star.
- The 2025 follow‑up on [selection with predictions](https://arxiv.org/abs/2510.19002) still shows $2/3$ (bidir) as the best known guarantee and $3/4$ as the impossibility bound for $k=2$ (its Figure 1).

---

## 1. Exact optima for small $n$

For a fixed $n$, the best mechanism solves a linear program. Averaging over relabelings, we can assume the mechanism is anonymous, so $p_i$ depends only on $i$'s **view**: $G$ with $i$'s out‑edges deleted and $i$ marked, up to isomorphism. The constraints are one budget row and one ratio row per isomorphism class of graphs.

| $n$ | views | graph classes | optimum, up to 2 | optimum, exactly 2 | BFK upper bounds |
|---|---|---|---|---|---|
| 3 | 10 | 16 | $3/4$ | $2/3$ | $3/4$, $2/3$ (tight, known) |
| 4 | 104 | 218 | $\mathbf{3/4}$ | $\mathbf{5/7}$ | $3/4$, $5/7$ |
| 5 | 3,044 | 9,608 | $\mathbf{3/4}$ | $\mathbf{3/4}$ | $3/4$, $3/4$ |
| 6 | 291,968 | 1,540,944 | $\mathbf{3/4}$ | open | $3/4$, $3/4$ |

- **The $n=6$ certificate is exact.** The file [`data/patched_mechanism_n6_x720.npy`](data/patched_mechanism_n6_x720.npy) stores an explicit mechanism as integers $k_v$, with $p_v=k_v/720$.
  - Compared with bidir, it sets every view in which the agent has in‑degree 0 to 0. That affects 302 views where bidir is positive. It also changes 41 other views.
  - [`code/verify_x720.py`](code/verify_x720.py) checks the stored integers as they are, in exact integer arithmetic on all 1,540,944 classes.
  - The expected number selected is at most 2, so by BFK Lemma 2.1 it is a distribution over sets of size at most 2.
  - Every graph has ratio at least $3/4$; the minimum is exactly $3/4$.
  - The original float64 file [`data/patched_mechanism_n6.npy`](data/patched_mechanism_n6.npy) is the same mechanism up to rounding: every entry is within $2\times10^{-15}$ of $k_v/720$.
- **The exactly‑2 optima are exact too.** [`code/exact2cert.py`](code/exact2cert.py) rebuilds the simplex solution of the exactly‑2 LP in rational arithmetic and checks it on every class. The results are stored in [`data/exact2_n4.txt`](data/exact2_n4.txt) and [`data/exact2_n5.txt`](data/exact2_n5.txt). Every budget is exactly 2, and the minimum ratio is exactly $5/7$ at $n=4$ and $3/4$ at $n=5$. These match BFK's Theorem 6.3 upper bounds, and by BFK Lemma 2.1 the marginals come from a distribution over sets of size exactly 2.
- **The optimum can only fall as $n$ grows.** Adding an ignored isolated agent turns an $(n+1)$‑agent mechanism into an $n$‑agent one. So the up‑to‑2 optimum is non‑increasing in $n$, and $3/4$ is attained for all $3\le n\le 6$.

## 2. bidir has a single weak spot

**bidir.** Draw a uniformly random order $\pi$. Run the BFK extraction mechanism on $\pi$, which gives the *forward winner* $f$, and on the reversed order, which gives the *reverse winner* $r$. Select $\lbrace f,r\rbrace$.

Notation:
- $L_v$ and $R_v$ are the votes $v$ receives from agents before and after it in $\pi$.
- $M_L=\max_v L_v$ and $M_R=\max_v R_v$.
- BFK Lemma 3.3 gives $L_f=M_L$ and $R_r=M_R$.

> **Conjecture A.** For every $n$ and every graph other than the **2‑leaf star** (one agent votes for exactly two others, and everyone else is isolated), bidir is $3/4$‑optimal. On the star it is exactly $2/3$‑optimal.

**Evidence**

| Check | Scope | Result |
|---|---|---|
| exhaustive, exact | all 1,540,943 nonempty classes with $n\le 6$ | only the star is below $3/4$ |
| exhaustive, exact (padding lemma) | every $n$, graphs with $\le 6$ non‑isolated agents | only the star |
| exhaustive via nauty | 7 vertices, no isolated vertex, $\le 12$ arcs (3,329,418 classes), every $n$ | none below $3/4$ |
| simulated annealing, exact | $n=7,8$ | none below $3/4$ |
| Monte Carlo hill‑climbing | $n=16$–$24$, degrees 8–18 | worst found $\approx 0.83$ |

Minimum ratio at $n=6$ by top in‑degrees $(D_1,D_2)$:

| $(D_1,D_2)$ | $(1,1)$ | $(2,1)$ | $(2,2)$ | $D_1\ge 3$ |
|---|---|---|---|---|
| min ratio | $0.667$ (star only) | $0.833$ | $0.75$ | $\ge 0.80$ |

**Proven parts.** Full proofs are in [`docs/proofs.md`](docs/proofs.md).

- **Padding lemma.** Adding isolated agents does not change bidir's value. For every number of added agents it equals the value of *bidir‑null*, which selects nothing in a direction where $M_L=0$. bidir‑null is impartial and does not depend on padding.
- **Key inequality.** Write $V$ for the in‑degree of the selected set. On every order, $V\ \ge\ M_L+M_R$. Also, $f=r$ forces $\delta_f=\Delta$, the maximum in‑degree.
- **Unit case.** If every in‑degree is at most 1, Conjecture A holds.
- **Unbalanced case.** Conjecture A holds if $D_1\ge 3D_2$, or if $D_2\le 12$ and $D_1\ge t(D_2)$, where $t(1),\dots,t(6)=2,4,6,8,9,11$. The full table, up to $t(12)=21$, is in [`docs/proofs.md`](docs/proofs.md#4-local-stealer-bounds). The proof is a local worst‑case bound, computed exactly for every local configuration.
- **Separated case.** Conjecture A holds for every graph that splits into two parts, provided $D_2\le 12$ or $D_1\ge 3D_2$. In the first part only the top two agents receive votes, they cast none, and their voters vote for no one else. The second part is any graph with in‑degrees at most $D_2$ (Corollary 9 in [`docs/proofs.md`](docs/proofs.md#42-repairing-conjecture-b)). In this case the two parts' orders are independent, so the local bound can be taken at its worst fixed outside value, and that worst value is at least $3/4$ for every open pair with $D_2\le 12$ except $(1,1)$, computed exactly.
- **Balanced case in general: open.** An earlier version proposed reducing this case to a single *correlation lemma* (Conjecture B). **Conjecture B is false.** The smallest counterexample has $n=5$ and arcs $3\to0,\ 4\to0,\ 3\to1,\ 4\to1,\ 4\to2$ ([`docs/proofs.md`](docs/proofs.md#41-balanced-cases-conjecture-b-is-false)). On that graph and one other 5‑vertex graph, the bound $LB^*$ itself is below $3/4$, although bidir is above it. So no argument through $LB^*$ can settle the case $(2,2)$. Two natural repairs are also false (§4.2 of the proofs). A weaker statement, Conjecture B′, survives every test so far, but it is not proven and nothing here relies on it.

## 3. A rule above $2/3$ for all $n$ (conditional)

> **Mechanism $\mathcal M_{9/13}$.**
> - With probability $12/13$, run bidir.
> - With probability $1/13$, select every agent whose view is a **star leaf**: its only voter voted for exactly one other agent, and there are no other edges.

**Why it works.**
- It is impartial: both parts are impartial.
- It selects at most 2: at most two agents can have the star‑leaf view in any graph.
- If Conjecture A holds, its guarantee is

$$\min\Bigl(\tfrac{12}{13}\cdot\tfrac23+\tfrac1{13},\ \tfrac{12}{13}\cdot\tfrac34\Bigr)=\tfrac{9}{13}\approx 0.6923 .$$

**Exact check.** For $n=5$ and $n=6$, the minimum ratio over all graphs is exactly $9/13$.

## 4. Structural and negative results

- **Degree information alone is not enough.** Suppose $p_i$ depends only on $\delta_i$ and on the multiset of the others' in‑degrees with $i$'s votes removed. Then $\alpha\le 2/3$ for every $n\ge 3$.
  - In the 2‑leaf star, both leaves see $(1,\lbrace 1,0\rbrace)$.
  - In the directed 3‑cycle, every agent sees the same thing, so $3q\le 2$.
  - The star forces $q\ge\alpha$, so $\alpha\le 2/3$. Padding with isolated agents extends this to every $n$.
  - Slightly more information already beats $2/3$. Let $p_i$ also depend on *which* agents voted for $i$: use the multiset of pairs $(\delta_j-[i\to j],\ [j\to i])$. At $n=4$ an explicit mechanism in this class is exactly $637/900\approx 0.708$‑optimal ([`code/degvote4.py`](code/degvote4.py), exact check). The LP optimum of the class is about $0.708$ (`feat2.py`). Yet the feature still does not show whom $i$'s voters also voted for. So the barrier is specific to in‑degree‑only mechanisms. It does not show that a mechanism must know its voters' other votes.
- **Optimal mechanisms under‑select.** In a 3‑clique, every $3/4$‑optimal mechanism selects only $1.5$ agents in expectation, for every $n\ge 3$. This follows from the three graphs in the proof of BFK's Thm 6.2, so it is not new. The 2‑leaf star forces the star‑leaf probability $p_1\ge 3/4$. The graph $a\leftrightarrow b,\ a\to c,\ b\to c$ forces $2p_1+p_2\le 2$, where $p_2$ is the 3‑clique view. The 3‑clique forces $p_2\ge 1/2$. So $p_2=1/2$.
- **Patching bidir to reach $3/4$.** Count only views in which the agent has in‑degree $>0$; views with in‑degree 0 are set to 0. The fewest changed views is 3, 5 and 7 for $n=3,4,5$ (a MIP over all views, then an exact check: [`code/minpatch.py`](code/minpatch.py)). For $n=6$ the fewest is unknown but at most 36. `ipatch.py` finds a 41‑view patch, which minimizes the $L_1$ distance, not the count. A 36‑view patch, from an external review ([errata](docs/errata.md)), passes an exact check. Of its 36 views, 29 involve all six agents. These counts do not show that $3/4$ needs a global construction.
- **Mixtures have a limit.** For every $n\ge 3$, the mixture $\lambda\cdot\text{bidir}+(1-\lambda)M$ can reach $3/4$ only if $\lambda\le 3/4$. On the 3‑clique, bidir gives each agent $2/3$, and every $3/4$‑optimal mechanism gives $1/2$ (see above). A deterministic $M$ is possible only with $\lambda=3/4$. At $n=3$ one exists: select $i$ when its view is $\lbrace1\to0\rbrace$, $\lbrace1\to0,2\to0\rbrace$, $\lbrace1\to0,1\to2\rbrace$ or $\lbrace1\to0,1\to2,2\to0\rbrace$, with $i$ as agent 0. That mixture is exactly $3/4$‑optimal. At $n=4,5$ the floating‑point MIP (`m2mip.py`) finds none; this is not certified exactly.

## 5. What is new

- **New:** items 1, 2, 4 and 5 of the summary table, and the proven parts of Conjecture A. The earlier claim of a reduction of its balanced case to one lemma is withdrawn: that lemma (Conjecture B) is false.
- **From BFK:** the $3/4$ upper bound, the bidir mechanism, its $2/3$ analysis, and the $n=3$ mechanism.

## Open problems

1. **Prove Conjecture A.** The open part is the balanced range $D_2\le D_1<t(D_2)$, including all $(d,d)$ with $d\ge 2$, outside the separated case. The proposed correlation lemma is false, and the bound $LB^*$ fails at $(2,2)$ ([`docs/proofs.md`](docs/proofs.md#41-balanced-cases-conjecture-b-is-false)). Two sub‑problems would settle it: Conjecture B′, a statement about $LB^*$ that holds on every graph tested ([§4.2](docs/proofs.md#42-repairing-conjecture-b)), and a separate argument for $(2,2)$ that uses the extraction rule's tie‑breaking. A proof makes the $9/13$ rule unconditional and gives the first improvement over $2/3$.
2. **Is $3/4$ achievable for every $n$?** Verified for $3\le n\le 6$.
3. **Exact 2‑selection for $n\ge 6$.** BFK's bound is $3/4$ for every $n\ge 5$, and it is attained at $n=5$. At $n=6$ the LP has about 3 million rows and has not been solved yet (see `solverows.py` in [`docs/code.md`](docs/code.md)).

## Reproducing

Requires Python ≥ 3.10 and a C compiler. `nauty` (`apt install nauty`) is needed for the $LB^*$ sweep in `n6`, for `errata`, and for the 7‑vertex sweep.

```bash
pip install -r requirements.txt
```

```bash
cd code
```

```bash
./reproduce.sh small
```

```bash
./reproduce.sh n6
```

```bash
./reproduce.sh local
```

```bash
./reproduce.sh errata
```

- `small` covers $n\le 5$: optima, the exact exactly‑2 certificates, the bidir check, and the degree‑only barrier. It takes about a minute.
- `n6` enumerates all 6‑vertex classes, checks bidir, and builds and verifies the $3/4$ and $9/13$ certificates exactly. It takes about 15 minutes.
- `local` runs the local bounds: Theorem 4's bound $LB$, the right‑hand side of the refuted Conjecture B, the table of $W$ behind Corollary 9, and the check of Proposition 8. It takes about 15 minutes.
- `errata` runs the checks behind [`docs/errata.md`](docs/errata.md): the Conjecture B counterexamples, minimal patches, the padding equality, and the in‑degree‑only optima. It takes about 10 minutes.

The 7‑vertex sweep:

```bash
nauty-geng -q -d1 7 0:12 | nauty-directg -q -e0:12 -T | ./evalT 0.75 1
```

[`docs/code.md`](docs/code.md) describes every file. [`docs/errata.md`](docs/errata.md) lists the corrections to the first version.

## References

- A. Bjelde, F. Fischer, M. Klimm. *Impartial Selection and the Power of Up to Two Choices.* ACM TEAC 5(4), 2017. [doi:10.1145/3107922](https://doi.org/10.1145/3107922)
- F. Fischer, M. Klimm. *Optimal Impartial Selection.* SIAM J. Comput., 2015. [arXiv:1310.8631](https://arxiv.org/abs/1310.8631)
- J. Cembrano, F. Fischer, M. Klimm. *Impartial Selection with Predictions.* 2025. [arXiv:2510.19002](https://arxiv.org/abs/2510.19002)
- N. Alon, F. Fischer, A. Procaccia, M. Tennenholtz. *Sum of Us: Strategyproof Selection from the Selectors.* TARK 2011.
