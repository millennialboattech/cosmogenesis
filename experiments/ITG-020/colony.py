"""ITG-020. Exact finite-state calculation. Python 3.10+, standard library.
All recursions use integer weights. Only JSON display values are rounded.
Bit i denotes trainee i choosing teacher i+1 (one) or i-1 (zero).
For a record, bit i denotes a correct vote at position i.
"""
from collections import Counter
from itertools import product
from math import comb
import json

N = 9
M = 1 << N
MASK = M - 1
B = 1 << (N-1)
BUDGETS = (0, 1, 4, 12, 32, 64, 128)
GMAX = 128
states = range(M)

def parent(c):
    return tuple((i + (1 if c >> i & 1 else -1)) % N for i in range(N))

def proposals(c):
    f = parent(c)
    redraw = [i for i in range(N) if f.count(f[i]) == 2]
    assert len(redraw) == 2*(N-len(set(f)))
    mult = B >> len(redraw)
    return [(c ^ sum(1 << j for j, b in zip(redraw, bits) if b), mult)
            for bits in product((0, 1), repeat=len(redraw))]

def laws():
    rows = [proposals(c) for c in states]
    a, d = [1]*M, M
    for t in range(max(BUDGETS)+1):
        assert sum(a) == d and all(a)
        yield t, a, d
        v = [0]*M
        for x, row in zip(a, rows):
            delta = x*row[0][1]
            for y, _ in row:
                v[y] += delta
        a, d = v, d*B

def conditional(k):
    # Count assignments leading to correct final majority by initial correct count.
    m = N-2*k
    win = [0]*(N+1)
    for x, y, z in product(range(k+1), range(m+1), range(k+1)):
        if 2*x+y > N//2:
            win[x+y+z] += comb(k, x)*comb(m, y)*comb(k, z)
    return win

def scores(win, den):
    # win[r] sums probabilities over all initial configurations with r correct votes,
    # scaled by den. Weights 4^r / 5^9 correspond to p=4/5, not uniform p.
    a = f = h = 0
    for r, w in enumerate(win):
        a += 4**r*w
        f += 4**r*(w if r>N//2 else den*comb(N,r)-w)
        # d/dp [p^r (1-p)^(9-r)] at p=4/5, divided by N.
        h += 4**r * (5*r-4*N)*w
    return a/(den*5**N), f/(den*5**N), h/(4*N*den*5**(N-1))

def rotate(x):
    return ((x << 1) & MASK) | (x >> (N-1))

def reflect(x):
    return int(f'{x:09b}'[::-1],2)

def rep(x):
    y = x
    for _ in range(N):
        y = min(y, x, reflect(x))
        x = rotate(x)
    return y

R = [rep(x) for x in states]
C = Counter(R)
classes = sorted(C)
index = {x:i for i,x in enumerate(classes)}

def child(x,c):
    # Bit i reads bit i+1 when c_i=1, and bit i-1 otherwise.
    return ((x >> 1 | (x & 1) << (N-1)) & c) | (rotate(x) & (MASK ^ c))

def generations(a,d):
    # Rotation and reflection leave the vote dynamics equivariant.
    assert all(a[c] == a[rotate(c)] == a[MASK ^ reflect(c)] for c in states)
    T = []
    for x in classes:
        row = Counter()
        for c, v in enumerate(a):
            row[index[R[child(x,c)]]] += v
        assert sum(row.values()) == d
        T.append(tuple(row.items()))
    # Conditional chance of a majority, of all correct or of any correct vote.
    win = [int(x.bit_count() > N//2) for x in classes]
    full = [int(x == MASK) for x in classes]
    any1 = [int(x != 0) for x in classes]
    den = keep = 1
    out = []
    for g in range(GMAX+1):
        w = [0]*(N+1)
        same = 0
        for j,x in enumerate(classes):
            r = x.bit_count()
            w[r] += C[x]*win[j]
            same += C[x]*4**r*(full[j]+den-any1[j])
            assert win[j] + win[index[R[MASK^x]]] == den
            assert 0 <= full[j] <= win[j] <= any1[j] <= den
        A,F,H = scores(w,den)
        # Starting with a single 1 marks descendants of that one teacher.
        u = N*any1[index[1]]
        out.append(dict(g=g, accuracy=A, fidelity=F, influence=H,
                        unanimity=same/(5**N*den), sources=u/den, intact=keep/den,
                        lone_majority=win[index[1]]/den, lone_survival=u/(N*den),
                        pair104=(win[index[R[29]]]-win[index[R[17]]])/den))
        if g == GMAX:
            break
        def step(z):
            return [sum(z[j]*v for j,v in row) for row in T]
        win, full, any1 = map(step, (win,full,any1))
        den *= d
        keep *= a[0]+a[MASK]
    return out

def report():
    ks = [N-len(set(parent(c))) for c in states]
    W = [conditional(k) for k in range(5)]
    one = []
    many = {}
    cross = {}
    for t,a,d in laws():
        freq = [0]*5
        for k,w in zip(ks,a):
            freq[k] += w
        assert freq[0] == a[0]+a[MASK]
        u = sum((N-k)*v for k,v in enumerate(freq))
        w = [sum(x*y for x,y in zip(freq,col)) for col in zip(*W)]
        A,F,H = scores(w,d)
        split = sum(v for c,v in enumerate(a) if child(29,c).bit_count() >= 5 > child(17,c).bit_count())
        one.append(dict(t=t, pair104=split/d, intact=freq[0]/d, sources=u/d, accuracy=A, fidelity=F,
                        influence=H, k_weights=[str(v) for v in freq], den=str(d)))
        for level in (50,90,95,99):
            if 100*freq[0] >= level*d:
                cross.setdefault(str(level), t)
        if t in BUDGETS:
            many[str(t)] = generations(a,d)
            for field in ('intact','sources','accuracy','fidelity','influence','pair104'):
                assert one[-1][field] == many[str(t)][1][field]
    f_inf = sum(comb(N,r)*4**r*max(r,N-r) for r in range(N+1))/(N*5**N)
    limit = dict(sources=1, intact=0, accuracy=4/5, fidelity=f_inf, unanimity=1,
                 influence=1/N, lone_majority=1/N, lone_survival=1/N, pair104=2/N)
    assert many['0'][4]['lone_majority'] == 1/256
    return dict(n=N, p=0.8, classes=len(C), majority_counts=W, first_crossing=cross,
                one=one, many=many, finite_budget_limit=limit)

if __name__ == '__main__':
    print(json.dumps(report(),indent=1,ensure_ascii=False))
