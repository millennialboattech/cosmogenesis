"""Rebuild both ITG kernels and enumerate short visible windows exactly.
Python 3.10+, stdlib. Run with assertions enabled.
"""
from fractions import Fraction as Q
from itertools import combinations, product
from collections import defaultdict


def kernels(r):
    mass = {x: (r if x.bit_count() % 2 == 0 else 1-r) / 4 for x in range(8)}
    mass = {x: w for x, w in mass.items() if w}
    K = {}
    for h in (0, 1):
        masks = [sum(1 << i for i in block)
                 for block in combinations(range(3), 1+h)]
        for x in mass:
            row = defaultdict(Q)
            for mask in masks:
                weights = {y: w*w for y, w in mass.items() if not ((x^y) & ~mask)}
                z = sum(weights.values())
                for y, w in weights.items():
                    row[y] += w / (z * len(masks))
            assert sum(row.values()) == 1
            K[h, x] = dict(row)
    return mass, K


def double(x, y):
    return int((x ^ y).bit_count() == 2)


def chance(K, h, x):
    return sum((w for y, w in K[h, x].items() if double(x, y)), Q(0))


def flaglaw(p, d):
    return {s: p**s.bit_count() * (1-p)**(d-s.bit_count()) for s in range(1<<d)}


def choices(mode, s, q):
    if mode == 'feedback':
        return [(1 - (s & 1), Q(1))]
    assert mode == 'iid'
    return [(0, 1-q), (1, q)]


def advance(s, e, d):
    return (s >> 1) | (e << (d-1))


def visible(mode, mass, K, d, p, q):
    initial = {(x, s): a*b for x, a in mass.items() for s, b in flaglaw(p, d).items()}
    law = {((x,), s): a for (x, s), a in initial.items()}
    for _ in range(d+1):
        nxt = defaultdict(Q)
        for (path, s), a in law.items():
            x = path[-1]
            for h, b in choices(mode, s, q):
                for y, c in K[h, x].items():
                    z = advance(s, double(x, y), d)
                    nxt[path+(y,), z] += a*b*c
        law = nxt
        marginal = defaultdict(Q)
        for (path, s), a in law.items():
            marginal[path[-1], s] += a
        assert marginal == initial
    out = defaultdict(Q)
    for (path, s), a in law.items():
        out[path] += a
    assert sum(out.values()) == 1
    return out


def prefix(law):
    out = defaultdict(Q)
    for path, a in law.items():
        out[path[:-1]] += a
    return out


def both(law):
    return sum((w for path, w in law.items()
                if double(*path[:2]) and double(*path[-2:])), Q(0))


def backwards(law):
    return {path[::-1]: w for path, w in law.items()}


def tv(law):
    rev = backwards(law)
    return sum(abs(law.get(w, 0)-rev.get(w, 0))
               for w in set(law) | set(rev)) / 2


def arrow(law, r):
    # Count a double flip then a pause, and its time reversal.
    ab = sum(p for (x,y,z),p in law.items() if double(x,y) and y==z)
    ba = sum(p for (x,y,z),p in law.items() if x==y and double(y,z))
    assert (ab,ba) == ((Q(1,3),Q(1,3)) if r==1 else (Q(1,10),Q(3,40)))
    if r == Q(1,2):
        assert law[0,3,3] == Q(1,240) and law[3,3,0] == Q(1,320)
    print(f"  double then pause={ab}  pause then double={ba}")


def rank(rows):
    a = [row[:] for row in rows]
    r = 0
    for j in range(len(a)):
        pivot = next((k for k in range(r, len(a)) if a[k][j]), None)
        if pivot is None:
            continue
        a[r], a[pivot] = a[pivot], a[r]
        for i in range(r+1, len(a)):
            if a[i][j]:
                c = a[i][j] / a[r][j]
                for k in range(j, len(a)):
                    a[i][k] -= c*a[r][k]
        r += 1
    return r


def pivot_rank(mass, K, d, p):
    # Forward enumeration of the first 2d double flags with X_d fixed to 000.
    law = {(x,s,0): a*b for x,a in mass.items() for s,b in flaglaw(p,d).items()}
    for t in range(2*d):
        nxt = defaultdict(Q)
        for (x, s, bits), w in law.items():
            h = 1 - (s & 1)
            for y, v in K[h, x].items():
                if t+1 == d and y != 0:
                    continue
                e = double(x, y)
                nxt[y, advance(s,e,d), 2*bits+e] += w*v
        law = nxt
    size = 1 << d
    rows = [[Q(0)]*size for _ in range(size)]
    for (x, s, bits), w in law.items():
        rows[bits//size][bits%size] += w
    assert sum(map(sum, rows)) == mass[0]
    return rank(rows)


def main():
    for r in (Q(1), Q(1,2)):
        mass, K = kernels(r)
        assert all(chance(K,0,x)==0 for x in mass)
        u = chance(K,1,0)
        assert all(chance(K,1,x)==u for x in mass)
        p, q = u/(1+u), 1/(1+u)
        # Any exogenous joint law with both gate marginals q has one free
        # parameter w = P(1,1). Check the two endpoints of this interval.
        corners = []
        for w in (2*q-1, q):
            gates = {(0,0):1-2*q+w, (0,1):q-w, (1,0):q-w, (1,1):w}
            assert min(gates.values()) >= 0 and sum(gates.values()) == 1
            v = sum(mass[x]*a*b*gates[h,k]
                    for h,k in product((0,1), repeat=2) for x in mass
                    for y,a in K[h,x].items() if double(x,y)
                    for z,b in K[k,y].items() if double(y,z))
            assert v == u*u*w
            corners.append(v)
        print(f"r={r}  u={u}  P(double)={p}  P(gate B)={q}")
        print(f"  adjacent doubles for external schedules: [{corners[0]}, {corners[1]}]")
        for d in range(1,4):
            f = visible('feedback',mass,K,d,p,q)
            g = visible('iid',mass,K,d,p,q)
            assert prefix(f) == prefix(g) and f != g
            assert both(f) == 0 and both(g) == p*p
            assert tv(g)==0 and tv(prefix(f))==0
            assert tv(f) == (0 if r==1 else Q(3,40))
            counts = defaultdict(Q)
            for path, w in f.items():
                counts[(path[0]^path[1]).bit_count(), (path[-2]^path[-1]).bit_count()] += w
            if r==Q(1,2):
                expected = [[3,6,3],[5,10,5],[4,4,0]]
                assert all(counts[i,j]==Q(expected[i][j],40)
                           for i,j in product(range(3), repeat=2))
                assert tv(counts)==tv(f)
            binary = defaultdict(Q)
            for path, w in f.items():
                binary[tuple(double(x,y) for x,y in zip(path,path[1:]))] += w
            assert tv(binary) == 0
            if d==1:
                arrow(f,r)
            rk = pivot_rank(mass,K,d,p)
            assert rk == 2**d
            print(f"  L={d+1}  matched paths={len(prefix(f))}  "
                  f"feedback={both(f)}  iid={both(g)}  cut rank={rk}  reverse TV={tv(f)}")
    print('All finite checks passed.')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError("Run without -O")
    main()
