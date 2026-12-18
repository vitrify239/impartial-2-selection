"""Exhaustive check of Conjecture B (docs/proofs.md, section 4.1) for small n.

Conjecture B is FALSE. This script finds every counterexample with n <= N (default 5).

For every digraph class (from nauty) and every valid top pair (x, y), meaning
delta_x = D1, delta_y = D2 and every other agent has delta <= D2, it computes exactly:
  LHS = E[ LB*(L_x, L_y, Z_L, Z_R) ]          (Z_L, Z_R from the actual graph)
  RHS = min_{z_L, z_R in 0..D2} E[ LB*(L_x, L_y, z_L, z_R) ]
Conjecture B claims LHS >= RHS for some valid pair. The script also reports graphs
other than the 2-leaf star where max over pairs of LHS < 3/4 (D1+D2). On those graphs
no argument of the form E[V] >= E[LB*] >= 3/4 (D1+D2) can work.
As a sanity check it asserts V >= LB* on every order, where V is bidir's selected in-degree.

Usage: python3 conjB_check.py [N]       (needs nauty-geng and nauty-directg; N=5 takes ~30 s)
       python3 conjB_check.py indep [N] Proposition 8: Conjecture B holds for every valid pair (x, y) such that
                                        (a) every in-neighbour of x or y has in-degree 0 and (b) no agent of
                                        A = {x, y} + N(x) + N(y) votes for an agent outside A. Checked for n <= N.
       python3 conjB_check.py edges     no counterexample has <= 4 arcs, on any number of vertices.
                                        Both sides are unchanged by isolated agents, and <= 4 arcs
                                        touch <= 8 agents, so graphs on 6..8 vertices with no
                                        isolated agent and <= 4 arcs are checked (n <= 5 by default mode).
"""
import itertools, subprocess, sys
from fractions import Fraction


def classes(n, sparse=None):
    cmd = (f"nauty-geng -q {n} | nauty-directg -q -T" if sparse is None else
           f"nauty-geng -q -d1 {n} 0:{sparse} | nauty-directg -q -e0:{sparse} -T")
    out = subprocess.run(cmd, shell=True,
                         capture_output=True, text=True, check=True).stdout
    for line in out.splitlines():
        a = list(map(int, line.split()))
        yield [(a[2 + 2 * t], a[3 + 2 * t]) for t in range(a[1])]


def extraction(order, inn):
    """BFK Algorithm 2 (docs/proofs.md, section 0)."""
    w, d, seen = order[0], 0, {order[0]}
    for i in order[1:]:
        if len(inn[i] & (seen - {w})) >= d:
            w, d = i, len(inn[i] & seen)
        seen.add(i)
    return w


def lbstar(D1, D2, Lx, Ly, ZL, ZR):
    """LB* of docs/proofs.md 4.1: an outsider is forced if Z > m, excluded if Z < m and
    optional if Z = m, with value Z. A pair (f, r) is worth val(f) + val(r), except that
    f = r = x or f = r = y counts once."""
    def admissible(lx, ly, z):
        top = max(lx, ly, z)
        out = []
        if lx == top: out.append(('x', D1))
        if ly == top: out.append(('y', D2))
        if z == top: out.append(('o', z))
        return out
    return min(a[1] + (0 if a[0] == b[0] != 'o' else b[1])
               for a in admissible(Lx, Ly, ZL) for b in admissible(D1 - Lx, D2 - Ly, ZR))


def analyse(n, E, perms):
    inn = {v: frozenset(u for u, w in E if w == v) for v in range(n)}
    deg = [len(inn[v]) for v in range(n)]
    D1, D2 = sorted(deg)[-1], sorted(deg)[-2]
    if D1 + D2 == 0:
        return None
    pairs = [(x, y) for x in range(n) for y in range(n)
             if x != y and deg[x] == D1 and deg[y] == D2
             and all(deg[z] <= D2 for z in range(n) if z not in (x, y))]
    orders = []
    for o in perms:
        pos = {v: t for t, v in enumerate(o)}
        L = [sum(pos[u] < pos[v] for u in inn[v]) for v in range(n)]
        f, r = extraction(o, inn), extraction(o[::-1], inn)
        orders.append((L, deg[f] + (deg[r] if r != f else 0)))
    N = len(perms)
    res = []
    for x, y in pairs:
        outs = [z for z in range(n) if z not in (x, y)]
        lhs, law = 0, {}
        for L, V in orders:
            b = lbstar(D1, D2, L[x], L[y], max(L[z] for z in outs), max(deg[z] - L[z] for z in outs))
            assert V >= b, ("V < LB*", E, x, y)
            lhs += b
            law[(L[x], L[y])] = law.get((L[x], L[y]), 0) + 1
        rhs = min(sum(c * lbstar(D1, D2, lx, ly, zl, zr) for (lx, ly), c in law.items())
                  for zl in range(D2 + 1) for zr in range(D2 + 1))
        res.append((x, y, Fraction(lhs, N), Fraction(rhs, N)))
    return D1, D2, res, Fraction(sum(V for _, V in orders), N)


def edges():
    for h in (6, 7, 8):
        perms = list(itertools.permutations(range(h)))
        cnt = bad = 0
        for E in classes(h, sparse=4):
            if len({v for e in E for v in e}) != h:
                continue
            a = analyse(h, E, perms)
            if a is None:
                continue
            cnt += 1
            bad += all(l < r for _, _, l, r in a[2])
        print(f"{h} agents, no isolated agent, <= 4 arcs: {cnt} classes, Conjecture B fails on {bad}")


def indep(N):
    for n in range(3, N + 1):
        perms = list(itertools.permutations(range(n)))
        tested = bad = 0
        for E in classes(n):
            a = analyse(n, E, perms)
            if a is None:
                continue
            inn = {v: {u for u, w in E if w == v} for v in range(n)}
            for x, y, l, r in a[2]:
                A = {x, y} | inn[x] | inn[y]
                if all(not inn[v] for v in A - {x, y}) and all(not (u in A and w not in A) for u, w in E):
                    tested += 1
                    bad += l < r
        print(f"n={n}: valid pairs meeting (a) and (b): {tested}; Conjecture B fails on {bad}")


def main():
    if len(sys.argv) > 1 and sys.argv[1] == 'indep':
        return indep(int(sys.argv[2]) if len(sys.argv) > 2 else 5)
    if len(sys.argv) > 1 and sys.argv[1] == 'edges':
        return edges()
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    found = []
    for n in range(3, N + 1):
        perms = list(itertools.permutations(range(n)))
        tot = fails = low = 0
        for E in classes(n):
            a = analyse(n, E, perms)
            if a is None:
                continue
            tot += 1
            D1, D2, res, EV = a
            star = len(E) == 2 and E[0][0] == E[1][0]
            if all(l < r for _, _, l, r in res):
                fails += 1
                found.append((n, len(E), E, D1, D2, res, EV, 'B fails'))
            if not star and max(l for _, _, l, _ in res) < Fraction(3, 4) * (D1 + D2):
                low += 1
                found.append((n, len(E), E, D1, D2, res, EV, 'E[LB*] < 3/4'))
        print(f"n={n}: classes with an arc {tot}; Conjecture B fails for every valid pair: {fails}; "
              f"non-star graphs with max over pairs E[LB*] < 3/4 (D1+D2): {low}")
    found.sort(key=lambda t: (t[7], t[0], t[1]))
    for n, m, E, D1, D2, res, EV, tag in found:
        best = max(res, key=lambda t: t[2])
        print(f"  [{tag}] n={n} arcs={m} E={E} (D1,D2)=({D1},{D2}) valid pairs={len(res)} "
              f"best E[LB*]={best[2]} ({float(best[2] / (D1 + D2)):.4f})  RHS={best[3]} "
              f"({float(best[3] / (D1 + D2)):.4f})  bidir E[V]={EV} ({float(EV / (D1 + D2)):.4f})")


if __name__ == "__main__":
    main()
