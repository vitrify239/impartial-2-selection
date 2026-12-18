"""Exact verification of a view-based mechanism stored as integers.

The file holds one integer k_v per canonical view id, and the mechanism is p_v = k_v / N!.
The stored values are checked as they are: nothing is rounded or replaced.
In integer arithmetic, on every isomorphism class of digraphs on N vertices, it checks:
  0 <= k_v <= N!,   sum_i k_{view_i} <= 2 N!,   4 sum_i delta_i k_{view_i} >= 3 N! (D1+D2).
By BFK Lemma 2.1 the marginals then come from a distribution over sets of size <= 2.
It also counts the views where the mechanism differs from bidir.

Needs rows{N}c.bin, view{N}.bin, vrep{N}.bin and bc{N}.bin (see reproduce.sh n6).
Usage: python3 verify_x720.py N file.npy
"""
import sys, math
import numpy as np
from fractions import Fraction
import load

n, fname = int(sys.argv[1]), sys.argv[2]
T = math.factorial(n)
D = load.load(n)
k = np.load(fname)
assert np.issubdtype(k.dtype, np.integer), f'{fname} must hold integers, not {k.dtype}'
k = k.astype(np.int64)
assert len(k) == D['nv'], 'wrong number of views'
assert k.min() >= 0 and k.max() <= T, 'some probability is outside [0, 1]'

V, Dg = D['views'], D['deg']
S = k[V].sum(1)
W = (k[V] * Dg).sum(1)
top = -np.sort(-Dg, axis=1)
top2 = top[:, 0] + top[:, 1]
ok = top2 > 0
slack = 4 * W[ok] - 3 * T * top2[ok]
print(f'classes {len(V)}; views {len(k)}; denominator {T}')
print(f'budget: max sum_i p_i = {Fraction(int(S.max()), T)}; violations (> 2): {int((S > 2 * T).sum())}')
print(f'ratio: violations (< 3/4): {int((slack < 0).sum())}; tight (= 3/4): {int((slack == 0).sum())}')
cand = np.where(ok)[0]
r = W[cand] / top2[cand]
near = cand[r <= r.min() + 1e-9]
print('exact min ratio:', min(Fraction(int(W[g]), T * int(top2[g])) for g in near))
bk = np.rint(D['b'] * T).astype(np.int64)
diff = k != bk
print(f'views differing from bidir: {int(diff.sum())} = in-degree 0: {int((diff & (D["vdeg"] == 0)).sum())}'
      f' + in-degree > 0: {int((diff & (D["vdeg"] > 0)).sum())}')
print('VERIFIED' if (S <= 2 * T).all() and (slack >= 0).all() else 'FAILED')
