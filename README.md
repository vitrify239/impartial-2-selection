# Randomized impartial 2‑selection: closing in on 3/4

Computational and theoretical results on a question left open by
[Bjelde, Fischer & Klimm (2017)](https://doi.org/10.1145/3107922):

> How well can a randomized, impartial mechanism select up to two agents?
> The best known mechanism guarantees $2/3$, and no mechanism can beat $3/4$.

**Main findings**

| | Result | Status |
|---|---|---|
| 1 | The optimum is **exactly 3/4** for $n = 4, 5, 6$ agents. | Proven (computer‑certified) |
| 2 | The optimum for *exactly* two selections is $5/7$ at $n=4$ and $3/4$ at $n=5$. Both of BFK's upper bounds are tight. | Proven (LP) |
| 3 | The known $2/3$ mechanism is $3/4$‑optimal on every graph except one: the 2‑leaf star. | Proven in several cases, verified extensively, open in general |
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
- No impartial mechanism is better than $3/4$‑optimal, for any $n$.
- For $n=3$, $3/4$ is achievable with up to two selections, but only $2/3$ with exactly two.
- For general $n$, the best known mechanism is the randomized bidirectional permutation mechanism (**bidir**). It is $2/3$‑optimal, and tight on the 2‑leaf star.
- The 2025 follow‑up on [selection with predictions](https://arxiv.org/abs/2510.19002) still lists $[2/3,\,3/4]$ as open.

---

## 1. Exact optima for small $n$

For a fixed $n$, the best mechanism solves a linear program. Averaging over relabelings, we can assume the mechanism is anonymous, so $p_i$ depends only on $i$'s **view**: $G$ with $i$'s out‑edges deleted and $i$ marked, up to isomorphism. The constraints are one budget row and one ratio row per isomorphism class of graphs.

| $n$ | views | graph classes | optimum, up to 2 | optimum, exactly 2 | BFK upper bounds |
|---|---|---|---|---|---|
| 3 | 10 | 16 | $3/4$ | $2/3$ | $3/4$, $2/3$ (tight, known) |
| 4 | 104 | 218 | $\mathbf{3/4}$ | $\mathbf{5/7}$ | $3/4$, $5/7$ |
| 5 | 3,044 | 9,608 | $\mathbf{3/4}$ | $\mathbf{3/4}$ | $3/4$, $3/4$ |
| 6 | 291,968 | 1,540,944 | $\mathbf{3/4}$ | — | $3/4$ |

- **The $n=6$ certificate is exact.** The file [`data/patched_mechanism_n6.npy`](data/patched_mechanism_n6.npy) holds an explicit mechanism: bidir with 41 view probabilities changed. Every probability is a multiple of $1/720$. In exact integer arithmetic on all 1,540,944 classes:
  - the expected number selected is at most 2, so by Birkhoff–von Neumann it is a distribution over sets of size at most 2;
  - every graph has ratio at least $3/4$.
- **The optimum can only fall as $n$ grows.** Adding an ignored isolated agent turns an $(n+1)$‑agent mechanism into an $n$‑agent one. So the up‑to‑2 optimum is non‑increasing in $n$, and $3/4$ is attained for all $n\le 6$.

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

- **Padding lemma.** Adding isolated agents only lowers bidir's value. The limit is *bidir‑null*, which selects nothing in a direction where $M_L=0$. bidir‑null is impartial and does not depend on padding.
- **Key inequality.** Write $V$ for the in‑degree of the selected set. On every order, $V\ \ge\ M_L+M_R$. Also, $f=r$ forces $\delta_f=\Delta$, the maximum in‑degree.
- **Unit case.** If every in‑degree is at most 1, Conjecture A holds.
- **Unbalanced case.** If $D_1\ge 3D_2$, or $(D_1,D_2)\in\lbrace(2,1),(4,1),(5,1),(7,1),(4,2),(5,2)\rbrace$, Conjecture A holds. The proof is a local worst‑case bound, checked by exhaustive enumeration of local configurations.
- **Balanced case, reduced.** Here the remaining gap is a single *correlation lemma*, stated in [`docs/proofs.md`](docs/proofs.md#4-balanced-cases-and-the-missing-lemma). If the left and right vote counts of the agents outside the top two are independent of the top two's local order, the bound holds for every pair checked, $(D_1,D_2)$ from $(2,2)$ up to $(6,3)$.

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
  - To beat $2/3$, a mechanism must know **whom its voters also voted for**.
- **Optimal mechanisms deliberately under‑select.** In a 3‑clique they select only $1.5$ agents in expectation. This is what lets each star leaf get $3/4$.
- **$3/4$ is not a local patch of bidir.** The minimal change needed touches 3, 5, 7 and 41 views for $n=3,\dots,6$. Even with heavy penalties on large views, it spreads to views involving all six agents.
- **Mixtures have a limit.** The mixture $\lambda\cdot\text{bidir}+(1-\lambda)M$ can reach $3/4$ for $n\le 5$ only if $\lambda\le 3/4$, and no deterministic $M$ works.

## 5. What is new

- **New:** items 1, 2, 4 and 5 of the summary table, the proven parts of Conjecture A, and the reduction of its balanced case to one lemma.
- **From BFK:** the $3/4$ upper bound, the bidir mechanism, its $2/3$ analysis, and the $n=3$ mechanism.

## Open problems

1. **Prove Conjecture A.** The correlation lemma in [`docs/proofs.md`](docs/proofs.md#4-balanced-cases-and-the-missing-lemma) suffices. A proof makes the $9/13$ rule unconditional and gives the first improvement over $2/3$.
2. **Is $3/4$ achievable for every $n$?** Verified for $n\le 6$. Item 4 suggests a general construction must coordinate globally.
3. **Exact 2‑selection for $n\ge 6$.**

## Reproducing

Requires Python ≥ 3.10, a C compiler, and optionally `nauty` (`apt install nauty`) for the 7‑vertex sweep.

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

- `small` covers $n\le 5$: optima, the bidir check, and the degree‑only barrier. It takes seconds.
- `n6` enumerates all 6‑vertex classes, checks bidir, and builds and verifies the $3/4$ and $9/13$ certificates exactly. It takes about 15 minutes.
- `local` runs the local lower bounds for Conjecture A.

The 7‑vertex sweep:

```bash
nauty-geng -q -d1 7 0:12 | nauty-directg -q -e0:12 -T | ./evalT 0.75 1
```

[`docs/code.md`](docs/code.md) describes every file.

## References

- A. Bjelde, F. Fischer, M. Klimm. *Impartial Selection and the Power of Up to Two Choices.* ACM TEAC 5(4), 2017. [doi:10.1145/3107922](https://doi.org/10.1145/3107922)
- F. Fischer, M. Klimm. *Optimal Impartial Selection.* SIAM J. Comput., 2015. [arXiv:1310.8631](https://arxiv.org/abs/1310.8631)
- J. Cembrano, F. Fischer, M. Klimm. *Impartial Selection with Predictions.* 2025. [arXiv:2510.19002](https://arxiv.org/abs/2510.19002)
- N. Alon, F. Fischer, A. Procaccia, M. Tennenholtz. *Sum of Us: Strategyproof Selection from the Selectors.* TARK 2011.
