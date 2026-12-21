"""ITG-011. Python 3.9+ standard library. Run with assertions.
No sampled estimates. States use bit i for lamp i. Links in lexicographic order.
"""
from fractions import Fraction as Q
from itertools import combinations
from math import comb
from functools import lru_cache

def same(x,i,j):
    return ((x>>i) & 1)==((x>>j) & 1)

def pairs(n):
    return list(combinations(range(n),2))

def degree_same(x,g,edges):
    d=[0]*(len(edges)+1)
    for b,(i,j) in enumerate(edges):
        if g>>b & 1 and same(x,i,j):
            d[i]+=1
            d[j]+=1
    return d

def moves(n,x,g,feedback=True,revisit=False):
    e=pairs(n)
    d=degree_same(x,g,e)
    for i in range(n):
        yield (x^(1<<i),g),Q(1,3**d[i] if feedback else 1)
    for b,(i,j) in enumerate(e):
        r=Q(1,3 if same(x,i,j) else 1) if g>>b & 1 else Q(1,4*(n-1))
        if revisit and (g>>b)&1:
            r/=n-1
        yield (x,g^(1<<b)),r

@lru_cache(None)
def terms(n,D):
    # Summing over all contact graphs at fixed h lit lamps.
    return tuple(comb(n,h)*(D+3)**(comb(n,2)-h*(n-h))*(D+1)**(h*(n-h))
                 for h in range(n+1))

def Z(n,D):
    return sum(terms(n,D))

def stats(n,revisit=False):
    D=4 if revisit else 4*(n-1)
    z=Z(n,D)
    agreement=1-Q(sum(2*h*(n-h)*t for h,t in enumerate(terms(n,D))),n*(n-1)*z)
    edge_same=agreement*Q(3,D+3)
    present=edge_same+(1-agreement)*Q(1,D+1)
    isolated=Q(2*D**(n-1)*Z(n-1,D),z)
    dimer=Q((n-1)*8*D**(2*(n-2))*Z(n-2,D),z)
    path=Q(3*comb(n-1,2)*32*D**(3*(n-3)+1)*Z(n-3,D),z) if n>=3 else Q(0)
    return agreement,edge_same/present,isolated,dimer,path

def consensus(n,revisit):
    D=4 if revisit else 4*(n-1)
    return Q(2*terms(n,D)[0],Z(n,D)),Q(D+3,D+1)**(n-1)/n

def matrix(n,g):
    inf=n+1
    d=[[0 if i==j else inf for i in range(n)] for j in range(n)]
    for b,(i,j) in enumerate(pairs(n)):
        if g>>b&1:
            d[i][j]=d[j][i]=1
    for k in range(n):
        for i in range(n):
            for j in range(n):
                d[i][j]=min(d[i][j],d[i][k]+d[k][j])
    return d

def check_joint(n,revisit=False):
    D=4 if revisit else 4*(n-1)
    full=flux=0
    edges=pairs(n)
    mass={}
    direct=[0]*7
    metric_tests=0
    for g in range(1<<len(edges)):
        d=matrix(n,g)
        component=[i for i in range(n) if d[i][0]<=n]
        count=sum((g>>t)&1 for t,(i,j) in enumerate(edges) if i in component)
        forest=True
        for i in range(n):
            C=[j for j in range(n) if d[i][j]<=n]
            forest &= sum((g>>t)&1 for t,(u,v) in enumerate(edges) if u in C) == len(C)-1
        tot=0
        raw={e:0 for e in edges}
        for x in range(1<<n):
            w=1
            for t,(i,j) in enumerate(edges):
                if g>>t&1:
                    w*=3 if same(x,i,j) else 1
                else:
                    w*=D
            if x==0 or x==2**n-1:
                full+=w
                flux+=sum(w*r for (y,h),r in moves(n,x,g,True,revisit) if y!=x)
            mass[x,g]=w
            tot+=w
            for i,j in edges:
                raw[i,j]+=w if same(x,i,j) else -w
            for k,obs in enumerate([True,same(x,0,1),g&1,(g&1) and same(x,0,1),
                                     len(component)==1,len(component)==2,
                                     len(component)==3 and count==2]):
                direct[k]+=w*int(obs)
        c=[[Q(1) for _ in range(n)] for _ in range(n)]
        for i,j in edges:
            v=Q(raw[i,j],tot)
            c[i][j]=c[j][i]=v
            assert 0<=v<1 and (v==0)==(d[i][j]>n)
            if forest and d[i][j]<=n:
                assert v==Q(1,2**d[i][j])
        for i,j,k in combinations(range(n),3):
            for a,b,l in ((i,j,k),(j,k,i),(k,i,j)):
                assert c[a][b]>=c[a][l]*c[l][b]
                metric_tests+=1
    z,agree,e,agree_e,isolated,dimer,path=direct
    assert z==Z(n,D)
    assert consensus(n,revisit)==(Q(full,z),full/flux)
    assert stats(n,revisit)==(Q(agree,z),Q(agree_e,e),Q(isolated,z),Q(dimer,z),Q(path,z))
    checks=0
    for (x,g),w in mass.items():
        for (y,h),r in moves(n,x,g,True,revisit):
            if (x,g)>=(y,h):
                continue
            back=Q(1,3**degree_same(y,h,edges)[(x^y).bit_length()-1]) if x!=y else None
            if g!=h:
                i,j=edges[(g^h).bit_length()-1]
                back=Q(1,(n-1 if revisit else 1)*(3 if same(y,i,j) else 1))
            assert w*r==mass[y,h]*back
            checks+=1
    return len(mass),checks,metric_tests

def log2_bounds():
    # Bounds for ln(2) from 2 atanh(1/3).
    m=24
    lo=sum(Q(2,(2*j+1)*3**(2*j+1)) for j in range(m))
    return lo,lo+Q(2,(2*m+1)*3**(2*m+1))*Q(9,8)

def reset_test(keep,feedback):
    # Four lamps. Start from the sole link (0,1), or delete it.
    # Uniformization rate 12 => Poisson mean 3 ln(2), exp(-mean)=1/8.
    n=4
    base=12*3**3*12
    rows={}
    for x in range(16):
        for g in range(64):
            row={}
            for y,r in moves(n,x,g,feedback):
                freq=r*base/12
                assert freq.denominator==1
                row[y]=int(freq)
            row[x,g]=base-sum(row.values())
            assert row[x,g]>=0
            rows[x,g]=list(row.items())
    u={(x,int(keep)):1 for x in range(16)}
    norm=16
    lo,hi=log2_bounds()
    p=Q(0)
    weight=Q(1,8)
    weight_sum=0
    for j in range(29):
        assert sum(u.values())==norm
        z=sum(w for (x,g),w in u.items() if same(x,0,1))
        p+=weight*Q(z,norm)
        weight_sum+=weight
        weight*=3*lo/(j+1)
        v={}
        for case,w in u.items():
            for dest,c in rows[case]:
                v[dest]=v.get(dest,0)+w*c
        u=v
        norm*=base
    # Lower bounds on all component weights. The missing mass bounds all errors.
    assert 0<=1-weight_sum<Q(1,10**20)
    return p,p+(1-weight_sum)

def main():
    for revisit in (False,True):
        print("contact expiry:","at random recheck" if revisit else "independent")
        totals=[0,0,0]
        for n in range(2,6):
            a=check_joint(n,revisit)
            totals=[x+y for x,y in zip(a,totals)]
            print("n",n,"states / reversible pairs / triangle tests",*a)
        print("totals",*totals)
        print("n  consensus  1-consensus  mean_visit_length")
        for n in (2,3,4,5,8,16,32,64,128):
            prob,stay=consensus(n,revisit)
            print(n,*(f"{float(x):.10g}" for x in (prob,1-prob,stay)))
    print("independent expiry only")
    print("n   fixed_pair_equal   linked_pair_equal   isolated   dimer   3_path")
    for n in (2,3,4,5,8,16,32,64,128):
        s=stats(n)
        assert s[1]>=Q(3,4) and 0<=2*s[0]-1<=Q(3,n-1)
        print(n,*(f"{float(v):.9f}" for v in s))
    lo,hi=log2_bounds()
    bound=Q(17,96)-3*hi/16
    print("t=ln(2)/4",f"{float(lo/4):.12f}")
    assert bound>Q(471,10000)
    print("universal lower bound on excess agreement",f"{float(bound):.12f}")
    for feedback in (True,False):
        a=reset_test(True,feedback)
        b=reset_test(False,feedback)
        print("n=4 feedback",feedback,"keep,cut,delta (+/- 1e-12)",
              *(f"{float(z):.12f}" for z in [a[0],b[0],a[0]-b[0]]))
        if feedback:
            assert a[0]-b[1]>bound
        else:
            assert all(s[0]<=Q(1,2)<=s[1] for s in (a,b))
    # T=4 ln 2. Bound the pair-covariance term exp(ln(2)/127)-1
    # from above by x/(1-x), x being the upper bound on ln(2)/127.
    n,k=128,32
    x=hi/(n-1)
    early=4*(Q(1,n)+x/(1-x))+(1+4*k*hi)*Q(1,2**(k-1))
    assert early<Q(533,10000)
    print("n=128 either clock, empty start: upper bound on hit by T=4 ln 2",f"{float(early):.10f}")
    print("All finite checks passed.")

if __name__=='__main__':
    if not __debug__:
        raise RuntimeError("Enable assertions.")
    main()
