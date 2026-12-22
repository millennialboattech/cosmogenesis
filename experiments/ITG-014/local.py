"""ITG-014. Python 3.10+ standard library. No Monte Carlo input.
Exact clocks and stationary fluxes. Error-bounded finite-window probabilities.
Only the final decimal display and the sample classifier use floating point.
"""
from itertools import combinations,permutations
from collections import defaultdict
from fractions import Fraction as Q
from math import comb
from functools import lru_cache
import json

WINDOWS=(4,20,100,1000,10000)
NU=16
STEPS=92

@lru_cache(None)
def reps(n):
    # State at a time: lamp 0 is always written as 0 by common color reversal.
    # Permutations must fix 0.  A tagged flip toggles all other colors in this convention.
    E=list(combinations(range(n),2))
    perms=[]
    for rest in permutations(range(1,n)):
        p=(0,)+rest
        q=[E.index(tuple(sorted((p[i],p[j])))) for i,j in E]
        perms.append((p,q))
    tags={};count=[];states=[]
    for x in range(0,1<<n,2):
        for g in range(1<<len(E)):
            if (x,g) in tags:continue
            before=len(tags)
            for p,q in perms:
                y=sum(((x>>i)&1)<<j for i,j in enumerate(p))
                h=sum(((g>>i)&1)<<j for i,j in enumerate(q))
                tags[y,h]=len(states)
            count.append(len(tags)-before);states.append((x,g))
    assert sum(count)==len(tags)==2**(len(E)+n-1)
    return E,tags,count,states

def matrix(n,kind):
    E,ix,mult,states=reps(n)
    factor=1 if kind=='A' else n-1
    D=4*(n-1)//factor
    base=4*(n-1)*3**(n-1)
    unit=base*NU
    rows=[];arrival=[];pi=[];hist=[0]*n
    for a,(x,g) in enumerate(states):
        d=[0]*n
        degree=same=0
        row=defaultdict(int)
        for j,(u,v) in enumerate(E):
            eq=((x>>u)^(x>>v))&1==0
            if g>>j&1:
                if u==0:degree+=1
                if eq:same+=1;d[u]+=1;d[v]+=1
                frequency=base//(factor*(3 if eq else 1))
            else:
                frequency=base//(4*(n-1))
            row[ix[x,g^(1<<j)],0]+=frequency
        for u in range(n):
            y=x^(1<<u) if u else x^((1<<n)-2)
            row[ix[y,g],int(u==0)]+=base//(3**d[u])
        slack=unit-sum(row.values())
        assert slack>=0
        row[a,0]+=slack
        rows.append(dict(row))
        # Continuous time mass and the stationary post-flip distribution.
        w=mult[a]*D**(len(E)-g.bit_count())*3**same
        pi.append(w)
        arrival.append(w//3**d[0])
        hist[degree]+=arrival[-1]
    tagged=[0]*len(states)
    for a,row in enumerate(rows):
        for (z,tag),mass in row.items():
            assert pi[a]*mass==pi[z]*rows[z].get((a,tag),0)
            if tag:tagged[z]+=pi[a]*mass
    assert tagged==[base*v for v in arrival]
    for k,value in enumerate(hist):
        assert Q(value,sum(hist))==Q(comb(n-1,k)*D**(n-1-k),(D+1)**(n-1))
    return rows,unit,arrival,Q(sum(pi),sum(arrival)),D

def uniform_steps(rows,unit,arrival):
    # Track paths with 0,1,2,3 additional tagged flips. Drop them on flip 4.
    length=len(rows)
    v=[arrival[:]]+[[0]*length for _ in range(3)]
    norm=sum(arrival)
    steps=[]
    for j in range(STEPS+1):
        mass=[sum(a) for a in v]
        assert 0<=sum(mass)<=norm
        steps.append([1-Q(sum(mass[:k]),norm) for k in (1,2,4)])
        if j==STEPS:break
        w=[[0]*length for _ in range(4)]
        for i,row in enumerate(rows):
            for (z,flag),val in row.items():
                for k in range(4-flag):
                    w[k+flag][z]+=val*v[k][i]
        v=w;norm*=unit
    return steps

def window(steps,h):
    z=NU*h
    weight=Q(1);s=0;tot=[Q(0)]*3
    for j,values in enumerate(steps):
        s+=weight
        for i,u in enumerate(values):tot[i]+=weight*u
        weight*=z/(j+1)
    assert z<STEPS+2
    err=weight/(1-z/(STEPS+2))/s
    assert err<Q(1,10**55)
    p1,p2,p4=[t/s for t in tot]
    assert 1>p1>p2>p4>err
    lo=6*(p4-err)/(p2+err)**2
    hi=6*(p4+err)/(p2-err)**2
    assert hi-lo<Q(1,10**30)
    return dict(p1=float(p1),p2=float(p2),p4=float(p4),ratio=float(6*p4/p2**2))

def calculate(n,kind):
    rows,unit,arrival,mu,D=matrix(n,kind)
    steps=uniform_steps(rows,unit,arrival)
    p=Q(1,D+1)
    # When exactly k uniformized steps include k tagged flips, nothing else happened.
    a2=(1-2*p/3)**(n-1)
    a4=(1-8*p/9)**(n-1)
    assert steps[2][1]*NU**2==a2 and steps[4][2]*NU**4==a4
    ratio=a4/a2**2
    m=n-1
    assert ratio==((1+Q(16*m,(12*m+1)**2))**m if kind=='A' else Q(185,169)**m)
    vals={str(t):window(steps,mu/t) for t in WINDOWS}
    return dict(n=n,rule=kind,orbits=len(rows),mu=float(mu),mu_fraction=str(mu),
                target=float(ratio),target_fraction=str(ratio),windows=vals)

def main():
    scenarios={k+str(n):calculate(n,k) for k in 'AB' for n in range(2,6)}
    q=scenarios.pop('B2')
    assert {**q,'rule':'A'}==scenarios['A2']
    nums=sorted(v['windows']['4']['p1'] for v in scenarios.values())
    assert all(b-a>.00001 for a,b in zip(nums,nums[1:]))
    print(json.dumps(scenarios,indent=1,allow_nan=False))
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    main()
