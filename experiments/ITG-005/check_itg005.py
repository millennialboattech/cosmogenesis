"""ITG-005. Exhaustive finite checks, Python 3.9+, standard library.
Run with assertions enabled: python check_itg005.py
There is no sampling. Playback and observation are separate operations.
"""
from collections import Counter
from fractions import Fraction as Q
from itertools import permutations, product

I = tuple(range(8))
HALF = Q(1, 2)


def cycle(order):
    out = [None] * len(order)
    for i, j in zip(order, order[1:] + order[:1]):
        out[i] = j
    return tuple(out)


def square(p):
    return tuple(p[i] for i in p)


def phase(p):
    # Only called on one 8-cycle, two 4-cycles or four 2-cycles.
    q = square(p)
    if q == I:
        return 'C'
    return 'B' if square(q) == I else 'A'


def forward(s):
    visible, saved, bit = s
    if saved is None:
        return square(visible), visible, bit
    if square(visible) == I:
        return saved, None, bit ^ 1
    return square(visible), saved, bit


def backward(s):
    visible, saved, bit = s
    if saved is None:
        return square(square(visible)), visible, bit ^ 1
    if visible == square(saved):
        return saved, None, bit
    return square(saved), saved, bit


def observe(s, use_bit):
    j = phase(s[0])
    return int(j == 'C' or (use_bit and j == 'B' and s[2] == 1))


def check_states():
    states, words = set(), Counter()
    endpoints = Counter()
    for tail in permutations(range(1, 8)):
        r = cycle((0,) + tail)
        route = []
        s = (r, None, 0)
        for _ in range(6):
            route.append(s)
            s = forward(s)
        assert s == route[0] and len(set(route)) == 6
        assert [(phase(v), b) for v, _, b in route] == [
            (j, b) for b in (0, 1) for j in "ABC"]
        assert all((saved if saved is not None else v) == r
                   for v, saved, b in route)
        for v, saved, b in route:
            if phase(v) == 'C':
                endpoints[v, b] += 1
        states.update(route)
        words[tuple(''.join(str(observe(x, flag)) for x in route)
                    for flag in (False, True))] += 1
    assert len(states) == 30240 and words == {('001001', '001011'): 5040}
    assert len(endpoints) == 210 and set(endpoints.values()) == {48}
    indegree = Counter(map(forward, states))
    assert set(indegree) == states and set(indegree.values()) == {1}
    for s in states:
        assert forward(backward(s)) == s == backward(forward(s))
        assert forward(s) != backward(s)
    print("8-cycles = 5040, full states = 30240, all least periods = 6")
    print("All have one predecessor, different from their successor.")
    print("Visible C with bit: 210 cases, 48 origins each without saved ring.")
    print("Two readouts for every orbit: 001001 / 001011")
    # Fix one r. Age is drawn uniformly among all observations t=0,...,T-1.
    for T in (6, 7, 12, 60, 600):
        counts = Counter(route[t % 6] for t in range(T))
        best = Q(len(counts), T)
        assert best == min(Q(1), Q(6, T))
        print(f"Age among {T} times: best = {best}")


def windows(w, length, direction=1):
    return Counter(''.join(w[(j + direction*k) % len(w)] for k in range(length))
                   for j in range(len(w)))


def score(w, length):
    f, b = windows(w, length), windows(w, length, -1)
    assert b == Counter({x[::-1]: v for x, v in f.items()})
    return Q(sum((f | b).values()), 2*len(w))


def check_playback():
    w = '001011'
    for n, expected in enumerate([HALF, HALF, HALF, Q(5, 6), 1, 1], 1):
        f, b = windows(w, n), windows(w, n, -1)
        assert score(w, n) == expected and score('001001', n) == HALF
        print(f"L={n}   bit hidden: 1/2   bit used: {score(w, n)}")
        if n == 4:
            print("  Forward only:", *sorted(f.keys() - b.keys()))
            print("  Both:", *sorted(f.keys() & b.keys()))
            print("  Backward only:", *sorted(b.keys() - f.keys()))
    assert (windows(w, 3) == windows(w, 3, -1)
            and len(windows(w, 3)) == 6)
    assert len(windows(w, 5) | windows(w, 5, -1)) == 12
    for p in range(1, 7):
        # All binary sensors on a p-cycle, including sensors of smaller period.
        sensors = [''.join(x) for x in product('01', repeat=p)]
        directed = [x for x in sensors if score(x, p) > HALF]
        assert len(directed) == (0 if p < 6 else 12)
        assert all(score(x, 4) == Q(5, 6) and score(x, 5) == 1
                   for x in directed)
        print(f"p={p}   distinguishable sensors at L=p: {len(directed)}/{2**p}")


def simple_cycles():
    # Vertices are triples. Each edge appends a bit and drops the first.
    # Starting at the least vertex avoids counting cyclic shifts twice.
    def visit(path):
        for bit in '01':
            nxt = path[-1][1:] + bit
            if nxt == path[0]:
                yield ''.join(x[0] for x in path)
            elif nxt > path[0] and nxt not in path:
                yield from visit(path + [nxt])
    for v in product('01', repeat=3):
        yield from visit([''.join(v)])


def check_bound():
    cycles = list(simple_cycles())
    assert len(cycles) == len(set(cycles)) == 19
    maximizers = []
    for w in cycles:
        assert len(windows(w, 3)) == len(w)
        c = windows(w, 4)
        assert all(score(w, n) == HALF for n in (1, 2, 3))
        d = c['0010'] - c['0100']
        assert c['0101']-c['1010'] == c['1011']-c['1101'] == d
        assert c['1100']-c['0011'] == d
        assert 6*abs(d) <= len(w)
        assert score(w, 4) == HALF + 2*Q(abs(d), len(w))
        if score(w, 4) == Q(5, 6):
            maximizers.append(w)
    assert sorted(maximizers) == ['001011', '001101']
    print("Simple cycles on the binary triple graph:", len(cycles))
    print("Best four-frame accuracy:", max(score(w, 4) for w in cycles))
    print("Extremal cycles up to cyclic shift:", *sorted(maximizers))


def check_new_bits():
    # A separate input-driven example. Retain the last b bits of a t-bit string.
    tests = 0
    for b in range(6):
        for t in range(11):
            counts = Counter(x % (2**b) for x in range(2**t))
            assert Q(len(counts), 2**t) == min(Q(1), Q(2**b, 2**t))
            tests += 1
    print("Suffix memory attaining the uniform-history bound:", tests, "cases")


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O so assertions are enabled.')
    check_states()
    check_playback()
    check_bound()
    check_new_bits()
    print('All finite checks passed.')
