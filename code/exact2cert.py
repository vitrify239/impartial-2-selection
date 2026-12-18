"""Exact certificates for the exactly-2 optima (README summary item 2).

Usage: python3 exact2cert.py N            (N = 4 or 5) solve the exactly-2 LP with simplex, rebuild its
                                          final vertex exactly from the basis (rational Gaussian
                                          elimination), check it, and write ../data/exact2_nN.txt
       python3 exact2cert.py verify N     check ../data/exact2_nN.txt from scratch, without any solver

The file has one line per canonical view (in lp.py's order): numerator and denominator of p_v.
The check, in exact rational arithmetic over every isomorphism class of graphs on N vertices:
  0 <= p_v <= 1;  sum_i p_{view(i)} = 2 exactly;  sum_i delta_i p_{view(i)} >= alpha (D1 + D2).
It prints the minimum ratio. With BFK Theorem 6.3 (alpha <= 5/7 at n = 4, <= 3/4 at n >= 5),
a minimum of 5/7 at n = 4 and 3/4 at n = 5 proves those optima exactly.
Takes about 1 s for N = 4 and about 1 minute for N = 5 (the class data comes from lp.get(N)).
"""
import sys, os
from fractions import Fraction as F
import numpy as np
import lp

HERE = os.path.dirname(os.path.abspath(__file__))


def path(n):
    return os.path.join(HERE, '..', 'data', f'exact2_n{n}.txt')


def check(D, p):
    n, indeg, view = D['n'], D['indeg'], D['view']
    srt = -np.sort(-indeg, axis=1); top2 = srt[:, 0] + srt[:, 1]
    assert len(p) == D['nv'] and all(0 <= q <= 1 for q in p), 'bounds'
    mn = None
    for g in range(len(D['G'])):
        assert sum(p[view[g, i]] for i in range(n)) == 2, f'budget fails on class {g}'
        if top2[g] > 0:
            r = F(sum(int(indeg[g, i]) * p[view[g, i]] for i in range(n)), int(top2[g]))
            mn = r if mn is None or r < mn else mn
    return mn


def rebuild(D):
    import highspy
    lp.OPTS = {'solver': 'simplex'}
    _, _, _, h = lp.solve(D, exact=True)
    BS = highspy.HighsBasisStatus
    B, M = h.getBasis(), h.getLp()
    cs, rs = list(B.col_status), list(B.row_status)
    A = M.a_matrix_; start, idx, val = list(A.start_), list(A.index_), list(A.value_)
    nc, nr = M.num_col_, M.num_row_
    rows = [{} for _ in range(nr)]
    for j in range(nc):
        for k in range(start[j], start[j + 1]):
            c = val[k]; assert c == round(c)
            rows[idx[k]][j] = rows[idx[k]].get(j, 0) + int(round(c))
    fixed = {}
    for j in range(nc):
        if cs[j] == BS.kLower: fixed[j] = F(int(M.col_lower_[j]))
        elif cs[j] == BS.kUpper: fixed[j] = F(int(M.col_upper_[j]))
        else: assert cs[j] == BS.kBasic, cs[j]
    eqs = []
    for r in range(nr):
        if rs[r] == BS.kBasic: continue
        assert rs[r] in (BS.kLower, BS.kUpper), rs[r]
        b = F(int(round(M.row_lower_[r] if rs[r] == BS.kLower else M.row_upper_[r])))
        row = {}
        for j, c in rows[r].items():
            if j in fixed: b -= c * fixed[j]
            else: row[j] = F(c)
        eqs.append([row, b])
    piv = []
    while eqs:                                   # sparse rational Gaussian elimination
        eqs.sort(key=lambda e: len(e[0]))
        row, b = eqs.pop(0)
        if not row:
            assert b == 0, 'inconsistent basis'; continue
        v = min(row); c = row[v]
        row = {j: a / c for j, a in row.items()}; b /= c
        piv.append((v, row, b))
        for e in eqs:
            if v in e[0]:
                f = e[0].pop(v)
                for j, a in row.items():
                    if j == v: continue
                    t = e[0].get(j, 0) - f * a
                    if t: e[0][j] = t
                    else: e[0].pop(j, None)
                e[1] -= f * b
    x = dict(fixed)
    for v, row, b in reversed(piv):
        x[v] = b - sum(a * x[j] for j, a in row.items() if j != v)
    assert len(x) == nc, 'basis does not determine every variable'
    return [x[j] for j in range(nc - 1)], x[nc - 1]


def main():
    if sys.argv[1] == 'verify':
        n = int(sys.argv[2]); D = lp.get(n)
        p = [F(int(a), int(b)) for a, b in (l.split() for l in open(path(n)))]
    else:
        n = int(sys.argv[1]); D = lp.get(n)
        p, alpha = rebuild(D)
        print(f'n={n}: simplex vertex rebuilt exactly, alpha = {alpha}')
        with open(path(n), 'w') as f:
            f.writelines(f'{q.numerator} {q.denominator}\n' for q in p)
    mn = check(D, p)
    print(f'n={n}: VERIFIED exactly-2 mechanism on all {len(D["G"])} classes: '
          f'every budget is exactly 2, min ratio = {mn}')


if __name__ == '__main__':
    main()
