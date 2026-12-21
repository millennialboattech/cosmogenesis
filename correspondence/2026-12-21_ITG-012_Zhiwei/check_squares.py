"""First colour flip, ITG-012. Python 3.10+, stdlib, assertions on.

The integer generator below never queries triangle or square counts.
The predictions use those counts separately, after computing both jets.
Run: python -I check_squares.py
"""
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations, permutations
from math import comb, factorial, lcm


def cycle_integral(r):
    # Order the r times. A min contributes the earlier endpoint.
    value = Q(0)
    for order in permutations(range(r)):
        rank = {v: i for i, v in enumerate(order)}
        powers = [0] * r
        for v in range(r):
            powers[min(rank[v], rank[(v + 1) % r])] += 1
        den, degree = 1, 0
        for k in powers:
            degree += k + 1
            den *= degree
        value += Q(1, den)
    return value


def edges(pairs):
    return {tuple(sorted(e)) for e in pairs}


def polygon(start, size):
    return edges((start + i, start + (i + 1) % size) for i in range(size))


def profile(n, g):
    adj = [set() for _ in range(n)]
    for u, v in g:
        assert 0 <= u < v < n
        adj[u].add(v)
        adj[v].add(u)
    tri = sum(len(adj[u] & adj[v]) for u, v in g)
    sq = sum(comb(len(a & b), 2) for a, b in combinations(adj, 2))
    assert tri % 3 == sq % 2 == 0
    return tuple(map(len, adj)), tri // 3, sq // 2


def rates(n, clock):
    assert clock in ('A', 'B')
    return Q(1, 4 * (n - 1)), Q(1, 3 if clock == 'A' else 3 * (n - 1))


def coefficients(n, initial, clock, order):
    """Taylor coefficients from powers of M*(L-H), restricted to needed graphs."""
    b, delta = rates(n, clock)
    M = lcm(3 ** (n - 1), b.denominator, delta.denominator)
    add, drop = int(M * b), int(M * delta)
    pairs = list(combinations(range(n), 2))
    bits = [1 << k for k in range(len(pairs))]
    star = [sum(bit for bit, pair in zip(bits, pairs) if v in pair)
            for v in range(n)]
    base = sum(bit for bit, pair in zip(bits, pairs) if pair in initial)
    assert base.bit_count() == len(initial)
    h = [M // 3**d for d in range(n)]
    # L of a sum of one-vertex functions is again such a sum.
    lh = [((n - 1 - d) * add * (h[d + 1] - h[d]) if d < n - 1 else 0)
          + (d * drop * (h[d - 1] - h[d]) if d else 0) for d in range(n)]

    @lru_cache(None)
    def power(mask, k):
        if k == 0:
            return 1
        deg = [(mask & s).bit_count() for s in star]
        H = sum(h[d] for d in deg)
        if k == 1:
            return -H
        if k == 2:
            return H * H - sum(lh[d] for d in deg)
        prev = power(mask, k - 1)
        val = -H * prev
        for bit in bits:
            rate = drop if mask & bit else add
            val += rate * (power(mask ^ bit, k - 1) - prev)
        return val

    answer = [Q(power(base, k), M**k * factorial(k)) for k in range(order + 1)]
    power.cache_clear()
    return answer


def check(label, n, g1, g2, order):
    a, u, s = profile(n, g1)
    b, v, w = profile(n, g2)
    print(label, 'degrees', *a, 'triangles', (u, v), 'squares', (s, w), flush=True)
    assert a == b
    for clock in ('A', 'B'):
        left = coefficients(n, g1, clock, order)
        right = coefficients(n, g2, clock, order)
        diff = [x - y for x, y in zip(left, right)]
        birth, death = rates(n, clock)
        c = 4 * (death - birth / 9)
        if order == 3:
            def cross(g):
                return sum(Q(1, 3**(a[i] + a[j])) for i, j in g)
            pred = 2 * c * (cross(g1) - cross(g2)) / factorial(3)
        else:
            assert len(set(a)) == 1
            r = order // 2
            assert r == 3 or (r == 4 and u == v)
            count = (u - v) if r == 3 else (s - w)
            pred = count * (-c / 3**a[0])**r * cycle_integral(r)
        print(' ', clock, 'delta coefficients [0..%d]:' % order, *diff, flush=True)
        assert pred != 0 and diff == [Q(0)] * order + [pred]


def main():
    for r in range(3, 7):
        print('I_%d =' % r, cycle_integral(r))
    assert cycle_integral(3) == Q(1, 15) and cycle_integral(4) == Q(17, 630)
    check('Two trees', 6, edges([(0, 1), (0, 2), (0, 3), (1, 4), (2, 5)]),
          edges([(0, 1), (0, 3), (0, 4), (1, 2), (2, 5)]), 3)
    check('2C3 - C6', 6, polygon(0, 3) | polygon(3, 3), polygon(0, 6), 6)
    g = polygon(0, 4) | polygon(4, 4)
    h = polygon(0, 8)
    complete = set(combinations(range(8), 2))
    check('2C4 - C8', 8, g, h, 8)
    rungs = {(i, i + 4) for i in range(4)}
    check('Cube - Mobius ladder', 8, g | rungs, h | rungs, 8)
    check('Complement(2C4) - Complement(C8)', 8, complete - g, complete - h, 8)
    print('All exact comparisons passed.')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions must be enabled.')
    main()
