"""Independent direct enumeration and seeded path checks. No imports from the solvers."""
from collections import Counter
from math import comb
from random import Random
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
D = json.loads((ROOT/'theory.json').read_text())
L = json.loads((ROOT/'trace.json').read_text())
R = range(512)
nodes = range(9)
def route(c):
    return tuple((j+[8,1][(c//2**j)%2])%9 for j in nodes)
routes = [route(c) for c in R]
active = []
for parents in routes:
    students = [[] for _ in nodes]
    for i, j in enumerate(parents):
        students[j].append(i)
    active.append(sum(2**i for group in students if len(group)==2 for i in group))
def edit(c,noise):
    return (c & ~active[c]) | (noise & active[c])

def exhaustive():
    # Draw nine fair coins per round even when most are unused.
    rows = [Counter(edit(c,b) for b in R) for c in R]
    counts = [1]*512
    seen = {}
    for t in range(321):
        if t<=128:
            r = D['one'][t]
            h = [0]*5
            split = 0
            for p,z in zip(routes, counts):
                h[9-len(set(p))] += z
                split += z*(sum(j in (0,2,3,4) for j in p)>=5>sum(j in (0,4) for j in p))
            assert sum(h) == 512**(t+1)
            assert all(x * int(r['den']) == int(y) * sum(h) for x,y in zip(h,r['k_weights']))
            assert split/sum(h) == r['pair104']
            for rate in [50,90,95,99]:
                if 100*h[0] >= rate*sum(h):
                    seen.setdefault(str(rate),t)
        if t==320:
            assert sum(counts[1:-1])/sum(counts) == L['tail']
            break
        if t==1:
            weight = counts[:]
        nxt = [0]*512
        for z,row in zip(counts,rows):
            for u,k in row.items():
                nxt[u] += k*z
        counts = nxt
    assert seen == D['first_crossing']
    assert L['rows'][1] == D['many']['1'][1]
    assert L['rows'][0] == D['many']['0'][0]
    assert D['many']['0'][4]['lone_majority'] == 1/256
    assert sum(D['many']['0'][g]['lone_majority'] for g in range(4)) == 0
    assert D['one'][0]['accuracy'] == 371771/390625
    assert L['rows'][0]['accuracy'] == 382976/390625
    assert D['one'][0]['pair104'] == 160/512
    # Enumerate all initial votes separately for every routing multiplicity.
    cache = {}
    def score(f):
        m = tuple(f.count(j) for j in nodes)
        key = tuple(sorted(m))
        if key not in cache:
            a=b=e=h=0
            wins = [0]*10
            for x in R:
                r = x.bit_count()
                votes = sum(key[j] for j in nodes if x>>j&1)
                a += (votes>=5)*4**r
                b += ((votes>=5)==(r>=5))*4**r
                e += (votes in (0,9))*4**r
                wins[r] += votes>=5
                # Force each initial vote first to zero then one.
                for j,q in enumerate(key):
                    if not x>>j&1:
                        h += (votes < 5 <= votes+q)*4**r
            if max(key)<=2:
                assert wins == D['majority_counts'][key.count(2)]
            cache[key]=(a,b,e,h)
        return (*cache[key],len(set(f)),int(len(set(f))==9),
                int(m[0]>0),int(m[0]>=5),int(m[0]+m[4]<5<=m[0]+m[2]+m[3]+m[4]))
    names = ['accuracy','fidelity','unanimity','influence','sources','intact',
             'lone_survival','lone_majority','pair104']
    mult = [5**9]*3+[9*5**8]+[1]*5
    values = [score(f) for f in routes]
    for t in D['many']:
        if t=='0' or t=='1':
            w = [1]*512 if t=='0' else weight
            for k,l,v in zip(names,mult,zip(*values)):
                assert sum(x*y for x,y in zip(v,w))/(l*sum(w)) == D['many'][t][1][k]
    for persist in (False,True):
        # Compose two generations as explicit ancestor lists. No symmetry reduction.
        total = [0]*len(names)
        den = 0
        for c,first in enumerate(routes):
            second = rows[c].items() if persist else enumerate(weight)
            for d,freq in second:
                z = weight[c]*freq
                den += z
                vals = score(tuple(first[j] for j in routes[d]))
                for i,v in enumerate(vals):
                    total[i] += z*v
        expected = (L['rows'] if persist else D['many']['1'])[2]
        for k,l,v in zip(names,mult,total):
            assert v/(l*den) == expected[k], (k,persist)
    assert all(L['rows'][g]['sources']>=L['rows'][g+1]['sources'] for g in range(128))
    print('Exact checks passed: 129 route laws, tail at 320, vote counts, two-generation histories.')

def sample():
    # Common initial judgments and coin streams. Bit positions are the seats.
    # Pre-draw both sets of coins even if the retained sign makes one unnecessary.
    seed, n = 2026122420,32768
    rng = Random(seed)
    keys = ('sources','accuracy','fidelity','unanimity','pair104','intact')
    log = {}
    for tag in ('fresh','trace'):
        log[tag] = {str(g):[0]*len(keys) for g in (1,4,16,64)}
    for _ in range(n):
        votes = [int(rng.randrange(5) < 4) for _ in nodes]
        start = sum(votes)>=5
        F=G=tuple(nodes)
        for g in range(1,65):
            base, coins = rng.getrandbits(9),rng.getrandbits(9)
            c = edit(base,coins)
            last = c if g==1 else edit(last,coins)
            F = tuple(F[i] for i in routes[c])
            G = tuple(G[i] for i in routes[last])
            if g in (1,4,16,64):
                for tag,src in [('fresh',F),('trace',G)]:
                    r = sum(votes[i] for i in src)
                    a = sum(i in (0,2,3,4) for i in src)
                    b = sum(i in (0,4) for i in src)
                    u = len(set(src))
                    vals = [u,r>=5,(r>=5)==start,r in (0,9),a>=5>b,u==9]
                    row = log[tag][str(g)]
                    for i,v in enumerate(vals):
                        row[i] += v
    assert log['fresh']['1'] == log['trace']['1']
    for tag,rows in log.items():
        for g,v in rows.items():
            exact = (L['rows'] if tag=='trace' else D['many']['1'])[int(g)]
            for k,x in zip(keys,v):
                assert abs(x/n-exact[k]) < (0.08 if k=='sources' else 0.015), (tag,g,k,x/n)
    return dict(seed=seed,n=n,fields=keys,totals=log)

if __name__=='__main__':
    exhaustive()
    print('--- simulation.json ---')
    print(json.dumps(sample(),indent=1))
