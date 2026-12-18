# Errata

Corrections to commit `b462e40`, made after an external review (December 2026). Every error below was confirmed by rerunning the review's scripts. Most were also confirmed with this repository's own code (the "Repo check" column). All verdicts use exact integer or rational arithmetic. Every statement attributed to BFK was later checked against the published paper (ACM TEAC 5(4), Article 21, 2017).

| # | What was claimed | What is true | Repo check |
|---|---|---|---|
| E1 | Conjecture B (the "correlation lemma") reduces the balanced case of Conjecture A to one lemma. | **Conjecture B is false.** The smallest counterexample is below. $LB^*$ itself is below $3/4$ on non‑star $(2,2)$ graphs, so no correlation lemma can rescue this route at $(2,2)$. | `conjB_check.py`, `lbsweep.c` |
| E2 | The minimal change of bidir that reaches $3/4$ touches 41 views at $n=6$. | 41 minimizes the $L_1$ distance, not the count. A 36‑view patch passes an exact check. The minimum count at $n=6$ is unknown (at most 36). The counts 3, 5, 7 for $n=3,4,5$ are correct. | `minpatch.py` ($n\le5$) |
| E3 | No deterministic $M$ makes $\lambda\cdot$bidir$+(1-\lambda)M$ $3/4$‑optimal for $n\le 5$. | False at $n=3$: a four‑view $M$ with $\lambda=3/4$ works, as `m2mip.py 3` itself reports. At $n=4,5$ the floating‑point MIP finds none. | `m2mip.py` |
| E4 | "To beat $2/3$, a mechanism must know whom its voters also voted for." | False at $n=4$. A mechanism that sees in‑degrees and who voted for whom is exactly $637/900$‑optimal. It cannot tell whom its voters also voted for. | `degvote4.py` |
| E5 | Theorem 4 lists $(2,1),(4,1),(5,1),(7,1),(4,2),(5,2)$, and "the other pairs … fall below $3/4$". | Under‑claim. The same bound proves many more pairs, e.g. $(6,3)$ with $55/72$. Three of the listed pairs were already covered by $D_1\ge 3D_2$. Theorem 4 now states the full range for $D_2\le 12$. | `advlb4.py` |
| E6 | The $LB^*$ table "grows with degree … growing margin". | Not monotone: $(4,3)=47/60>(5,3)=263/336$, and $(5,4)>(6,4)>(7,4)$. | `advlb3.py` |
| E7 | Padding with isolated agents "only lowers" bidir's value. | Padding never changes the value: the inequality is an equality. | `padcheck.py` |
| E8 | `data/patched_mechanism_n6.npy` is "bidir with 41 view probabilities changed", with every probability a multiple of $1/720$. `verify.py` checks it exactly. | The file is float64, and 330 entries are not the double nearest to a multiple of $1/720$. After rounding, it differs from bidir on 343 views: 302 in‑degree‑0 views are set to 0, and 41 other views change. `verify.py` checks a transformed mechanism. The certificate itself is valid: it is now also stored as integers and checked directly. | `verify_x720.py` |
| E9 | "$2/3$ is the exact optimum of this class [in‑degree only] for $n=3,4,5$." | True for up‑to‑2. For exactly two selections at $n=5$ it is $49/85$. | `feat.py` prints $0.576471$ |
| E10 | "No impartial mechanism is better than $3/4$‑optimal, for any $n$"; "$3/4$ is attained for all $n\le 6$." | At $n=2$, selecting both agents is $1$‑optimal. BFK's bound needs $n\ge 3$. | (argument) |

## What these corrections cost

- **Lost:** the claimed reduction of Conjecture A's balanced case to a single lemma. This was the only stated route to an unconditional $9/13$ result. The balanced case remains open. A weaker statement, Conjecture B′, is now proposed with its refutation attempts ([proofs.md §4.2](proofs.md#42-repairing-conjecture-b)); it is not proven, and nothing relies on it.
- **Lost:** "To beat $2/3$, a mechanism must know whom its voters also voted for" (E4), and "$3/4$ is not a local patch of bidir" and its corollary that a general construction must coordinate globally (E2). These had no support beyond E2 and E4.
- **Unaffected:** items 1, 2 and 5 of the README summary, Conjecture A itself (no counterexample is known), the conditional $9/13$ rule, Theorem 3 (unit case), Theorem 7, and the $n=6$ certificate.
- **Gained:** Theorem 4 now covers more pairs (E5). Proposition 8 and Corollary 9 (proofs.md §4.2) prove Conjecture A on separated graphs with $D_2\le 12$; this is new, not a correction.

## Support strengthened

- **Exactly‑2 optima** (README summary item 2). The values $5/7$ at $n=4$ and $3/4$ at $n=5$ were marked "Proven (LP)", but rested on floating‑point LP solves; the $n=5$ solve returns $0.7499999999999998$. They are now certified exactly: `code/exact2cert.py` stores explicit rational mechanisms ([`data/exact2_n4.txt`](../data/exact2_n4.txt), [`data/exact2_n5.txt`](../data/exact2_n5.txt)) and checks them exactly. BFK's Theorem 6.3 gives the matching upper bounds.
- **Statements about BFK.** Checked against the paper. One clarification was added: BFK's Table 1 lists $[7/12,\,2/3]$ for exact 2‑selection, but by their Theorem 6.3 the $2/3$ is the $n=3$ bound. The bound is $5/7$ at $n=4$ and $3/4$ for $n\ge 5$, and both are attained (item 2).

## The counterexample to Conjecture B

$n=5$, arcs $3\to0,\ 4\to0,\ 3\to1,\ 4\to1,\ 4\to2$; $(D_1,D_2)=(2,2)$; valid top pairs $(0,1)$ and $(1,0)$.

| quantity | value | ratio to $D_1+D_2=4$ |
|---|---|---|
| $\mathbb E[LB^*(L_x,L_y,Z_L,Z_R)]$, both pairs | $89/30$ | $0.742$ |
| right‑hand side, $\min_z \mathbb E[LB^*(L_x,L_y,z_L,z_R)]$ | $3$ | $0.750$ |
| bidir, $\mathbb E[V]$ | $97/30$ | $0.808$ |

- It is minimal in vertices (none with $n\le 4$) and in arcs (none with $\le 4$ arcs, for any $n$).
- All 9 counterexample classes at $n=5$ are listed by `python3 code/conjB_check.py 5`. They have $(D_1,D_2)\in\lbrace(2,2),(3,2),(4,2)\rbrace$.
- Details are in [proofs.md §4.1](proofs.md#41-balanced-cases-conjecture-b-is-false).

## Other counterexamples recorded

- **E3, $n=3$, $\lambda=3/4$.** $M$ selects agent $i$ exactly when $i$'s view, with $i$ as agent 0, is one of $\lbrace1\to0\rbrace$, $\lbrace1\to0,2\to0\rbrace$, $\lbrace1\to0,1\to2\rbrace$ or $\lbrace1\to0,1\to2,2\to0\rbrace$. The mixture's minimum ratio over all 64 labelled graphs is exactly $3/4$.
- **E4, $n=4$.** In $\lbrace1\to0,1\to2\rbrace$ and $\lbrace2\to0,1\to3\rbrace$, agent 0 has the same feature $(1,\lbrace(1,0),(0,1),(0,0)\rbrace)$. The first makes agent 0 a star leaf, but the mechanism must treat both the same. It is still $637/900>2/3$‑optimal.
- **E10, $n=2$.** The constant mechanism "select both" is impartial and $1$‑optimal.

## Not rechecked here

- **The 36‑view patch at $n=6$ (E2).** It comes from the review, which checks it exactly over all 1,540,944 classes; that check was rerun for this errata. It is not shipped in this repository.
- **The exact certificates for $49/85$ (E9).** They come from the review and were rerun for this errata.
- **Minimality in E2.** The claims that 3, 5, 7 are minimal rest on a floating‑point MIP. Only the patches themselves are checked exactly.
