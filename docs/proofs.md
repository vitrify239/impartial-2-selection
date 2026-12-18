# Proofs and technical details

Notation follows the [README](../README.md).
- $G$ is a digraph on $[n]$ with no self‑loops.
- $\delta_v$ is $v$'s in‑degree.
- $D_1\ge D_2$ are the two largest in‑degrees, and $\Delta=D_1$.
- For an order $\pi$:
  - $L_v$ is the number of $v$'s in‑neighbours placed before $v$, and $R_v=\delta_v-L_v$;
  - $M_L=\max_v L_v$ and $M_R=\max_v R_v$;
  - $V$ is the in‑degree of the set selected by bidir.

## 0. The mechanisms

**Extraction mechanism** (BFK, Alg. 2). The candidate starts as $w=\pi_1$ with $d=0$. For $j=2,\dots,n$, let $i=\pi_j$. If the votes into $i$ from $\pi_{<j}\setminus\lbrace w\rbrace$ number at least $d$, then set $w\leftarrow i$ and $d\leftarrow L_i$. Return $w$.

**BFK Lemma 3.3.** The returned vertex $f$ satisfies $L_f=M_L$.

**bidir** (BFK, Alg. 1 and 5). Draw a uniform random $\pi$. Let $f$ be the extraction winner on $\pi$ and $r$ the winner on the reversed order, so $R_r=M_R$. Select $\lbrace f,r\rbrace$.

**bidir‑null.** Same as bidir, but a direction with $M_L=0$ (respectively $M_R=0$) selects nothing.

## 1. Padding lemma

> **Lemma 1.** Let $H$ be a graph and $H_k$ be $H$ plus $k$ isolated agents. Then:
> - bidir‑null gives each agent of $H$ the same probability in $H_k$ for every $k$;
> - $\mathbb E[V_{\text{bidir}}(H_k)]=\mathbb E[V_{\text{bidir-null}}(H)]$ for every $k\ge 0$, so padding never changes bidir's value;
> - bidir‑null is impartial.

*Proof.*

1. **Isolated agents never change the candidate state.** An isolated agent $z$ receives no votes, so it replaces the candidate only when $d=0$. When the candidate is $z$, the next agent $i$ always replaces it, because $L_i\ge 0=d$, and then $d=L_i$. Without $z$, the old candidate $w$ (with $d=0$) would have been replaced by $i$ too, since $L_i-[w\to i]\ge 0$, with the same new state.
2. **The forward run is unchanged when $M_L\ge 1$.** By Lemma 3.3, if $M_L\ge 1$ the final candidate has $d\ge 1$, so it is the same $H$‑vertex as in the run on $H$ alone.
3. **The case $M_L=0$.** Every agent replaces the current candidate, so the winner is the last agent $\pi_n$ overall. All of $\pi_n$'s in‑neighbours come before it, so $\delta_{\pi_n}=L_{\pi_n}\le M_L=0$. So the agent that bidir selects here, and bidir‑null does not, has in‑degree 0 and adds nothing to $V$. This gives the equality. The relative order of $H$'s agents is uniform for every $k$, which gives the independence from $k$. (An earlier version stated only $\ge$. `code/padcheck.py` checks the equality exactly for every $H$ on at most 5 vertices.)
4. **Impartiality.** If $M_L=0$, the winner is $\pi_n$. Every vote cast by $\pi_n$ points backwards, so whether $M_L=0$ does not depend on $\pi_n$'s votes. Every other agent is not chosen in that direction either way. $\square$

**Consequence.** To check bidir on every graph that has at most $h$ non‑isolated agents, for every $n$, it suffices to run bidir‑null on all graphs with $h$ vertices.

## 2. The key inequality

> **Lemma 2.** For every $\pi$, $V\ge M_L+M_R$. If $f=r$, then $\delta_f=M_L+M_R=\Delta$.

*Proof.*
- **If $f\ne r$:** $V=\delta_f+\delta_r\ge L_f+R_r=M_L+M_R$.
- **If $f=r$:** $V=\delta_f=L_f+R_f=M_L+M_R\ge L_x+R_x=\Delta$ for a maximum‑degree agent $x$. Since $\delta_f\le\Delta$, equality holds.
- **bidir‑null:** a direction that selects nothing has $M=0$, so the bound still holds. $\square$

The same lemma shows bidir is $1/2$‑optimal, since $V\ge\Delta$.

**A trivial case.** If $D_1\ge 3D_2$, then $V\ge\Delta\ge\tfrac34(D_1+D_2)$.

## 3. The unit case

> **Theorem 3.** Suppose every in‑degree is at most 1, and $D_1=D_2=1$. Then bidir is $3/4$‑optimal unless the edge set is exactly $\lbrace a\to b,\ a\to c\rbrace$.

*Proof.*

1. **Reduce to one probability.** Here $M_L\in\lbrace 0,1\rbrace$, and $M_L=1$ exactly when some edge points forward in $\pi$. By Lemma 2 and the symmetry $\pi\leftrightarrow\bar\pi$,
$$\mathbb E V\ \ge\ 2\,\Pr[M_L=1]=2\bigl(1-\Pr[\text{every edge points backward}]\bigr).$$
It suffices to show $\Pr[\text{all backward}]\le 1/4$.
2. **Two edges with different sources.** Take $e=(a\to b)$ and $e'=(c\to d)$ with $a\ne c$. Then $b\ne d$, because in‑degrees are at most 1. The probability that both point backward is:
   - $1/4$ if the edges are disjoint;
   - $1/6$ if they form a path, $a\to b\to d$ or $c\to a\to b$;
   - $0$ if they form a 2‑cycle.
3. **All edges share one source.** If the graph is a $k$‑star $a\to b_1,\dots,b_k$, the probability is $1/(k+1)$. This is at most $1/4$ if and only if $k\ge 3$.
4. **Conclude.** Every edge set other than the exact 2‑star contains a pair of edges with different sources, or is a $k$‑star with $k\ge 3$. In either case $\mathbb E V\ge 3/2=\tfrac34(D_1+D_2)$. $\square$

## 4. Local stealer bounds

Fix top‑two agents $x,y$ with $\delta_x=D_1\ge\delta_y=D_2$, so every other agent $z$ has $\delta_z\le D_2$. Write $m_L=\max(L_x,L_y)$ and $m_R=\max(R_x,R_y)$.

**Where the forward winner can be.** By Lemma 3.3, $f$ is one of the following:
- $x$, if $L_x=m_L=M_L$;
- $y$, if $L_y=m_L=M_L$;
- an outsider $z$ with $\delta_z\ge L_z=M_L\ge m_L$. This needs $m_L\le D_2$.

The reverse winner $r$ has the same three options, with $R$ in place of $L$.

**If $f=r=z$ is an outsider**, then $\delta_z\ge m_L+m_R$.

So for every $\pi$,

$$V\ \ge\ LB(L_x,L_y,R_x,R_y):=\min_{\text{admissible }(f,r)}\Bigl[\operatorname{val}(f)+\operatorname{val}(r)\,[f\ne r\text{ or both outsiders}]\Bigr],$$

with $\operatorname{val}(x)=D_1$, $\operatorname{val}(y)=D_2$ and $\operatorname{val}(\text{outsider})=m_L$ (or $m_R$).

**What the bound depends on.** $LB$ depends only on the relative order of $x$, $y$ and their in‑neighbours. Its distribution is fixed by $(D_1, D_2)$ and the *local configuration*:
- whether $y\to x$;
- whether $x\to y$;
- the number $k$ of shared in‑neighbours.

`code/advlb.py` and `code/advlb2.py` enumerate every configuration exactly, by brute force over orders. `code/advlb4.py` computes the same values exactly from the law of $(L_x,L_y)$, which reaches larger degrees. It agrees with `advlb.py` on all 71 configurations with $D_1+D_2\le 6$.

> **Theorem 4 (computer‑assisted).** Conjecture A holds whenever $D_1\ge 3D_2$, or $D_2\le 12$ and $D_1\ge t(D_2)$, with $t$ as in the table below.

| $D_2$ | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| $t(D_2)$ | 2 | 4 | 6 | 8 | 9 | 11 | 13 | 14 | 16 | 18 | 19 | 21 |

For $t(D_2)\le D_1<3D_2$ the worst $\mathbb E[LB]/(D_1+D_2)$ over configurations is at least $3/4$, and for $D_2\le D_1<t(D_2)$ it is below $3/4$. The case $D_1\ge 3D_2$ is the trivial case of §2. Some exact values:

| $(D_1,D_2)$ | $(2,1)$ | $(4,2)$ | $(5,2)$ | $(6,3)$ | $(7,3)$ | $(8,3)$ | $(8,4)$ | $(9,5)$ |
|---|---|---|---|---|---|---|---|---|
| worst $\mathbb E[LB]/(D_1+D_2)$ | $3/4$ | $41/54$ | $115/147$ | $55/72$ | $7/9$ | $87/110$ | $23/30$ | $58/77$ |

| $(D_1,D_2)$ | $(d,d)$, $d\le 12$ | $(3,2)$ | $(4,3)$ | $(5,3)$ | $(5,4)$ | $(6,4)$ | $(7,4)$ |
|---|---|---|---|---|---|---|---|
| worst $\mathbb E[LB]/(D_1+D_2)$ | $2/3$ | $53/75$ | $29/42$ | $41/56$ | $43/63$ | $143/200$ | $41/55$ |

*Correction.* An earlier version listed only $(2,1),(4,1),(5,1),(7,1),(4,2),(5,2)$ besides $D_1\ge 3D_2$. Three of those six are already covered by $D_1\ge 3D_2$. It also claimed that every other pair falls below $3/4$, which is false: $(6,3)$ and many more pairs are proven by the same bound.

The pairs with $D_2\le D_1<t(D_2)$, including every balanced pair $(d,d)$ with $d\ge 2$, remain open. For $D_2>12$ only $D_1\ge 3D_2$ is proven.

### 4.1 Balanced cases: Conjecture B is false

**Why the bound fails when $D_1\approx D_2$.** It lets outsiders steal *both* slots at the minimum possible value on *every* order. A real graph cannot do that: an outsider's left count $L_z$ is itself random.

**A tighter bound.** Let $Z_L=\max_{z\ne x,y}L_z$ and $Z_R=\max_{z\ne x,y}R_z$. The case analysis above gives, for every $\pi$,

$$V\ \ge\ LB^{*}(L_x,L_y,Z_L,Z_R).$$

Here an outsider is forced into $f$ when $Z_L>m_L$, is excluded when $Z_L<m_L$, and may take $f$ when $Z_L=m_L$. In every case its value is at least $Z_L$, and symmetrically for $r$. This bound is valid: `code/conjB_check.py` and `code/lbsweep.c` assert $V\ge LB^*$ on every order of every graph they check.

An earlier version of this section proposed the following as the one missing lemma. **It is false.**

> **Conjecture B (correlation lemma) — FALSE.** For every graph and a suitable choice of top pair,
> $$\mathbb E\bigl[LB^{*}(L_x,L_y,Z_L,Z_R)\bigr]\ \ge\ \min_{z_L,z_R\in\lbrace 0,\dots,D_2\rbrace}\mathbb E\bigl[LB^{*}(L_x,L_y,z_L,z_R)\bigr].$$

It would hold if $(Z_L,Z_R)$ were independent of the local order of $x$, $y$ and their in‑neighbours. In real graphs it need not be.

**Counterexample (smallest).** Take $n=5$ and the arcs $3\to0,\ 4\to0,\ 3\to1,\ 4\to1,\ 4\to2$.
- The in‑degrees are $(2,2,1,0,0)$, so $(D_1,D_2)=(2,2)$. The valid top pairs are $(0,1)$ and $(1,0)$.
- For both pairs, $\mathbb E[LB^*(L_x,L_y,Z_L,Z_R)]=89/30$, a ratio of $0.742$.
- The right‑hand side is $3=\tfrac34(D_1+D_2)$.
- bidir itself has $\mathbb E[V]=97/30$, a ratio of $0.808$. So this graph does not contradict Conjecture A.
- *Why it fails.* Outsider 2's only voter, agent 4, is a shared in‑neighbour of $x$ and $y$. So $Z_L$ moves with $(L_x,L_y)$. Given $(L_x,L_y)=(0,0)$, $\Pr[Z_L=1]=3/10$. Given $(L_x,L_y)=(2,2)$, it is $7/10$.

*Minimality.* No counterexample has at most 4 vertices (exhaustive). None has at most 4 arcs, on any number of vertices. Both sides are unchanged by adding isolated agents, so it suffices to check all graphs with at most 4 arcs and at most 8 non‑isolated agents.

*All counterexamples with $n\le 5$* (9 classes; `code/conjB_check.py` lists them): two with $(D_1,D_2)=(2,2)$, the graph above and the same graph plus $3\to4$; five with $(3,2)$; and two with $(4,2)$. So restricting Conjecture B to larger degrees does not save it.

**$LB^*$ itself fails at $(2,2)$.** On the two $(2,2)$ counterexamples, $\mathbb E[LB^*]=89/30<3=\tfrac34(D_1+D_2)$ for every valid pair. So no argument of the form $\mathbb E[V]\ge\mathbb E[LB^*]\ge\tfrac34(D_1+D_2)$ can settle $(2,2)$, whatever replaces Conjecture B. At $n=6$, an exact sweep of all 1,540,943 classes (`code/lbsweep.c`) finds 11 non‑star classes where $\mathbb E[LB^*]<\tfrac34(D_1+D_2)$ for every valid pair. All have $(D_1,D_2)=(2,2)$. The lowest ratio is $2120/2880\approx 0.736$, for the arcs $4\to0,\ 5\to0,\ 4\to1,\ 5\to1,\ 4\to2,\ 5\to3$, where bidir gets $0.792$. For every other pair $(D_1,D_2)$ with $n\le 6$, some valid pair has $\mathbb E[LB^*]\ge\tfrac34(D_1+D_2)$. The lowest such value is $0.76$, at $(3,2)$.

**The right‑hand side, for the record.** `code/advlb3.py` computes $\min_{z}\mathbb E[LB^*(L_x,L_y,z_L,z_R)]$ exactly, worst case over configurations. Its label `>=3/4` means only that this number is at least $3/4$. It no longer implies anything about bidir.

| $(D_1,D_2)$ | $(2,1)$ | $(2,2)$ | $(3,2)$ | $(3,3)$ | $(4,2)$ | $(4,3)$ | $(4,4)$ | $(5,3)$ | $(5,4)$ | $(6,3)$ | $(6,4)$ | $(7,4)$ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | $3/4$ | $3/4$ | $19/25$ | $23/30$ | $7/9$ | $47/60$ | $4/5$ | $263/336$ | $758/945$ | $265/336$ | $1111/1400$ | $523/660$ |

These values do **not** grow monotonically with degree: $(4,3)$ gives $0.7833$ but $(5,3)$ gives $0.7827$, and $(5,4)>(6,4)>(7,4)$. A finite table cannot show that the bound stays above $3/4$ for all pairs.

**Where correlation comes from.** Correlation needs shared vertices: outsiders that are in‑neighbours of $x$ or $y$, or that share in‑neighbours with them, as in the counterexample. The exhaustive checks of *bidir* cover all graphs with at most 6 non‑isolated agents, and 7 non‑isolated agents with at most 12 arcs. They are checks of Conjecture A, not of any bound.

### 4.2 Repairing Conjecture B

This section records what survives of Conjecture B, and the repairs that do not. The balanced range $D_2\le D_1<t(D_2)$ remains open.

**The right‑hand side as one number.** Let

$$W(D_1,D_2)\ :=\ \frac{1}{D_1+D_2}\ \min_{\text{configurations}}\ \min_{z_L,z_R\in\lbrace 0,\dots,D_2\rbrace}\ \mathbb E\bigl[LB^{*}(L_x,L_y,z_L,z_R)\bigr],$$

the worst case of Conjecture B's right‑hand side. `python3 code/advlb4.py W 12` computes it exactly for every open pair with $D_2\le 12$ (63 pairs, about 3 minutes). In every case the worst configuration is $(0,0,D_2)$: no arc between $x$ and $y$, and every in‑neighbour of $y$ shared with $x$. Over all 63 pairs,

$$W(D_1,D_2)\ \ge\ \tfrac34\qquad\text{except } W(1,1)=\tfrac23,$$

with equality only at $(2,2)$. Some values: $W(3,2)=19/25$, $W(3,3)=23/30$, $W(4,3)=47/60$, $W(5,3)=263/336$, $W(4,4)=4/5$, $W(d,d)\ge 4/5$ for $4\le d\le 12$. The smallest value with $D_2\ge 9$ is $W(15,9)=667/816\approx 0.817$.

**What is proven: no correlation, no problem.**

> **Proposition 8.** Let $x,y$ be a top pair with $D_2\ge 1$. Suppose that
> (a) every in‑neighbour of $x$ or $y$ has in‑degree $0$, and
> (b) no agent of $A=\lbrace x,y\rbrace\cup N^-(x)\cup N^-(y)$ votes for an agent outside $A$.
> Then $(Z_L,Z_R)$ is independent of $(L_x,L_y)$, Conjecture B holds for $(x,y)$, and $\mathbb E[V]\ge W(D_1,D_2)\,(D_1+D_2)$.

*Proof.* By (a), $x$ and $y$ vote for nobody in $A$: a vote for the other, or for one of their in‑neighbours, would give an in‑neighbour of $x$ or $y$ positive in‑degree. By (a) no agent outside $A$ votes into $A$, and by (b) no agent of $A$ votes out of it. So $G$ is the disjoint union of $G[A]$ and $H=G-A$, and every arc of $G[A]$ points to $x$ or $y$.
- $(L_x,L_y)$ depends only on the relative order of $A$ in $\pi$.
- Every outsider in $A$ has $L_z=R_z=0$. Every outsider $z\notin A$ has all its in‑neighbours in $H$, so $L_z$ and $R_z$ depend only on the relative order of $H$.
- For a uniform $\pi$, the relative orders of $A$ and of $V\setminus A$ are independent.

Hence $(Z_L,Z_R)$ is independent of $(L_x,L_y)$. It takes values in $\lbrace 0,\dots,D_2\rbrace^2$, because $L_z\le\delta_z\le D_2$. Conditioning on $(Z_L,Z_R)$,

$$\mathbb E[V]\ \ge\ \mathbb E\bigl[LB^*(L_x,L_y,Z_L,Z_R)\bigr]=\sum_{z}\Pr[Z=z]\,\mathbb E\bigl[LB^*(L_x,L_y,z)\bigr]\ \ge\ \min_{z}\mathbb E\bigl[LB^*(L_x,L_y,z)\bigr].$$

The last term is at least $W(D_1,D_2)(D_1+D_2)$ by definition. $\square$

> **Corollary 9.** Conjecture A holds for every graph that has a top pair satisfying (a) and (b), provided $D_2\le 12$ or $D_1\ge 3D_2$. In words, $G$ is the disjoint union of a graph $H$ with in‑degrees at most $D_2$ and a part in which only $x$ and $y$ receive votes and $x$, $y$ cast none.

*Proof.* If $D_1\ge t(D_2)$ or $D_1\ge 3D_2$, this is Theorem 4. If $D_2\le D_1<t(D_2)$ and $(D_1,D_2)\ne(1,1)$, then $W\ge 3/4$ by the computation above. If $(D_1,D_2)=(1,1)$, every in‑degree is at most 1 and Theorem 3 applies. (For $(1,1)$, the 2‑leaf star satisfies (a) and (b) and is the exception.) $\square$

`python3 code/conjB_check.py indep 5` checks Proposition 8 on every valid pair meeting (a) and (b) with $n\le 5$ (99 pairs; no failure of Conjecture B). Corollary 9 is narrow. It is the case in which the counterexamples to Conjecture B cannot occur, because their failure comes from outsiders that share voters with $x$ and $y$.

**Repairs that fail.** Each of these was tested before being stated, and each is refuted exactly.

| candidate | statement | refuted by |
|---|---|---|
| B restricted to larger degrees | Conjecture B for $D_1+D_2\ge 5$ | $n=5$: five classes with $(3,2)$ and two with $(4,2)$ (§4.1) |
| $B_W$ | some valid pair has $\mathbb E[LB^*]\ge W(D_1,D_2)(D_1+D_2)$, for $(D_1,D_2)\ne(1,1)$ | see below |

$B_W$ would have been enough, since $W\ge 3/4$. It fails because correlation can push $\mathbb E[LB^*]$ slightly below its value at every fixed $z$, even in the worst configuration. Witnesses (exact; `code/lbsweep.c` with option `listw`, rechecked by `code/conjB_check.py`):
- outside $(2,2)$, smallest: $n=6$, arcs $0\to2,\ 0\to3,\ 0\to4,\ 5\to0,\ 1\to3,\ 1\to4,\ 1\to5,\ 2\to4,\ 5\to3,\ 5\to4$, with $(D_1,D_2)=(4,3)$. Here $\mathbb E[LB^*]/(D_1+D_2)=1973/2520$, below $W(4,3)=47/60=1974/2520$. bidir gets $0.844$.
- $n=7$, $(4,3)$: arcs $0\to5,\ 0\to6,\ 1\to5,\ 1\to6,\ 2\to5,\ 2\to6,\ 3\to6,\ 6\to4$, ratio $27600/35280\approx 0.78231$.
- $n=7$, $(5,3)$: arcs $0\to4,\ 0\to5,\ 0\to6,\ 4\to1,\ 1\to6,\ 2\to5,\ 2\to6,\ 3\to6,\ 4\to5,\ 4\to6$, ratio $1127/1440\approx 0.78264$, below $W(5,3)\approx 0.78274$.

Counts: at $n=6$, $B_W$ fails on 11 classes with $(2,2)$ and 2 with $(4,3)$. On 7 agents with no isolated agent and at most 10 arcs, it fails on 35 classes with $(2,2)$, 30 with $(4,3)$ and 1 with $(5,3)$. In each witness outside $(2,2)$, $\mathbb E[LB^*]$ is still well above $3/4$.

**What remains: a conjecture, not a proof.** The weakest statement that would serve is

> **Conjecture B′.** For every graph with $(D_1,D_2)\notin\lbrace(1,1),(2,2)\rbrace$, some valid top pair has $\mathbb E\bigl[LB^{*}(L_x,L_y,Z_L,Z_R)\bigr]\ \ge\ \tfrac34(D_1+D_2)$.

B′ is not a reduction in the usual sense. It is a statement about the bound rather than about bidir, and on its range it is *stronger* than Conjecture A, since $\mathbb E[V]\ge\mathbb E[LB^*]$. With Theorems 3 and 4, B′ would leave only $(2,2)$, where $LB^*$ itself is not enough (§4.1). We do not rely on B′ anywhere.

*Attempts to refute B′.* For each test, the value is $\min$ over graphs of $\max$ over valid pairs of $\mathbb E[LB^*]/(D_1+D_2)$, computed exactly over all $n!$ orders.

| test | scope | lowest value, by $(D_1,D_2)$ | B′ |
|---|---|---|---|
| exhaustive | all graphs, $n\le 6$ (1,540,943 classes with an arc at $n=6$) | $(3,2)$: $0.76$; $(3,3)$: $0.7667$; $(4,2)$: $0.7778$; $(4,3)$: $0.78294$ | holds |
| exhaustive | 7 agents, no isolated agent, at most 10 arcs (212,923 classes in the open range) | $(3,2)$: $0.7663$; $(3,3)$: $0.7667$; $(4,3)$: $0.78231$; $(5,3)$: $0.78264$ | holds |
| annealing, every local configuration | $n=8$, $(3,2)$, $(3,3)$, $(4,3)$ | $(3,2)$: $0.76$; $(3,3)$: $0.76657$; $(4,3)$: $0.78253$ | holds |
| annealing from the worst known graphs | $n=8$ and $n=9$, seeded with the $B_W$ witnesses above | $(4,3)$: $0.78231$ (no improvement); $(5,3)$: $0.78224$ ($n=8$) | holds |
| annealing, worst configuration | $n=8$: $(4,4)$, $(5,4)$; $n=9$: $(3,2)$, $(3,3)$, $(4,3)$ | $n=8$: $(4,4)$: $0.7972$; $(5,4)$: $0.8017$. $n=9$: $(3,2)$: $0.7717$; $(3,3)$: $0.76667$; $(4,3)$: $0.78329$ | holds |

The lowest values found are at or just below $W$, and never close to $3/4$: the largest shortfall below $W$ is about $0.001$, at $(4,3)$, against a margin $W-\tfrac34$ of $0.033$ there and $0.01$ at $(3,2)$. Two caveats. The shortfall at $(4,3)$ grew from $0.0004$ at $n=6$ to $0.001$ at $n=7$, and nothing here bounds its growth in $n$. And the annealer is a weak search: from random starts at $n=8$ it did not reach the $n=7$ minimum at $(4,3)$, which embeds in $n=8$. The tool is `code/lbanneal.c`.

**$(2,2)$ needs tie‑breaking.** At $(2,2)$ bidir is tight, at exactly $3/4$, already at $n=4$: the arcs $2\to0,\ 3\to0,\ 2\to1,\ 3\to1,\ 2\to3,\ 3\to2$ give $\mathbb E[V]=3$. Several 5‑vertex graphs are tight too. $LB^*$ lets an outsider take a slot whenever it ties with $m_L$ (or $m_R$). Algorithm 2 resolves such ties in a specific way: a later agent replaces the current winner when it has at least as many earlier votes, not counting the winner's own. A proof for $(2,2)$ must use that rule, because on the tight graphs there is no slack to lose.

## 5. The 9/13 mechanism

> **Lemma 5.** In any graph, at most two agents have the *star‑leaf* view.
>
> The star‑leaf view of agent $i$: after deleting $i$'s out‑edges, the edge set is exactly $\lbrace a\to i,\ a\to c\rbrace$.

*Proof.*
1. **Shape of the graph.** If $i$ has this view, then $G=\lbrace a\to i,a\to c\rbrace\cup\mathrm{out}(i)$.
2. **Agent $c$.** It has the view only if $\mathrm{out}(i)=\emptyset$. Then $G$ is the 2‑star, and only $i$ and $c$ qualify.
3. **Agent $a$.** It has the view only if $\mathrm{out}(i)=\lbrace i\to a,\ i\to x\rbrace$.
4. **Nobody else in that case.** Then $c$ and $x$ see at least 4 edges after deleting their own out‑edges.
5. **Agents $j\in\mathrm{out}(i)\setminus\lbrace a,c\rbrace$.** Each sees at least 3 edges. $\square$

> **Theorem 6.** Run bidir with probability $12/13$. With probability $1/13$, select all star‑leaf agents. This mechanism is impartial and selects at most 2 agents. If Conjecture A holds, it is $9/13$‑optimal.

*Proof.*
- **Impartiality.** Both parts are impartial; the second because it depends on each agent's own view.
- **Size.** At most 2 agents are selected, by Lemma 5.
- **On the star.** bidir gives each leaf $2/3$ (BFK Thm 4.5), so the ratio is $\tfrac{12}{13}\cdot\tfrac23+\tfrac1{13}=\tfrac{9}{13}$.
- **Elsewhere.** The ratio is at least $\tfrac{12}{13}\cdot\tfrac34=\tfrac9{13}$. $\square$

For $n=5,6$ the minimum is exactly $9/13$ (`code/ver913.py`).

## 6. Barrier for in‑degree‑only mechanisms

> **Theorem 7.** Suppose $p_i(G)$ depends only on $\delta_i$ and on the multiset $\lbrace\delta_j-[i\to j]\rbrace_{j\ne i}$. Then $\alpha\le 2/3$ for every $n\ge 3$.

*Proof.*
1. **The 2‑star with $n-3$ isolated agents.** Each leaf sees $(1,\lbrace 1,0,0,\dots\rbrace)$. Writing $q$ for the probability of that feature, the ratio is $q$, so $q\ge\alpha$.
2. **The directed 3‑cycle with $n-3$ isolated agents.** Every cycle agent sees the same feature, so $3q\le 2$.
3. **Combine.** $\alpha\le q\le 2/3$. $\square$

When up to two agents may be selected, the LP optimum of this class is $2/3$ for $n=3,4,5$ (`code/feat.py`), so Theorem 7 is tight there. For *exactly* two selections it is also $2/3$ at $n=3,4$, but only $49/85\approx 0.576$ at $n=5$. `feat.py` prints $0.576471$, and an exact primal mechanism and an exact dual bound, from an external review (see [errata](errata.md)), confirm $49/85$. *Correction:* an earlier version said $2/3$ for $n=3,4,5$ without saying this holds only for up‑to‑2. Adding "which agents voted for me" raises the up‑to‑2 LP optimum to about $0.708$ ($n=4$) and $0.70$ ($n=5$) (`code/feat2.py`). At $n=4$ an explicit mechanism in that class is exactly $637/900$‑optimal (`code/degvote4.py`).

## 7. LP formulation and certificates

**Anonymity.** Any impartial mechanism can be symmetrized over relabelings without losing impartiality or its guarantee. So $p_i(G)=f(\text{view}_i(G))$, where the view is the isomorphism class of $(G-\mathrm{out}(i),\ i\text{ marked})$.

**Realizing marginals.** Given marginals with $\sum_i p_i\le 2$ and $0\le p_i\le 1$, a distribution over sets of size at most 2 exists (BFK Lemma 2.1). So the LP is

$$\max\ \alpha\quad\text{s.t.}\quad \sum_i f(\text{view}_i(G))\le 2,\qquad \sum_i\delta_i\,f(\text{view}_i(G))\ \ge\ \alpha\,(D_1+D_2)\qquad\forall\,G\ \text{(up to isomorphism)},$$

with $0\le f\le 1$. Add "$=2$" for exact mechanisms.

**Enumeration.** Views are canonicalized by brute force over the $(n-1)!$ relabelings (`viewtab.py`). All $2^{n(n-1)}$ graphs are enumerated in C (`enum.c`), and duplicate constraint rows are removed by hashing.

**The $n=6$ certificate.** `data/patched_mechanism_n6_x720.npy` stores integers $k_v$ with $p_v=k_v/720$; bidir's probabilities also have denominator 720. `verify_x720.py` checks both constraints on the stored integers, in exact integer arithmetic on all classes, with no rounding or substitution. *Correction:* an earlier version said this of the float64 file `patched_mechanism_n6.npy`. That file holds the same mechanism only up to rounding: 330 entries are not the double nearest to $k_v/720$. `verify.py` checks a transformed version of it (see [code.md](code.md)).

**The exactly‑2 certificates ($n=4,5$).** When every budget equals exactly 2, BFK Lemma 2.1 (with $m=2$) gives a distribution over sets of size exactly 2. `code/exact2cert.py` solves the exactly‑2 LP with simplex and rebuilds the final vertex exactly. Nonbasic variables are fixed at their bounds, and nonbasic rows hold with equality. The remaining square system is then solved by rational Gaussian elimination. The resulting mechanisms are stored as fractions in `data/exact2_n4.txt` and `data/exact2_n5.txt`. `exact2cert.py verify N` rechecks a stored file without any solver, over every class: $0\le p\le 1$, every budget exactly 2, and the minimum ratio, which is exactly $5/7$ at $n=4$ and exactly $3/4$ at $n=5$. BFK's Theorem 6.3 bounds every exact mechanism by $5/7$ at $n=4$ and by $3/4$ for $n\ge 5$. So both optima are proven. The $n=5$ vertex is degenerate, and its common denominator has 93 digits.
