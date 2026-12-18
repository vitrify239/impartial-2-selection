"""Exact check of the padding lemma's equality (docs/proofs.md, Lemma 1):

    E[V_bidir(H + k isolated agents)] = E[V_bidir-null(H)]   for every k >= 0.

Checks every digraph class H on h vertices (from nauty): k = 0..3 for h <= 4, and
k = 0, 1 for h = 5. Exact rational arithmetic. Takes a few minutes.

Usage: python3 padcheck.py
"""
import itertools, subprocess
from fractions import Fraction


def classes(h):
    out = subprocess.run(f"nauty-geng -q {h} | nauty-directg -q -T", shell=True,
                         capture_output=True, text=True, check=True).stdout
    for line in out.splitlines():
        a = list(map(int, line.split()))
        yield [(a[2 + 2 * t], a[3 + 2 * t]) for t in range(a[1])]


def winner(order, inn, null):
    """Extraction (BFK Alg. 2). bidir-null returns None when the final d is 0, i.e. M_L = 0."""
    w, d, seen = order[0], 0, {order[0]}
    for i in order[1:]:
        if len(inn[i] & (seen - {w})) >= d:
            w, d = i, len(inn[i] & seen)
        seen.add(i)
    return None if null and d == 0 else w


def value(n, E, null):
    inn = {v: {u for u, w in E if w == v} for v in range(n)}
    tot = cnt = 0
    for o in itertools.permutations(range(n)):
        S = {winner(o, inn, null), winner(o[::-1], inn, null)} - {None}
        tot += sum(len(inn[v]) for v in S)
        cnt += 1
    return Fraction(tot, cnt)


pairs = bad = 0
for h in range(2, 6):
    for E in classes(h):
        if not E:
            continue
        base = value(h, E, True)
        for k in range(4 if h <= 4 else 2):
            pairs += 1
            if value(h + k, E, False) != base:
                bad += 1
                print('UNEQUAL', h, k, E)
print(f'(H, k) pairs checked: {pairs}; pairs with bidir(H_k) != bidir-null(H): {bad}')
