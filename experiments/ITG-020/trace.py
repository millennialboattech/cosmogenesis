"""One persistent choice bit at each seat, one repair round per generation.
Compute with integer weights on rotation/reflection classes of (route, vote).
Print bounds on the limiting values by discarding only a bounded tail.
"""
from collections import Counter
from math import comb
import json
from colony import (N, M, B, MASK, states, child, rotate, reflect, proposals,
                    scores, laws)

LAST = 320

def table():
    # Once routes form a permutation or votes are unanimous, the number
    # of plus votes is constant. The first N+1 class ids record this count.
    lookup = [[-1]*M for _ in states]
    pairs = []
    for c in states:
        for y in sorted({child(x,c) for x in states}):
            if lookup[c][y] >= 0:
                continue
            if c in (0,MASK) or y in (0,MASK):
                lookup[c][y] = y.bit_count()
                continue
            i = N+1+len(pairs)
            pairs.append((c,y))
            a,b = c,y
            for _ in range(N):
                lookup[a][b] = lookup[MASK ^ reflect(a)][reflect(b)] = i
                a,b = rotate(a),rotate(b)
    prop = [proposals(c) for c in states]
    T = []
    for c,y in pairs:
        row = Counter()
        for e,w in prop[c]:
            row[lookup[e][child(y,e)]] += w
        assert sum(row.values()) == B and min(row) >= 0
        T.append(tuple(row.items()))
    return pairs, lookup, T

def first(lookup):
    # First generation uses the same one-round law as fresh replanning.
    _, a, d = next_laws()
    initial = [Counter() for _ in range(N+1)]
    examples = [Counter() for _ in range(3)]
    for c,v in enumerate(a):
        for x in states:
            initial[x.bit_count()][lookup[c][child(x,c)]] += v
        for row,x in zip(examples,(1,29,17)):
            row[lookup[c][child(x,c)]] += v
    assert all(sum(r.values()) == comb(N,j)*d for j,r in enumerate(initial))
    assert all(-1 not in r for r in initial+examples)
    return initial,examples,d

def next_laws():
    it = laws()
    next(it)
    return next(it)

def tail(g):
    # Exact probability of a nonpermutation after g negotiations.
    # Either constant routing pattern is absorbing.
    a = [1]*M
    prop = [proposals(c) for c in states]
    for _ in range(g):
        v = [0]*M
        for x,row in zip(a,prop):
            z = x*row[0][1]
            for y,_ in row:
                v[y] += z
        a = v
    assert sum(a) == M * B**g
    return sum(a[1:-1])/sum(a)

def report():
    pairs,lookup,T = table()
    init,(single,A,Beta),d = first(lookup)
    counts = list(range(N+1))+[y.bit_count() for _,y in pairs]
    win = [int(n > N//2) for n in counts]
    alive = [int(n > 0) for n in counts]
    def dot(r,v):
        return sum(z*v[i] for i,z in r.items())
    def step(v):
        out = [z*B for z in v[:N+1]]
        for r in T:
            u = 0
            for j,b in r:
                u += b*v[j]
            out.append(u)
        return out
    out = [dict(g=0, accuracy=scores([comb(N,r)*int(r>N//2) for r in range(N+1)],1)[0],
                fidelity=1, influence=70*4**4/5**8, unanimity=(1+4**9)/5**9, sources=N,
                intact=1, lone_survival=1, lone_majority=0, pair104=0)]
    for g in range(1,LAST+1):
        if g <= 128 or g in (192,256,LAST):
            w = [dot(r,win) for r in init]
            live = [dot(r,alive) for r in init]
            a,f,h = scores(w,d)
            same = 0
            for j in range(N+1):
                assert w[j]+w[N-j] == d*comb(N,j)
                same += 4**j*(2*d*comb(N,j)-live[j]-live[N-j])
            # A collision in generation 1 irreversibly removes a source.
            # A permutation in generation 1 remains unchanged forever.
            out.append(dict(g=g,accuracy=a,fidelity=f,influence=h,unanimity=same/(5**N*d),
                            sources=N*dot(single,alive)/d,intact=init[1][1]/(N*M*B),
                            lone_survival=dot(single,alive)/d,lone_majority=dot(single,win)/d,
                            pair104=(dot(A,win)-dot(Beta,win))/d))
        if g < LAST:
            win = step(win)
            alive = step(alive)
            d *= B
    return dict(transient_pairs=len(T), per_generation=1, last=LAST, tail=tail(LAST),rows=out)

if __name__ == '__main__':
    print(json.dumps(report(),indent=1))
