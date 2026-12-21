"""ITG-009. Python 3.9+, standard library. Run without -O.
Exact counts. No random simulation. Candidate numbering excludes the known B.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import permutations
from functools import lru_cache
from decimal import Decimal as D, localcontext

N = 20
MASS = N*(N-1)*2

@lru_cache(None)
def interval(units):
    x = F(units,70)
    v = total = F(1)
    for j in range(1,25):
        v *= -x/j
        total += v
    p = 1-total
    q = p+v*x/25
    assert 0 <= p <= q <= 1
    return p+F(4,5)*p*p, q+F(4,5)*q*q

@lru_cache(None)
def better(shape):
    lo,hi = interval(20)
    vals = [interval(z) for z in shape]
    if sum(a for a,b in vals) > 21*hi:
        return True
    assert sum(b for a,b in vals) < 21*lo
    return False

def film(a,b,c,mode):
    plan = [20]*21
    plan[a] -= 1
    plan[b] += 1
    plan[a],plan[c] = plan[c],plan[a]
    tape = [tuple(plan)]
    for t in range(2,21):
        src = a if mode=='name' else plan.index(min(plan))
        dst = min((i for i in range(21) if i!=src),key=plan.__getitem__)
        if t==2 and mode=='tie':
            assert plan[dst]==plan[a]==20 and src==c
            dst = a
        plan[src] -= 1
        plan[dst] += 1
        tape.append(tuple(plan))
    return tuple(tape)

def film_check():
    counts = Counter()
    for a,b,c in permutations(range(21),3):
        by_min = film(a,b,c,'balance')
        by_id = film(a,b,c,'name')
        by_tie = film(a,b,c,'tie')
        for t in range(20):
            shape = tuple(sorted(by_min[t]))
            assert shape == tuple(sorted(by_tie[t]))
            assert sum(shape)==420 and min(shape)>=0
            assert better(shape)==(t+1>=17)
            assert better(tuple(sorted(by_id[t])))==(t+1>=18)
        assert by_tie[1][a]==21 and by_tie[0][a]==20
        assert by_id[1][a]==19
        counts[b,c] += 1
    assert len(counts)==420 and set(counts.values())=={19}
    print("All 7980 triples. First improvement: balance 17, name 18, tie 17.")
    print("Tie and balance agree on all 159600 sorted ledgers.")
    with localcontext() as ctx:
        ctx.prec=45
        def f(k):
            p = 1-(-D(k)/70).exp()
            return p+D('0.8')*p*p
        for t in (16,17):
            gain = (1-(-D(20)/70).exp())/2*(f(20-t)+t*f(21)-(t+1)*f(20))
            print("Delta at step",t, f"{gain:+.12f}")

def parts(n,cap):
    if not n:
        yield ()
        return
    for first in range(min(n,cap),0,-1):
        for tail in parts(n-first,first):
            yield (first,)+tail

def name_only():
    # A deterministic code up to permutations of people and of labels.
    histogram = Counter()
    highest = {}
    for sizes in parts(N,N):
        k=len(sizes)
        histogram[k]+=1
        code = [j for j,t in enumerate(sizes) for _ in range(t)]
        hits = 0
        for c in range(N):
            # One correct name per nonempty label in each of the 20 ledgers.
            hits += len({label for i,label in enumerate(code) if i!=c})
        highest[k]=max(hits,highest.get(k,0))
    assert sum(histogram.values())==627
    print("Name alone. 627 partitions. K, best before swap, informed benchmark:")
    for k in range(1,N+1):
        best=max(highest[t] for t in range(1,k+1))
        assert best == 20*k-max(0,2*k-20)
        if k in (1,2,4,8,16,19,20):
            print(k,F(best,380),F(min(k,19),19))

def evaluate(code):
    # For every C and record m choose each answer independently by posterior mode.
    # Entry i gives Pr(m=1 | i,H=0), Pr(m=1 | i,H=1), integers or fractions.
    hits_name=hits_light=0
    for c in range(N):
        rows=[row for i,row in enumerate(code) if i!=c]
        ones=[sum(row) for row in rows]
        hits_name += max(ones)+2-min(ones)
        y0,y1 = map(sum,zip(*rows))
        hits_light += max(y0,y1)+max(19-y0,19-y1)
    return F(hits_name,MASS),F(hits_light,MASS)

def check_one_bit():
    options = ((0,0),(1,1),(0,1),(1,0))
    outcomes=Counter()
    for z in range(N+1):
        for o in range(N+1-z):
            for same in range(N+1-z-o):
                h=(z,o,same,N-z-o-same)
                code=[v for n,v in zip(h,options) for _ in range(n)]
                p,q=evaluate(code)
                assert p<=F(2,19) and p+q<=F(20,19) and 19*p+q<=F(29,10)
                outcomes[p,q]+=1
    assert sum(outcomes.values())==1771
    front=sorted((p,q) for p,q in outcomes if not any(
        (r,s)!=(p,q) and r>=p and s>=q for r,s in outcomes))
    assert front==[(F(40+i*19,760),1-F(i,40)) for i in range(3)]+[
        (F(78+i,760),1-F(i+2,40)) for i in (1,2)]
    print("One bit. 1771 count vectors cover all 4^20 deterministic maps.")
    print("Nondominated (name, light):")
    for p,q in front:
        print(p,q,f"{100*float(p):.6f}%",f"{100*float(q):.2f}%")
    # Interpolation uses local randomness while writing, no seed to decode.
    for segment in (1,2):
        for n in range(101):
            t=F(n,100)
            default=(0,1)
            pair=[(0,1-t),(t,1)]
            if segment==1:
                code=pair+[default]*18
                target=(F(1,19)+t/20,1-t/20)
            else:
                code=[(0,0),(1,1)]+pair+[default]*16
                target=(F(39,380)+t/380,F(19,20)-t/20)
            assert evaluate(code)==target
    print("202 exact checks on the two line segments.")

    # New assumption: the weight of each strategy grows in proportion
    # to its expected score when the name is requested with frequency f.
    for i in range(101):
        f=F(i,100)
        def fitness(pq):
            p,q=pq
            return f*p+(1-f)*q
        best=max(map(fitness,outcomes))
        win={x for x in outcomes if fitness(x)==best}
        target=([front[0]] if i<50 else front[:3] if i==50 else
                [front[2]] if i<95 else front[2:] if i==95 else [front[4]])
        if i in (0,100):  # A zero-weight question may be ignored.
            assert win.intersection(front)==set(target)
        else:
            assert win==set(target), (i,win,target)
        if i in (10,50,90,95,99):
            print("Name frequency",f,"best deterministic frontier rows (1-5):",
                  [front.index(x)+1 for x in target])
    fit=[F(9,10)*p+F(1,10)*q for p,q in front[::2]]
    masses=[F(1,3)]*3
    for j in range(100):
        a=[w*s for w,s in zip(masses,fit)]
        masses=[x/sum(a) for x in a]
    assert masses==[x**100/sum(y**100 for y in fit) for x in fit]
    print("Three initial types, equal weights, f=0.90, after 100 updates:",
          *(f"{float(m):.10g}" for m in masses))

if __name__=='__main__':
    if not __debug__:
        raise RuntimeError("Enable assertions")
    film_check()
    name_only()
    check_one_bit()
    print("All checks passed.")
