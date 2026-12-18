"""Exact worst-case local bound LB (Theorem 4, docs/proofs.md section 4) for larger degrees.

advlb.py computes E[LB] by enumerating every order of x, y and their in-neighbours. That
is too slow beyond D1+D2 of about 8. This script computes the same quantity exactly from
the law of (L_x, L_y). Place x and y. The m = k + A + B other in-neighbours then fall into
the three gaps (before the first of x, y; between them; after the second), and the type
counts per gap follow a multivariate hypergeometric law.

  k = shared in-neighbours of x and y, A = x-only, B = y-only (x and y themselves excluded)
  [y->x], [x->y] = whether y votes for x and whether x votes for y

Usage:
  python3 advlb4.py check        cross-check against advlb.lb (brute force) for D1+D2 <= 6
  python3 advlb4.py [DMAX]       worst E[LB]/(D1+D2) for every D2 <= D1 < 3 D2 with D2 <= DMAX
  python3 advlb4.py W DMAX       W(D1,D2) = worst case over configurations and fixed outsider values z
                                 of E[LB*]/(D1+D2), for every open pair D2 <= D1 < t(D2), D2 <= DMAX
"""
import sys
from fractions import Fraction
from math import comb, factorial


def configs(D1, D2):
    for yx in (0, 1):
        for xy in (0, 1):
            for k in range(0, min(D1 - yx, D2 - xy) + 1):
                yield yx, xy, k


def law(D1, D2, yx, xy, k):
    """Exact law of (L_x, L_y) under a uniform order of x, y and their in-neighbours."""
    A, B = D1 - yx - k, D2 - xy - k
    m = k + A + B
    cnt = {}
    for g0 in range(m + 1):
        for g1 in range(m - g0 + 1):
            g2 = m - g0 - g1
            inner = factorial(g0) * factorial(g1) * factorial(g2)   # orders inside the gaps
            # choose how many of each type land in gap 0 and gap 1
            for s0 in range(min(k, g0) + 1):
                for a0 in range(min(A, g0 - s0) + 1):
                    b0 = g0 - s0 - a0
                    if b0 > B:
                        continue
                    for s1 in range(min(k - s0, g1) + 1):
                        for a1 in range(min(A - a0, g1 - s1) + 1):
                            b1 = g1 - s1 - a1
                            if b1 > B - b0:
                                continue
                            w = (comb(k, s0) * comb(k - s0, s1) * comb(A, a0) * comb(A - a0, a1)
                                 * comb(B, b0) * comb(B - b0, b1) * inner)
                            # x first (x at gap boundary 0|1, y at 1|2)
                            key = (s0 + a0, s0 + s1 + b0 + b1 + xy)
                            cnt[key] = cnt.get(key, 0) + w
                            # y first
                            key = (s0 + s1 + a0 + a1 + yx, s0 + b0)
                            cnt[key] = cnt.get(key, 0) + w
    tot = sum(cnt.values())
    return {key: Fraction(c, tot) for key, c in cnt.items()}


def LB(D1, D2, Lx, Ly):
    """docs/proofs.md section 4: admissible winners and their values."""
    def admissible(lx, ly):
        mm = max(lx, ly)
        out = []
        if lx == mm: out.append(('x', D1))
        if ly == mm: out.append(('y', D2))
        if mm <= D2: out.append(('o', mm))
        return out
    return min(a[1] + (0 if a[0] == b[0] != 'o' else b[1])
               for a in admissible(Lx, Ly) for b in admissible(D1 - Lx, D2 - Ly))


def ELB(D1, D2, c):
    return sum(p * LB(D1, D2, lx, ly) for (lx, ly), p in law(D1, D2, *c).items())


def worst(D1, D2):
    return min((ELB(D1, D2, c) / (D1 + D2), c) for c in configs(D1, D2))


def LBstar(D1, D2, Lx, Ly, zL, zR):
    """LB* of docs/proofs.md 4.1 with outsider statistics fixed to (zL, zR)."""
    def admissible(lx, ly, z):
        top = max(lx, ly, z)
        out = []
        if lx == top: out.append(('x', D1))
        if ly == top: out.append(('y', D2))
        if z == top: out.append(('o', z))
        return out
    return min(a[1] + (0 if a[0] == b[0] != 'o' else b[1])
               for a in admissible(Lx, Ly, zL) for b in admissible(D1 - Lx, D2 - Ly, zR))


def worst_lbstar(D1, D2):
    """W(D1,D2) = min over configurations and fixed z of E[LB*]/(D1+D2) (right side of Conjecture B)."""
    best = None
    for c in configs(D1, D2):
        P = law(D1, D2, *c)
        for zL in range(D2 + 1):
            for zR in range(D2 + 1):
                v = sum(p * LBstar(D1, D2, lx, ly, zL, zR) for (lx, ly), p in P.items()) / (D1 + D2)
                if best is None or v < best[0]:
                    best = (v, c, zL, zR)
    return best


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'check':
        import advlb
        n = 0
        for D1 in range(1, 6):
            for D2 in range(1, D1 + 1):
                if D1 + D2 > 6:
                    continue
                for c in configs(D1, D2):
                    assert sorted(advlb.configs(D1, D2)) == sorted(configs(D1, D2))
                    assert ELB(D1, D2, c) == advlb.lb(D1, D2, *c), (D1, D2, c)
                    n += 1
        print(f'advlb4 agrees exactly with the brute force of advlb.py on {n} configurations')
        sys.exit()
    if len(sys.argv) > 1 and sys.argv[1] == 'W':
        DMAX = int(sys.argv[2])
        lo = None
        for D2 in range(1, DMAX + 1):
            D1 = D2
            while worst(D1, D2)[0] < Fraction(3, 4):          # D1 < t(D2)
                v, c, zl, zr = worst_lbstar(D1, D2)
                print(f'W({D1},{D2}) = {v} = {float(v):.5f}   worst configuration {c}, z = {(zl, zr)}', flush=True)
                if (D1, D2) != (1, 1) and (lo is None or v < lo[0]):
                    lo = (v, (D1, D2))
                D1 += 1
        print(f'minimum of W over open pairs other than (1,1), D2 <= {DMAX}: {lo[0]} at {lo[1]}')
        sys.exit()
    DMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    for D2 in range(1, DMAX + 1):
        proven, below = [], []
        for D1 in range(D2, 3 * D2):
            v, c = worst(D1, D2)
            (proven if v >= Fraction(3, 4) else below).append((D1, v))
        fmt = lambda L: ', '.join(f'{d}:{v}' for d, v in L) or '-'
        print(f'D2={D2}: LB proves 3/4 for D1 in {[d for d, _ in proven]}   (D1 >= {3 * D2} is trivial)')
        print(f'      below 3/4: {fmt(below)}')
        print(f'      proven   : {fmt(proven)}', flush=True)

