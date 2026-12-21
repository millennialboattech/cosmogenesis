"""ITG-010 | Python 3.9+ | Exact rational checks, no sampling.
Run python3 check_itg010.py. Figures are probabilities, not single histories.
"""
from fractions import Fraction as Q
from itertools import combinations, product
from math import comb

def states(n):
    return list(product(range(2), repeat=n))

def same(x):
    return len(set(x)) == 1

def flip(x, i):
    return x[:i]+(1-x[i],)+x[i+1:]

def pair_gate(x, k, a):
    """Enumerate ordered draws of unordered pairs, with replacement.
    After a gate opens, the target is independent of the probes.
    """
    pairs = list(combinations(range(len(x)), 2))
    active = 0
    for sample in product(pairs, repeat=k):
        active += any(x[i] != x[j] for i,j in sample)
    s = a + (1-a)*Q(active,len(pairs)**k)
    row = {x:1-s}
    for i in range(len(x)):
        row[flip(x,i)] = s/len(x)
    return row

def imitate(x, e):
    """Target copies a different lamp or takes a fresh fair bit."""
    n = len(x)
    row = {x:Q(0)}
    for i in range(n):
        for v in range(2):
            y = x[:i]+(v,)+x[i+1:]
            row[y] = row.get(y,Q(0))+e/(2*n)
        for j in range(n):
            if i == j:
                continue
            y = x[:i]+(x[j],)+x[i+1:]
            row[y] = row.get(y,Q(0))+(1-e)/(n*(n-1))
    return row

def step(mu, kernel):
    out = {x:Q(0) for x in kernel}
    for x,w in mu.items():
        row = kernel[x]
        assert sum(row.values())==1 and min(row.values())>=0
        for y,p in row.items():
            out[y] += w*p
    return out

def agreed(mu):
    return sum(w for x,w in mu.items() if same(x))

def stationary_gate(K):
    raw = {x:1/(1-row[x]) for x,row in K.items()}
    return {x:w/sum(raw.values()) for x,w in raw.items()}

def mark_changes(K):
    return {x:{y:t/(1-row[x]) for y,t in row.items() if y!=x}
            for x,row in K.items()}

def change_share(K,pi):
    # count arrivals at actual changes by stationary probability flow
    weights = {y:sum(pi[x]*K[x].get(y,Q(0)) for x in K if x!=y) for y in K}
    return agreed(weights)/sum(weights.values())

def mass_all(n,k,a):
    """Independent count by number of lights on."""
    weights = []
    for h in range(n+1):
        u = 1-Q(2*h*(n-h),n*(n-1))
        rate = 1-(1-a)*u**k
        weights.append(comb(n,h)/rate)
    return (weights[0]+weights[-1])/sum(weights)

def main():
    S = states(3)
    start = {x:Q(1,8) for x in S}
    models = {}
    for k in range(5):
        a = Q(1,1+3**k)
        V = {x:imitate(x,2*a) for x in S}
        W = {x:pair_gate(x,k,a) for x in S}
        models[k] = (V,W)
        b = 1-a
        for x in S:
            for K in (V,W):
                assert len(K[x])==4 and min(K[x].values())>0
                assert agreed(K[x])==(b if same(x) else b/3)
            assert all(mark_changes(W)[x][flip(x,i)]==Q(1,3) for i in range(3))
        pi = stationary_gate(W)
        for K in (V,W):
            assert step(pi,K)==pi
        p = agreed(pi)
        assert p == Q(3**k,3**k+3)
        assert change_share(W,pi)==Q(1,4)
        assert step(start,mark_changes(W))==start
        assert all(sum(w for x,w in pi.items() if x[j])==Q(1,2) for j in range(3))
        rho=sum(w*(1 if x[0]==x[1] else -1) for x,w in pi.items())
        assert rho==(4*p-1)/3
        print("k",k,"a",a,"snapshot",p,"changes V",change_share(V,pi),
              "changes W",change_share(W,pi),"d_P^2",2-2*rho**2)
    V,W=models[2]
    x=(0,0,1)
    assert agreed(mark_changes(V)[x])==Q(9,19)
    assert agreed(mark_changes(W)[x])==Q(1,3)
    print("001 next tick (001,000,011,101)")
    for K in (V,W):
        print(" ".join(str(K[x][y]) for y in [x,(0,0,0),(0,1,1),(1,0,1)]))
    # Check all A/B schedules up to length 8, with symmetric initial law.
    count=0
    for length in range(9):
        for order in product((1,2), repeat=length):
            v=w=start
            for k in order:
                v=step(v,models[k][0])
                w=step(w,models[k][1])
            assert v==w
            count += 1
    print("full single-frame law, identical on",count,"schedules")
    # Arbitrary initial state. Branching probabilities given an observed class
    # are the same even for histories that update the posterior within a class.
    for x in S:
        for i in range(2):
            A,B=models[1][i],models[2][i]
            ab=agreed(step(A[x],B))
            ba=agreed(step(B[x],A))
            assert ab-ba==Q(1,20)
    for order in [(1,2),(2,1)]:
        p=agreed(step(step(start,models[order[0]][1]),models[order[1]][1]))
        print("schedule",order,"p",p)
    assert agreed(step(step(start,models[1][1]),models[2][1]))==Q(21,40)
    assert agreed(step(step(start,models[2][1]),models[1][1]))==Q(19,40)
    # A different intervention: keep each setting until one actual flip.
    for i,name in enumerate(("V","W")):
        JA,JB=(mark_changes(models[k][i]) for k in (1,2))
        for x in S:
            lawAB=step(JA[x],JB)
            lawBA=step(JB[x],JA)
            if i==1:
                assert lawAB==lawBA
            assert agreed(lawAB)-agreed(lawBA)==(Q(6,133) if i==0 else 0)
        ab=agreed(step(step(start,JA),JB))
        ba=agreed(step(step(start,JB),JA))
        assert (ab,ba)==((Q(9,28),Q(21,76)) if i==0 else (Q(1,4),Q(1,4)))
        print("One flip per setting:", name,"AB",ab,"BA",ba,"gap",ab-ba)
    # Pausing to check a pair need not make agreement more common.
    # Hold the target *outside* the inspected pair. The reverse sees the same pair.
    controlled={}
    for x in S:
        cols={}
        for i in range(3):
            j,l=[v for v in range(3) if v!=i]
            cols[flip(x,i)]=(Q(1,4) if x[j]==x[l] else Q(1))/3
        cols[x]=1-sum(cols.values())
        controlled[x]=cols
    assert all(controlled[y][x]==w for x,row in controlled.items() for y,w in row.items())
    assert step(start,controlled)==start
    print("One probe, flip only the third lamp: stationary consensus",agreed(start))
    # Full state dynamics versus population formula, including nonmatched a.
    checked=0
    for n in range(2,7):
        X=states(n)
        for k in range(4):
            for a in (Q(1,10),Q(1,3),Q(4,5)):
                K={x:pair_gate(x,k,a) for x in X}
                pi=stationary_gate(K)
                assert step(pi,K)==pi
                assert agreed(pi)==mass_all(n,k,a)
                assert change_share(K,pi)==Q(2,2**n)
                checked+=1
    print("independent stationary comparisons",checked)
    y=(0,0,0,1)
    print("4 lamps 0001 -> unanimous in one tick",
          agreed(imitate(y,Q(1,5))),agreed(pair_gate(y,2,Q(1,10))))
    assert agreed(imitate(y,Q(1,5)))==Q(9,40)
    assert agreed(pair_gate(y,2,Q(1,10)))==Q(31,160)
    print("n, clock consensus %, change consensus % (k=2, a=1/10)")
    for n in (3,4,5,6,8,10,12,16,20):
        p=mass_all(n,2,Q(1,10))
        assert p<=Q(20,20+2**n-2)
        print(n,f"{float(p)*100:.9f}",f"{200/(2**n):.9f}")
    print("All finite checks passed.")

if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Use Python without -O.")
    main()
