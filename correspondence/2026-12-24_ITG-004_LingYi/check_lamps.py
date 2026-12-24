"""ITG-004. Python 3.10+ standard library. Check cycle types and two frame counts."""
from collections import Counter
from functools import cache
from itertools import permutations, product
from math import prod

def partitions(n, lo=2):
    if n == 0:
        yield ()
    for m in range(lo, n + 1):
        for tail in partitions(n - m, m):
            yield (m,) + tail

def walk(m, jump):
    # Follow the arrows of a single finite ring and record the output cycles.
    left = set(range(m))
    out = []
    while left:
        node = min(left)
        k = 0
        while node in left:
            left.remove(node)
            node = (node + jump) % m
            k += 1
        out.append(k)
    return tuple(sorted(out))

@cache
def jumps(m):
    return tuple(walk(m, j) for j in range(1, m))

@cache
def successors(shape):
    # Equal input lengths use the same jump. Enumerate all allowed local choices.
    multiplicities = Counter(shape)
    groups = [[pieces * freq for pieces in set(jumps(m))]
              for m, freq in multiplicities.items()]
    return {tuple(sorted(sum(choice, ()))) for choice in product(*groups)} - {shape}

@cache
def longest(shape):
    return max((1 + longest(q) for q in successors(shape)), default=0)

@cache
def height(m):
    return max((1 + height(d) for d in range(2, m) if m % d == 0), default=0)

def schedule(shape):
    while True:
        yield shape
        movable = [m for m in set(shape) if height(m)]
        if not movable:
            break
        m = min(movable)
        d = min(i for i in range(2, m) if m % i == 0 and height(i) == height(m)-1)
        split = walk(m, m // d)
        assert split == (d,) * (m // d)
        nxt = tuple(sorted(v for j in shape for v in (split if j == m else (j,))))
        assert nxt in successors(shape)
        shape = nxt

def frame_check(n):
    # Yesterday's cycle advances one label. Today opposite lamps are paired.
    half = n // 2
    roads = Counter()
    for phi in permutations(range(n)):
        if any(phi[(i+half) % n] != (phi[i]+half) % n for i in range(n)):
            continue
        prev = [None] * n
        for i in range(n):
            prev[phi[i]] = phi[(i+1) % n]
        roads[tuple(prev)] += 1
    assert set(roads.values()) == {n}
    return sum(roads.values()), len(roads), n

if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    print('n  shapes  max_changes  rules(if n<=9)  changing_rules(if n<=9)')
    total = 0
    for n in range(2, 19):
        shapes = list(partitions(n))
        total += len(shapes)
        for s in shapes:
            h = sum(map(height, set(s)))
            assert longest(s) == len(list(schedule(s))) - 1 == h
        if n <= 9:
            all_rules = prod(m-1 for s in shapes for m in set(s))
            preserve = prod(jumps(m).count((m,)) for s in shapes for m in set(s))
            counts = (all_rules, all_rules - preserve)
        else:
            counts = ()
        print(n, len(shapes), max(map(longest, shapes)), *counts)
    print('verified shapes:', total)
    for s in [(7,), (3,4), (8,), (9,), (4,4), (4,8), (4,4,4), (3,3,3,3)]:
        print(' -> '.join(map(str, schedule(s))))
    for n, expected in [(4,(8,2,4)), (8,(384,48,8))]:
        obs = frame_check(n)
        assert obs == expected
        print('n, matchings, roads, matchings per road:', n, *obs)
