"""ITG-012: rational orbit calculations. Python 3.9+ standard library.
All starts are iid fair on an empty graph. No simulation or numeric linear algebra.
"""
from itertools import permutations,combinations
from collections import defaultdict
from fractions import Fraction as Q
from functools import lru_cache
from math import factorial,lcm,comb

def solve(M,b):
    # Bareiss elimination using a positive row scaling. -Q of a transient
    # class (or its transpose) is nonsingular with positive principal minors.
    A=[]
    N=len(M)
    for row,r in zip(M,b):
        v=row+[r]
        f=lcm(*(z.denominator for z in v))
        A.append([z.numerator*(f//z.denominator) for z in v])
    last=1
    for k in range(N-1):
        pivot=A[k][k]
        assert pivot>0
        for i in range(k+1,N):
            m=A[i][k]
            for j in range(k+1,N+1):
                if not (A[i][j] or (m and A[k][j])):continue
                y=A[i][j]*pivot-m*A[k][j]
                A[i][j],rem=divmod(y,last)
                assert rem==0
            A[i][k]=0
        last=pivot
    x=[Q(0)]*N
    for i in reversed(range(N)):
        x[i]=(Q(A[i][-1])-sum(A[i][j]*x[j] for j in range(i+1,N)))/A[i][i]
    assert all(sum(a*z for a,z in zip(row,x) if a)==r for row,r in zip(M,b))
    return x

def bits(x):
    return bin(x).count("1")

@lru_cache(None)
def orbits(n):
    # Canonicalize colorings and graphs by simultaneous relabeling and reverse colors.
    E=list(combinations(range(n),2));mask=(1<<n)-1
    P=[]
    for p in permutations(range(n)):
        q=[E.index(tuple(sorted((p[i],p[j])))) for i,j in E]
        px=[sum(((x>>i)&1)<<j for i,j in enumerate(p)) for x in range(1<<n)]
        P.append((px,q))
    rep={}
    for x in range(1<<n):
        for g in range(1<<len(E)):
            if (x,g) in rep:continue
            for px,q in P:
                h=sum(((g>>i)&1)<<j for i,j in enumerate(q))
                rep[px[x],h]=rep[px[x]^mask,h]=(x,g)
    assert len(rep)==2**(n+len(E))
    return rep

def matvec(M,x):
    return [sum(a*b for a,b in zip(row,x) if a) for row in M]
def dot(a,b):
    return sum(x*y for x,y in zip(a,b))

def compute(n,mode):
    E=list(combinations(range(n),2))
    f=1 if mode=='A' else n-1
    D=4*(n-1)//f
    add=Q(1,4*(n-1));drop=Q(1,3*f)
    rep=orbits(n)
    states=sorted(set(rep.values()))
    ns=sum(x==0 for x,g in states)
    idx={st:i for i,st in enumerate(states)}
    N=len(states)
    rows=[]
    for u,(x,g) in enumerate(states):
        row=defaultdict(Q)
        d=[0]*n
        for k,(i,j) in enumerate(E):
            agree=(((x>>i)^(x>>j))&1)==0
            if g>>k & 1:
                rate=drop if agree else 3*drop
                if agree:d[i]+=1;d[j]+=1
            else:rate=add
            row[idx[rep[x,g^(1<<k)]]]+=rate
        for i in range(n):
            row[idx[rep[x^(1<<i),g]]]+=Q(1,3**d[i])
        row[u]-=sum(row.values())
        assert sum(row.values())==0
        rows.append(row)
    # Strong lumpability: every point in an orbit has the same rates into orbits.
    H=[[-rows[i].get(j,0) for j in range(ns)] for i in range(ns)]
    step=[[-rows[j].get(i,0) for j in range(ns,N)] for i in range(ns,N)]
    init=[Q(0)]*N
    for x in range(1<<n):init[idx[rep[x,0]]]+=Q(1,2**n)
    dur=solve(H,[1]*ns)
    occ=solve(step,init[ns:])
    entrance=init[:ns]
    for i,y in enumerate(occ,ns):
        for j,val in rows[i].items():
            if j<ns:entrance[j]+=y*val
    assert sum(entrance)==1 and min(entrance)>=0 and min(occ)>=0
    deg=[Q(2*bits(g),n) for _,g in states[:ns]]
    hazard=matvec(H,[1]*ns)
    # Independent check: stationary distribution at an entry is pi(g|S) times exit rate.
    at_time=[Q(0)]*ns
    for g in range(1<<len(E)):
        m=bits(g)
        at_time[idx[rep[0,g]]]+=Q(3**m*D**(len(E)-m),(D+3)**len(E))
    visit=[a*b/dot(at_time,hazard) for a,b in zip(at_time,hazard)]
    assert sum(at_time)==sum(visit)==1
    assert dot(visit,dur)==Q(D+3,D+1)**(n-1)/n
    p=Q(3,D+3);q=Q(1,D+1)
    assert dot(visit,deg)==(n-1)*(p-2*(p-q)/n)
    out=[sum(occ),dot(entrance,deg),dot(entrance,dur),dot(visit,deg),dot(visit,dur)]
    print(n,mode,'orbits',ns,N-ns,' | ',*(f'{float(z):.10f}' for z in out))
    if n<=3:print('fractions:',*out)
    if n==5:
        chain=[(0,1),(1,2),(2,3),(3,4)]
        split=[(0,4),(1,2),(1,3),(2,3)]
        a,b=[idx[rep[0,sum(1<<E.index(e) for e in edges)]] for edges in [chain,split]]
        assert a!=b
        # Derivatives of survival at zero. H is negative killed generator.
        v=[1]*ns
        for k in range(1,4):
            v=[-y for y in matvec(H,v)]
            print('derivative',k,v[a],v[b],'split minus chain',v[b]-v[a])
            assert v[b]-v[a]==(Q(0) if k<3 else 8*(drop-add/9)*Q(4,81))
        assert dur[b]>dur[a]
        print('mean stay chain / split',*(f'{float(dur[i]):.12f}' for i in (a,b)))
        s=survive_one(H)
        print('survive t=1 chain / split',*(f'{float(s[i]):.12f}' for i in (a,b)))
        assert s[b]-s[a]>Q(1,10**14)
        print('t=1 first / stationary visit',*(f'{float(dot(d,s)):.12f}' for d in (entrance,visit)))

def survive_one(H):
    # Uniformization at rate 15, truncate at 72. Lower bound e^-15.
    W=15
    lo=sum(Q((-1)**j,factorial(j)) for j in range(25+1))**W
    n=len(H)
    weight=lo
    v=[Q(1)]*n
    res=[Q(0)]*n
    total=0
    for j in range(73):
        assert 0<=min(v)<=max(v)<=1
        res=[x+weight*y for x,y in zip(res,v)]
        total+=weight
        v=[x-y/W for x,y in zip(v,matvec(H,v))]
        weight=weight*W/(j+1)
    assert 0<=1-total<Q(1,10**20)
    return res

if __name__=='__main__':
    if not __debug__:raise RuntimeError("Enable assertions.")
    print("n mode | consensus / other orbits | mean first hit, degree at hit, first stay, degree at equilibrium entry, equilibrium visit length")
    for n in range(2,6):
        for mode in ('A','B'):compute(n,mode)
    assert Q(8*2**64-7,2**127)<Q(1,2**60)
    print('128 lamps, T=4 ln 2: exact upper bound',Q(8*2**64-7,2**127))
    print("All exact checks passed.")
