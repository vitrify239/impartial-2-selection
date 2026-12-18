"""An impartial mechanism that sees only in-degrees and who voted for whom, and beats 2/3 at n = 4.

Feature of agent i:  phi_i(G) = (delta_i, multiset{ (delta_j - [i->j], [j->i]) : j != i }).
This is the "degvote" class of feat2.py. phi_i never depends on i's own out-edges, so any
mechanism with p_i = F(phi_i) is impartial; the script also checks this by flipping every
out-edge. The table F below (in units of 1/720) came from an LP and was rounded. It is
taken from an external review of this repository. Only the exact check below is evidence.

Checks, on all 4096 labelled digraphs with 4 agents, in exact arithmetic:
  sum_i p_i <= 2, and min over graphs of sum_i delta_i p_i / (D1+D2) = 637/900 > 2/3.
Then it shows that phi cannot tell whom an agent's voters also voted for:
in {1->0, 1->2} and {2->0, 1->3}, agent 0 has the same feature.

Usage: python3 degvote4.py
"""
from fractions import Fraction
n = 4
ARCS = [(u, v) for u in range(n) for v in range(n) if u != v]
CERT = {
    (0, ((0, 0), (0, 0), (0, 0))): 0,
    (0, ((1, 0), (0, 0), (0, 0))): 0,
    (0, ((1, 0), (1, 0), (0, 0))): 0,
    (0, ((1, 0), (1, 0), (1, 0))): 0,
    (0, ((2, 0), (0, 0), (0, 0))): 0,
    (0, ((2, 0), (1, 0), (0, 0))): 0,
    (0, ((2, 0), (1, 0), (1, 0))): 0,
    (0, ((2, 0), (2, 0), (0, 0))): 0,
    (0, ((2, 0), (2, 0), (1, 0))): 0,
    (0, ((2, 0), (2, 0), (2, 0))): 0,
    (1, ((0, 1), (0, 0), (0, 0))): 540,
    (1, ((1, 0), (0, 1), (0, 0))): 510,
    (1, ((1, 0), (1, 0), (0, 1))): 360,
    (1, ((1, 1), (0, 0), (0, 0))): 480,
    (1, ((1, 1), (1, 0), (0, 0))): 255,
    (1, ((1, 1), (1, 0), (1, 0))): 159,
    (1, ((2, 0), (0, 1), (0, 0))): 241,
    (1, ((2, 0), (1, 0), (0, 1))): 138,
    (1, ((2, 0), (1, 1), (0, 0))): 70,
    (1, ((2, 0), (1, 1), (1, 0))): 24,
    (1, ((2, 0), (2, 0), (0, 1))): 130,
    (1, ((2, 0), (2, 0), (1, 1))): 0,
    (1, ((2, 1), (0, 0), (0, 0))): 510,
    (1, ((2, 1), (1, 0), (0, 0))): 276,
    (1, ((2, 1), (1, 0), (1, 0))): 180,
    (1, ((2, 1), (2, 0), (0, 0))): 91,
    (1, ((2, 1), (2, 0), (1, 0))): 0,
    (1, ((2, 1), (2, 0), (2, 0))): 70,
    (2, ((0, 1), (0, 1), (0, 0))): 525,
    (2, ((1, 0), (0, 1), (0, 1))): 644,
    (2, ((1, 1), (0, 1), (0, 0))): 510,
    (2, ((1, 1), (1, 0), (0, 1))): 546,
    (2, ((1, 1), (1, 1), (0, 0))): 420,
    (2, ((1, 1), (1, 1), (1, 0))): 475,
    (2, ((2, 0), (0, 1), (0, 1))): 510,
    (2, ((2, 0), (1, 1), (0, 1))): 453,
    (2, ((2, 0), (1, 1), (1, 1))): 360,
    (2, ((2, 1), (0, 1), (0, 0))): 376,
    (2, ((2, 1), (1, 0), (0, 1))): 406,
    (2, ((2, 1), (1, 1), (0, 0))): 400,
    (2, ((2, 1), (1, 1), (1, 0))): 360,
    (2, ((2, 1), (2, 0), (0, 1))): 197,
    (2, ((2, 1), (2, 0), (1, 1))): 151,
    (2, ((2, 1), (2, 1), (0, 0))): 0,
    (2, ((2, 1), (2, 1), (1, 0))): 120,
    (2, ((2, 1), (2, 1), (2, 0))): 0,
    (3, ((0, 1), (0, 1), (0, 1))): 510,
    (3, ((1, 1), (0, 1), (0, 1))): 600,
    (3, ((1, 1), (1, 1), (0, 1))): 588,
    (3, ((1, 1), (1, 1), (1, 1))): 610,
    (3, ((2, 1), (0, 1), (0, 1))): 510,
    (3, ((2, 1), (1, 1), (0, 1))): 510,
    (3, ((2, 1), (1, 1), (1, 1))): 531,
    (3, ((2, 1), (2, 1), (0, 1))): 388,
    (3, ((2, 1), (2, 1), (1, 1))): 409,
    (3, ((2, 1), (2, 1), (2, 1))): 287,
}


def graph(mask):
    A = [[0] * n for _ in range(n)]
    for k, (u, v) in enumerate(ARCS):
        if mask >> k & 1:
            A[u][v] = 1
    return A


def phi(A, i):
    d = [sum(A[u][v] for u in range(n)) for v in range(n)]
    return (d[i], tuple(sorted(((d[j] - A[i][j], A[j][i]) for j in range(n) if j != i), reverse=True)))


assert all(0 <= v <= 720 for v in CERT.values())
worst = None
for mask in range(1 << len(ARCS)):
    A = graph(mask)
    d = [sum(A[u][v] for u in range(n)) for v in range(n)]
    for i in range(n):
        for j in range(n):
            if j != i:
                B = [row[:] for row in A]
                B[i][j] ^= 1
                assert phi(B, i) == phi(A, i), 'not impartial'
    p = [Fraction(CERT[phi(A, i)], 720) for i in range(n)]
    assert sum(p) <= 2, 'budget'
    t = sorted(d, reverse=True)
    if t[0] + t[1]:
        r = sum(p[i] * d[i] for i in range(n)) / (t[0] + t[1])
        worst = r if worst is None or r < worst else worst
print('4096 labelled graphs: impartial, budget <= 2; exact min ratio', worst, '=', float(worst),
      '> 2/3:', worst > Fraction(2, 3))
G1 = [(1, 0), (1, 2)]
G2 = [(2, 0), (1, 3)]
f = lambda E: phi(graph(sum(1 << ARCS.index(e) for e in E)), 0)
print('agent 0 in', G1, 'and in', G2, 'has the same feature:', f(G1) == f(G2), f(G1))
