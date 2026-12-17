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
> - $\mathbb E[V_{\text{bidir}}(H_k)]\ \ge\ \mathbb E[V_{\text{bidir-null}}(H)]$;
> - bidir‑null is impartial.

*Proof.*

1. **Isolated agents never change the candidate state.** An isolated agent $z$ receives no votes, so it replaces the candidate only when $d=0$. When the candidate is $z$, the next agent $i$ always replaces it, because $L_i\ge 0=d$, and then $d=L_i$. Without $z$, the old candidate $w$ (with $d=0$) would have been replaced by $i$ too, since $L_i-[w\to i]\ge 0$, with the same new state.
2. **The forward run is unchanged when $M_L\ge 1$.** By Lemma 3.3, if $M_L\ge 1$ the final candidate has $d\ge 1$, so it is the same $H$‑vertex as in the run on $H$ alone.
3. **The case $M_L=0$.** Every agent replaces the current candidate, so the winner is the last agent overall. This adds a selection rather than removing one, and in‑degrees are non‑negative, which gives the inequality. The relative order of $H$'s agents is uniform for every $k$, which gives the independence from $k$.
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

`code/advlb.py` and `code/advlb2.py` enumerate every configuration exactly.

> **Theorem 4 (computer‑assisted).** Conjecture A holds whenever $D_1\ge 3D_2$, or $(D_1,D_2)\in\lbrace(2,1),(4,1),(5,1),(7,1),(4,2),(5,2)\rbrace$.

| $(D_1,D_2)$ | $(2,1)$ | $(4,1)$ | $(5,1)$ | $(7,1)$ | $(4,2)$ | $(5,2)$ | $(2,2)$ | $(3,3)$ | $(4,4)$ |
|---|---|---|---|---|---|---|---|---|---|
| worst $\mathbb E[LB]/(D_1+D_2)$ | $0.750$ | $0.833$ | $0.857$ | $0.889$ | $0.759$ | $0.782$ | $0.667$ | $0.667$ | $0.667$ |

The last three columns are balanced cases, where this bound fails. The other pairs not listed in Theorem 4 are either covered by $D_1\ge 3D_2$ or fall below $3/4$: $(3,2)$ gives $0.707$, $(4,3)$ gives $0.690$, and $(5,3)$ gives $0.732$.

### 4.1 Balanced cases and the missing lemma

**Why the bound fails when $D_1\approx D_2$.** It lets outsiders steal *both* slots at the minimum possible value on *every* order. A real graph cannot do that: an outsider's left count $L_z$ is itself random.

**A tighter bound.** Let $Z_L=\max_{z\ne x,y}L_z$ and $Z_R=\max_{z\ne x,y}R_z$. The case analysis above gives, for every $\pi$,

$$V\ \ge\ LB^{*}(L_x,L_y,Z_L,Z_R).$$

Here an outsider is forced into $f$ when $Z_L>m_L$, is excluded when $Z_L<m_L$, and may take $f$ when $Z_L=m_L$. In every case its value is at least $Z_L$, and symmetrically for $r$.

> **Conjecture B (correlation lemma).** For every graph and a suitable choice of top pair,
> $$\mathbb E\bigl[LB^{*}(L_x,L_y,Z_L,Z_R)\bigr]\ \ge\ \min_{z_L,z_R\in\lbrace 0,\dots,D_2\rbrace}\mathbb E\bigl[LB^{*}(L_x,L_y,z_L,z_R)\bigr].$$

This holds, for example, whenever $(Z_L,Z_R)$ is independent of the local order. `code/advlb3.py` computes the right‑hand side exactly for every configuration:

| $(D_1,D_2)$ | $(2,1)$ | $(2,2)$ | $(3,2)$ | $(3,3)$ | $(4,2)$ | $(4,3)$ | $(4,4)$ | $(5,3)$ | $(5,4)$ | $(6,3)$ |
|---|---|---|---|---|---|---|---|---|---|---|
| worst | $0.750$ | $0.750$ | $0.760$ | $0.767$ | $0.778$ | $0.783$ | $0.800$ | $0.783$ | $0.802$ | $0.789$ |

The values grow with degree, and the only failure is the star at $(1,1)$. So Conjecture B, together with a proof that the bound stays above $3/4$ for all $(D_1,D_2)$ (the table shows a growing margin), would prove Conjecture A.

**Where correlation could come from.** Correlation needs shared vertices: outsiders that are in‑neighbours of $x$ or $y$, or that share in‑neighbours with them. The exhaustive checks cover all such structures with at most 7 active vertices (12 arcs at 7).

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

The LP confirms $2/3$ is the exact optimum of this class for $n=3,4,5$ (`code/feat.py`). Adding "which agents voted for me" raises the optimum only to $0.708$ ($n=4$) and $0.70$ ($n=5$) (`code/feat2.py`).

## 7. LP formulation and certificates

**Anonymity.** Any impartial mechanism can be symmetrized over relabelings without losing impartiality or its guarantee. So $p_i(G)=f(\text{view}_i(G))$, where the view is the isomorphism class of $(G-\mathrm{out}(i),\ i\text{ marked})$.

**Realizing marginals.** Given marginals with $\sum_i p_i\le 2$ and $0\le p_i\le 1$, a distribution over sets of size at most 2 exists (BFK Lemma 2.1). So the LP is

$$\max\ \alpha\quad\text{s.t.}\quad \sum_i f(\text{view}_i(G))\le 2,\qquad \sum_i\delta_i\,f(\text{view}_i(G))\ \ge\ \alpha\,(D_1+D_2)\qquad\forall\,G\ \text{(up to isomorphism)},$$

with $0\le f\le 1$. Add "$=2$" for exact mechanisms.

**Enumeration.** Views are canonicalized by brute force over the $(n-1)!$ relabelings (`viewtab.py`). All $2^{n(n-1)}$ graphs are enumerated in C (`enum.c`), and duplicate constraint rows are removed by hashing.

**The $n=6$ certificate.** Every value in `data/patched_mechanism_n6.npy` is a rational number with denominator 720, as are bidir's probabilities. `verify.py` checks both constraints in exact integer arithmetic on all classes.
