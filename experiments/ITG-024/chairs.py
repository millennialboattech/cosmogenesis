"""ITG-024. Python 3.10+, standard library only. A label i means edge i -> i+1, zero-based."""
from collections import Counter, deque
from functools import lru_cache
from itertools import product
import json


def words(n):
    return (''.join(p) for p in product('01', repeat=n))


def advance(s):
    a = list(s)
    for j in range(len(s)):
        if s[j-1] == '1' and s[j] == '0':
            a[j-1], a[j] = '0', '1'
    return ''.join(a)


def bonds(s):
    n = len(s)
    return {i: int(c) for i, c in enumerate(s) if s[(i+1) % n] == c}


def move_edges(b, n):
    # Throw away a 00 facing a 11 across a single 01, and vice versa.
    return {(i + 1 - 2*c) % n: c for i, c in b.items()
            if b.get((i + 2 - 4*c) % n) != 1-c}


def positive(s, i, c):
    # Walk clockwise from left end of 00, counterclockwise from right end of 11.
    d = 1 - 2*c
    acc = 0
    for j in range(len(s)):
        acc += 1 if int(s[(i+c+d*j) % len(s)]) == c else -1
        if acc <= 0:
            return False
    return True


def origins(s):
    c = int(2*s.count('1') > len(s))
    return {i: c for i in range(len(s)) if positive(s, i, c)}


def inspect(s, ticks):
    n = len(s)
    margin = n-2*s.count('1')
    b = bonds(s)
    start = origins(s)
    assert len(start) == abs(margin) and start.items() <= b.items()
    frames, tags = [], []
    for t in range(ticks + 1):
        assert b == bonds(s)
        assert sum(1-2*c for c in b.values()) == n-2*s.count('1') == margin
        live = {(i + (1-2*c)*t) % n: c for i,c in start.items()}
        assert live.items() <= b.items()
        if t >= n//2-1:
            assert b == live
        if n == 9:
            frames.append(s)
            tags.append(sorted(b))
        s = advance(s)
        b = move_edges(b, n)
    return dict(frames=frames, tags=tags, survivors=sorted(start))


@lru_cache(None)
def views(s):
    return tuple(int(s[i-1]+s[i]+s[(i+1) % len(s)], 2) for i in range(len(s)))


def apply(s, r):
    return ''.join(str((r >> v) & 1) for v in views(s))


def least(s):
    return min(s[i:]+s[:i] for i in range(len(s)))


def rotate_aggregate(dist, r):
    a = Counter()
    for s, multiplicity in dist:
        a[least(apply(s,r))] += multiplicity
    return tuple(sorted(a.items()))


def classify(dist):
    # Each triple at the clockwise end is a right shift of
    # the first triple by one site. Test agreement of the two endpoints.
    pairs = set()
    successes = [0]*256
    for s, weight in dist:
        v = views(s)
        pairs.update(zip(v, v[1:]+v[:1]))
        for f in range(256):
            if sum((f>>j)&1 for j in v) == 1:
                successes[f] += weight
    legal = []
    for f in range(256):
        # Is there some g such that f(v_i) == g(v_{i+1}) on every reachable edge?
        answers = {k: set() for k in range(8)}
        for a,b in pairs:
            answers[b].add((f>>a)&1)
        if all(len(v)<=1 for v in answers.values()):
            legal.append(f)
    assert legal == [17*i for i in range(16)]
    best_one = max(successes)
    best_both = max(successes[f] for f in legal)
    return dict(joint_rules=legal, joint=best_both,
                joint_winners=[f for f in legal if successes[f]==best_both],
                one=best_one, one_winners=[f for f in range(256) if successes[f]==best_one],
                equal=successes[153], rising=successes[10], all_scores=successes)


def exact(initial):
    keep = [r for r in range(256) if all(
        apply(s,r).count('1')==s.count('1') for s in initial)]
    assert keep == [170,184,204,226,240]
    assert all(apply(s,184)==advance(s) for s in initial)
    witnesses = ['000100010','111011101']
    repeated = set()
    for s in witnesses:
        assert len({s[i:]+s[:i] for i in range(9)})==9
        assert all(least(apply(s,r))==least(s) for r in keep)
        repeated.update(v for v,n in Counter(views(s)).items() if n>=2)
    assert repeated == set(range(8))
    root = tuple(sorted(Counter(map(least,initial)).items()))
    todo = deque([root])
    names = {root: 's0'}
    route = {root: []}
    rows = {}
    while todo:
        dist = todo.popleft()
        assert sum(n for _,n in dist)==512
        exits = {}
        for r in keep:
            nxt = rotate_aggregate(dist,r)
            if nxt not in names:
                names[nxt] = 's'+str(len(names))
                route[nxt] = route[dist]+[r]
                todo.append(nxt)
            exits[r] = names[nxt]
        rows[names[dist]] = dict(path=route[dist], exits=exits, orbits=dict(dist), **classify(dist))
    assert len(rows)==12
    assert max(row['one'] for row in rows.values())==396
    assert max(row['joint'] for row in rows.values())==252
    return dict(conservative=keep, states=rows)


def main():
    initial = list(words(9))
    cases = {s: inspect(s,12) for s in initial}
    hist = [dict(Counter(len(v['tags'][t]) for v in cases.values())) for t in range(4)]
    assert [row[1] for row in hist]==[18,90,162,252]
    assert all((len(v['tags'][3])==1)==(s.count('1') in (4,5)) for s,v in cases.items())
    assert sum(len(v['tags'][3])==1 and len(v['tags'][0])!=1 for v in cases.values())==234
    checked = {9:512}
    for n in (5,7,11,13):
        for s in words(n):
            inspect(s,n//2-1)
        checked[n]=2**n
    return dict(sizes=checked, histogram=hist, cases=cases, **exact(initial))


if __name__ == '__main__':
    print(json.dumps(main(),ensure_ascii=False,sort_keys=True,separators=(',',':')))
