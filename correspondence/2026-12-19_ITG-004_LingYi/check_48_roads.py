"""Exact finite checks for the reply to Zhiwei, 2026-12-19.
Python 3.9+, standard library. Run without -O.
"""
from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import permutations, product
from math import factorial


def square(p):
    return tuple(p[i] for i in p)


def ring(order):
    """Successor table for a single directed cycle."""
    p = [None] * len(order)
    for a, b in zip(order, order[1:] + order[:1]):
        p[a] = b
    return tuple(p)


def commutes(p, q):
    return all(p[q[i]] == q[p[i]] for i in range(len(p)))


def lamps():
    n = 8
    ids = tuple(range(n))
    start = ring(ids)
    middle = square(start)
    today = square(middle)
    autos = [0, 0, 0]
    histories = defaultdict(set)
    # Count every true partial matching, not just anchors with identical names.
    data = defaultdict(Counter)
    fit = 0
    for phi in permutations(ids):
        for j, state in enumerate((start, middle, today)):
            autos[j] += int(commutes(phi, state))
        r = ring(phi)
        yesterday = square(r)
        if square(yesterday) != today:
            continue
        fit += 1
        histories[yesterday].add(r)
        for mask in range(1 << n):
            anchors = tuple((i, phi[i]) for i in ids if mask & (1 << i))
            data[anchors][r] += 1

    roads = set().union(*histories.values())
    # Second enumeration: list directed cycles once each, starting with A.
    direct = {ring((0,) + tail) for tail in permutations(ids[1:])}
    assert len(direct) == factorial(7)
    assert {r for r in direct if square(square(r)) == today} == roads
    assert autos == [8, 32, 384]
    assert (fit, len(histories), len(roads)) == (384, 12, 48)
    assert all(len(v) == 4 for v in histories.values())
    print("Automorphism counts:", *autos)
    print("Compatible matchings:", fit)
    print("Yesterday: 12. Day before: 4 per yesterday, 48 total.")
    rows = {}
    for anchors, counts in data.items():
        touched = len({frozenset((v, today[v])) for _, v in anchors})
        matches = factorial(4 - touched) * 2**(4 - touched)
        expected = (matches, matches if touched else matches // 8)
        actual = (sum(counts.values()), len(counts))
        assert actual == expected
        rows[touched] = actual
    print("Consistent partial matchings checked:", len(data))
    print("Pairs touched | Matchings | Directed 8-cycles")
    for t in sorted(rows):
        print(t, *rows[t], sep=" | ")


def coins():
    """Integrate over a shared U in [0,1) by cutting at exact thresholds."""
    grid = [Q(i, 20) for i in range(21)]
    total = 0
    for r, mix in product(grid, repeat=2):
        f = Q(3, 4) - r / 2
        cuts = sorted({Q(0), r, f, 1-f, Q(1)})
        keep = flip = change = Q(0)
        for lo, hi in zip(cuts, cuts[1:]):
            u = (lo+hi) / 2
            coin = u < r
            for outcome, weight in ((u < f, 1-mix), (u >= 1-f, mix)):
                mass = (hi-lo) * weight
                keep += mass * coin
                flip += mass * outcome
                change += mass * (coin != outcome)
        assert keep == r and flip == f
        assert change == (1-mix)*abs(r-f) + mix*(1-abs(1-r-f))
        if r == Q(1, 2):
            assert change == mix
        total += 1
    print("Exact bias and mixture checks:", total)
    print("At fair bias, keep = flip = 1/2, paired change = mixture weight.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions required. Run without -O.")
    lamps()
    coins()
