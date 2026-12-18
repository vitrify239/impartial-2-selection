"""Fewest changed views needed to patch bidir to a 3/4-optimal mechanism, for N <= 5.

Convention (the same as ipatch.py and the n = 6 certificate): views in which the agent has
in-degree 0 get probability 0 and are not counted. This loses nothing, since such a view
adds nothing to the value and lowering it only frees budget.

Step 1 (floating point): a MIP over all views. Each view with in-degree > 0 has a
probability f_v in [0, 1] and a binary z_v with |f_v - b_v| <= z_v, where b_v is bidir's
probability. Every class must satisfy budget <= 2 and ratio >= 3/4. Minimize sum z_v.
Step 2 (exact): rationalize the patched values and check every class in Fractions.
Step 2 proves that the count found is achievable. Minimality rests on the MIP in step 1,
which is floating point and not certified exactly.

Usage: python3 minpatch.py N      (N = 3, 4 or 5; N = 5 takes a few minutes)
"""
import sys, math
import numpy as np, highspy
from fractions import Fraction
from scipy.sparse import coo_matrix
import lp, mix
from canon import describe

n = int(sys.argv[1])
D = lp.get(n)
T = math.factorial(n)
b = mix.get_bidir(n)
bk = np.rint(b * T).astype(np.int64)                  # bidir = bk / n!, exactly
assert np.allclose(bk / T, b)
G, indeg, view, nv = D['G'], D['indeg'], D['view'], D['nv']
vdeg = np.zeros(nv, dtype=np.int64)
vdeg[view.ravel()] = indeg.ravel()
base = np.where(vdeg > 0, bk, 0)                      # in-degree-0 views set to 0
top = -np.sort(-indeg, axis=1)
top2 = top[:, 0] + top[:, 1]

# variables: f_v (v < nv), z_v (nv <= index < 2 nv)
inf = highspy.kHighsInf
rows, cols, vals, lo, hi = [], [], [], [], []
r = 0
for g in range(len(G)):
    for i in range(n):
        if vdeg[view[g, i]] > 0:
            rows.append(r); cols.append(view[g, i]); vals.append(1.0)
    lo.append(-inf); hi.append(2.0); r += 1
    if top2[g] > 0:
        for i in range(n):
            if indeg[g, i] > 0:
                rows.append(r); cols.append(view[g, i]); vals.append(float(indeg[g, i]))
        lo.append(0.75 * top2[g]); hi.append(inf); r += 1
for v in range(nv):
    if vdeg[v] > 0:
        bv = base[v] / T
        rows += [r, r]; cols += [v, nv + v]; vals += [1.0, -1.0]; lo.append(-inf); hi.append(bv); r += 1
        rows += [r, r]; cols += [v, nv + v]; vals += [1.0, 1.0]; lo.append(bv); hi.append(inf); r += 1
A = coo_matrix((vals, (rows, cols)), shape=(r, 2 * nv)).tocsc()
h = highspy.Highs(); h.setOptionValue('output_flag', False)
L = highspy.HighsLp(); L.num_col_ = 2 * nv; L.num_row_ = r
L.col_cost_ = np.concatenate([np.zeros(nv), np.ones(nv)])
L.col_lower_ = np.zeros(2 * nv)
L.col_upper_ = np.concatenate([np.where(vdeg > 0, 1.0, 0.0), np.where(vdeg > 0, 1.0, 0.0)])
L.row_lower_ = np.array(lo); L.row_upper_ = np.array(hi)
L.integrality_ = [highspy.HighsVarType.kContinuous] * nv + [highspy.HighsVarType.kInteger] * nv
L.a_matrix_.format_ = highspy.MatrixFormat.kColwise
L.a_matrix_.start_ = A.indptr; L.a_matrix_.index_ = A.indices; L.a_matrix_.value_ = A.data
h.passModel(L); h.run()
print('MIP status', h.getModelStatus(), ' objective (changed views)', h.getInfo().objective_function_value)
x = np.array(h.getSolution().col_value)
f, z = x[:nv], np.rint(x[nv:])
P = [v for v in range(nv) if z[v] > 0.5 and abs(f[v] - base[v] / T) > 1e-9]

# exact check of the rationalized patch
p = [Fraction(int(base[v]), T) for v in range(nv)]
for v in P:
    p[v] = Fraction(f[v]).limit_denominator(10 * T)
assert all(0 <= q <= 1 for q in p)
worst = None
for g in range(len(G)):
    ps = [p[view[g, i]] for i in range(n)]
    assert sum(ps) <= 2, ('budget', g)
    if top2[g] > 0:
        rat = sum(q * int(d) for q, d in zip(ps, indeg[g])) / int(top2[g])
        worst = rat if worst is None or rat < worst else worst
print(f'exact check: {len(G)} classes, budget <= 2 everywhere, min ratio {worst}, 3/4-optimal: {worst >= Fraction(3, 4)}')
print(f'changed views (in-degree > 0): {len(P)}')
for v in P:
    print(f'  bidir {Fraction(int(base[v]), T)} -> {p[v]}   {describe(n, D["vuniq"][v])}')
