"""ITG-016. Single-diary response. Python 3.10+, standard library.
Orbit reduction follows ITG-015. Independent formula for the no-wait limit.
"""
from itertools import combinations, permutations
from collections import defaultdict
from fractions import Fraction as Q
from functools import lru_cache
from math import comb
import json

@lru_cache(None)
def states(n):
    pairs=list(combinations(range(n),2))
    perm=[]
    for t in permutations(range(1,n)):
        p=(0,)+t
        perm.append((p,[pairs.index(tuple(sorted((p[i],p[j])))) for i,j in pairs]))
    ids={};size=[];reps=[]
    for x in range(0,1<<n,2):
        for g in range(1<<len(pairs)):
            if (x,g) in ids:continue
            old=len(ids)
            for p,q in perm:
                y=sum((x>>i&1)<<j for i,j in enumerate(p))
                a=sum((g>>i&1)<<j for i,j in enumerate(q))
                ids[y,a]=len(reps)
            reps.append((x,g));size.append(len(ids)-old)
    assert sum(size)==len(ids)==2**(n-1+len(pairs))
    return pairs,ids,size,reps

def model(n,law):
    pairs,ids,size,reps=states(n)
    m=n-1
    D=4*m if law=='A' else 4
    gamma=Q(D,4*m)
    weights=[];L=[];r=[];local=[];other=[]
    for i,(x,g) in enumerate(reps):
        d=[0]*n;same=0
        row=defaultdict(Q)
        for k,(a,b) in enumerate(pairs):
            agree=not ((x>>a^x>>b)&1)
            if g>>k&1:
                rate=gamma/(3 if agree else 1)
                if agree:d[a]+=1;d[b]+=1;same+=1
            else:rate=Q(1,4*m)
            row[ids[x,g^(1<<k)]]+=rate
        weights.append(size[i]*3**same*D**(len(pairs)-g.bit_count()))
        r.append(Q(1,3**d[0]))
        local.append({ids[x^((1<<n)-2),g]:r[i]})
        avg=defaultdict(Q)
        # Apply this average to a symmetric test function once, not repeatedly
        # as a substitute for a fixed hidden lamp.
        for j in range(1,n):
            k=ids[x^(1<<j),g];v=Q(1,3**d[j])
            row[k]+=v;avg[k]+=v/m
        other.append(dict(avg))
        row[i]-=sum(row.values())
        L.append(dict(row))
    total=sum(weights)
    pi=[Q(x,total) for x in weights]
    for Mat in (L,local,other):
        for i,row in enumerate(Mat):
            for j,w in row.items():assert pi[i]*w==pi[j]*Mat[j].get(i,0)
    assert all(sum(row.values())==0 for row in L)
    return pi,r,L,local,other

def diff(M,f):
    return [sum(a*(f[j]-f[i]) for j,a in row.items()) for i,row in enumerate(M)]

def resolvent(L,v):
    if len(L)<=20:
        M=[[int(i==j)-row.get(j,Q(0)) for j in range(len(L))]+[v[i]] for i,row in enumerate(L)]
        for i in range(len(M)):
            M[i]=[x/M[i][i] for x in M[i]]
            for j in range(len(M)):
                if j!=i and M[j][i]:
                    M[j]=[x-M[j][i]*a for x,a in zip(M[j],M[i])]
        sol=[row[-1] for row in M]
    else:
        rows=[[(j,float(a)) for j,a in row.items() if j!=i] for i,row in enumerate(L)]
        d=[float(1-row[i]) for i,row in enumerate(L)]
        b=list(map(float,v));f=b
        for _ in range(1500):
            new=[(x+sum(w*f[j] for j,w in row))/y for x,row,y in zip(b,rows,d)]
            if max(abs(x-y) for x,y in zip(new,f))<4e-16:break
            f=new
        sol=[Q(round(x*10**14),10**14) for x in new]
    res=max(abs(x-dx-y) for x,dx,y in zip(sol,diff(L,sol),v))
    assert res<Q(1,10**12) and min(sol)>=0 and max(sol)<=1
    return sol,res

def fast(n,law):
    m=n-1;D=4*m if law=='A' else 4;t=Q(1,D+1);s=Q(D+1,D+3)
    a=1-Q(8,9)*t;b=1-Q(2,3)*t;c=1-Q(8,3)/(D+3);d=Q(4,9)*t
    w=lambda l,h:comb(l,h)*s**(h*(l-h))
    z=sum(w(m,h) for h in range(m+1))
    p=2*s**m*z/sum(w(n,h) for h in range(n+1))
    u=v=Q()
    for h in range(m+1):
        k=m-h
        local=a**h+a**k-2*b**m
        other=d*sum(j*c**(j-1) for j in (h,k) if j)/m
        assert (local==other if n==2 else local>=m*(1-t)*other>other>0)
        u+=w(m,h)*local
        v+=w(m,h)*other
    return p,p*u/z,p*v/z

def run(n,law):
    pi,r,L,H,T=model(n,law)
    dot=lambda a,b:sum(w*x*y for w,x,y in zip(pi,a,b))
    p=sum(a*b for a,b in zip(pi,r))
    f=r;eps=Q(0);table=[]
    for k in (0,1,2,3,4):
        if k:
            f,err=resolvent(L,f);eps+=err
        a=diff(H,f);b=diff(T,f)
        skip=2*(p-dot(f,f))
        l=-2*dot(f,a);j=-2*dot(f,b)
        # For the product, the other-lamp operator appears just once.
        both=l+j-2*dot(a,b)
        for M,E in [(H,l),(T,j)]:
            assert E==sum(pi[i]*u*(f[t]-f[i])**2 for i,row in enumerate(M) for t,u in row.items())
        if not k:assert (p,l,j)==fast(n,law)
        if n==2:assert a==b and l==j
        assert all(0<skip+x<1 for x in [0,l,j,both])
        assert j>8*eps
        if n>=3:assert l-j>16*eps
        data=dict(skip=skip,local=l,other=j,both=both,margin=l-j)
        table.append(dict(k=k,**{t:float(x) for t,x in data.items()},max_error=float(16*eps),
                          exact={t:str(x) for t,x in data.items()} if not eps else {}))
    if n>=3:
        # Intervals from 16 eps enclose each reported gain, including rounding slack here.
        x,y=table[1:3];e=1e-10
        assert (y['local']-e)/(x['local']+e) > (y['other']+e)/(x['other']-e)
    return dict(orbits=len(L),success=float(p),p_exact=str(p),rows=table)

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Run with assertions')
    data={law+str(n):run(n,law) for law in 'AB' for n in range(2,6)}
    assert data.pop('B2')==data['A2']
    assert data['A2']['rows'][1]['exact']['local']=='1038/76729'
    print(json.dumps(data,indent=1))
