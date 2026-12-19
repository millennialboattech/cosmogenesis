"""ITG-006. Pure Python 3.9+, no network, no sampling.
Run with assertions enabled. Vertex numbers are local implementation details.
"""
from collections import deque
from itertools import permutations, product
from math import factorial

MODES = ('chain', 'half', 'hub')


def grow(word):
    """Advance one whole six-phase cycle. The first digit is most significant."""
    bits = list(word)
    for j in range(len(bits) - 1, -1, -1):
        if bits[j] == 0:
            bits[j] = 1
            return tuple(bits)
        bits[j] = 0
    return tuple(bits + [0])


def age(word):
    k = 1
    for bit in word:
        k = 2*k + bit
    return k - 2


def graph(n, mode):
    """All arrows go back. Orthogonal to this graph, each non-sink has a bit."""
    out = [set() for _ in range(n+1)]
    for i in range(1, n+1):
        out[i].add(i-1)
        if mode == 'half':
            out[i].add(i//2)
        if mode == 'hub':
            out[i].add(0)
    return out


def order(out):
    """Reconstruct by topological peeling; no input vertex order is assumed."""
    left = [len(s) for s in out]
    up = [set() for _ in out]
    for v, targets in enumerate(out):
        for u in targets:
            up[u].add(v)
    sinks = [x for x, d in enumerate(left) if d == 0]
    ans = []
    while sinks:
        assert len(sinks) == 1
        x = sinks.pop()
        ans.append(x)
        for y in up[x]:
            left[y] -= 1
            if left[y] == 0:
                sinks.append(y)
    assert len(ans) == len(out)
    return ans


def rename(out, perm):
    new = [set() for _ in out]
    for i, targets in enumerate(out):
        new[perm[i]] = {perm[j] for j in targets}
    return new


def metrics(out):
    """Degree, diameter and sink eccentricity in the undirected support."""
    support = [set(row) for row in out]
    for i, targets in enumerate(out):
        for j in targets:
            support[j].add(i)
    def eccentricity(v):
        d = [-1] * len(out)
        d[v] = 0
        q = deque([v])
        while q:
            x = q.popleft()
            for y in support[x]:
                if d[y] < 0:
                    d[y] = d[x] + 1
                    q.append(y)
        assert min(d) == 0
        return max(d)
    ecc = [eccentricity(i) for i in range(len(out))]
    return max(map(len, support)), max(ecc), ecc[order(out)[0]]


def check_clock():
    word = (0,)
    seen = set()
    examples = []
    for q in range(65535):
        assert age(word) == q and len(word) == (q+2).bit_length()-1
        assert word not in seen
        seen.add(word)
        if q < 8:
            examples.append(''.join(map(str, word)))
        new = grow(word)
        assert len(new) - len(word) == int(all(word))
        word = new
    print('First eight return records:', *examples)
    print('Distinct cycle ages verified:', len(seen))
    for n in range(1, 16):
        words = set(product((0, 1), repeat=n))
        assert words <= seen
        assert len(words) == 2**n
        assert (min(map(age,words)),max(map(age,words))) == (2**n-2,2**(n+1)-3)
    print('All fixed-width binary records verified for n=1..15.')


def check_spaces():
    # A single strict order for all three models. Check every renaming on <=7 sites.
    checked = 0
    for n in range(1,7):
        for mode in MODES:
            out = graph(n,mode)
            for p in permutations(range(n+1)):
                assert tuple(order(rename(out,p))) == p
                checked += 1
    print('Relabelings with intrinsic order recovered:', checked)
    print('n | chain (degree,D) | half (degree,D) | hub (degree,D)')
    actual = {}
    for n in list(range(1,33))+[64,128,256,512,1024]:
        row = []
        for mode in MODES:
            out = graph(n,mode)
            assert order(out) == list(range(n+1))
            degree, d, e = metrics(out)
            if mode == 'chain':
                assert d == e == n and degree <= 2
            elif mode == 'half':
                assert degree <= 5 and e == n.bit_length() and e <= d <= 2*e
                assert n+1 <= 1 + 5*(4**d-1)//3
            else:
                assert e == 1 and d == (1 if n<=2 else 2)
                assert degree == n
            row.append((degree,d))
        actual[n] = row
        if n in (1,2,3,8,16,64,256,1024):
            print(n,*row,sep=' | ')
    assert tuple(d for _,d in actual[64]) == (64,8,2)
    assert tuple(d for _,d in actual[1024]) == (1024,16,2)


def check_mion():
    """For a fixed matching on 2m lamps, normalize a directed cycle at 0.
    Enumerate only the admissible orders. A cycle is determined by its first
    half since the second half must contain the partners in the same order.
    """
    for m in (2,4,8):
        partner = tuple((i+m)%(2*m) for i in range(2*m))
        count = 0
        for perm in permutations(range(1,m)):
            for sides in product((0,m),repeat=m-1):
                h = (0,) + tuple(a+s for a,s in zip(perm,sides))
                ring = h + tuple(partner[x] for x in h)
                assert len(set(ring)) == 2*m
                assert all(ring[(i+m)%(2*m)] == partner[x]
                           for i,x in enumerate(ring))
                count += 1
        assert count == factorial(m-1)*2**(m-1)
        assert count * 2*m == factorial(m)*2**m
        print(f'Lamps={2*m}, rings={count}, maps={count*2*m}, maps with first anchor={count}')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError("Enable assertions. Do not use -O.")
    check_clock()
    check_spaces()
    check_mion()
    print('All checks passed.')
