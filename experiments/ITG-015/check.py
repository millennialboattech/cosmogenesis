"""ITG-015, Python 3.10+, standard library. Finite-state reference calculation.
Floating point proposes f, exact rational residuals bound every displayed result.
"""
from collections import defaultdict
from itertools import permutations, combinations, product
from fractions import Fraction as Q
from functools import lru_cache
from math import comb
import json

def mv(P,x):
    return [sum(v*x[j] for j,v in r.items()) for r in P]

@lru_cache(None)
def reps(n):
    E=list(combinations(range(n),2))
    perms=[]
    for perm in permutations(range(1,n)):
        p=(0,)+perm
        q=[E.index(tuple(sorted((p[i],p[j])))) for i,j in E]
        perms.append((p,q))
    ix={};count=[];states=[]
    # Reverse all colors whenever needed to write lamp 0 as zero.
    for x in range(0,1<<n,2):
        for g in range(1<<len(E)):
            if (x,g) in ix:continue
            before=len(ix)
            for p,q in perms:
                y=sum(((x>>i)&1)<<j for i,j in enumerate(p))
                h=sum(((g>>i)&1)<<j for i,j in enumerate(q))
                ix[y,h]=len(states)
            count.append(len(ix)-before);states.append((x,g))
    assert sum(count)==len(ix)==2**(len(E)+n-1)
    return E,ix,count,states

def setup(n,mode):
    E,ix,count,states=reps(n)
    L=[];r=[];flip=[];weights=[]
    gamma=Q(1,1 if mode=='A' else n-1)
    b=Q(1,4*(n-1));D=int(gamma/b)
    for j,(x,g) in enumerate(states):
        d=[0]*n;same=0
        row=defaultdict(Q)
        for k,(u,v) in enumerate(E):
            agree=((x>>u)^(x>>v))&1==0
            if g>>k&1:
                if agree:d[u]+=1;d[v]+=1;same+=1
                rate=gamma/(3 if agree else 1)
            else:rate=b
            row[ix[x,g^(1<<k)]]+=rate
        for i in range(1,n):
            row[ix[x^(1<<i),g]]+=Q(1,3**d[i])
        row[j]-=sum(row.values())
        L.append(dict(row))
        r.append(Q(1,3**d[0]))
        flip.append(ix[x^((1<<n)-2),g])
        weights.append(count[j]*D**(len(E)-g.bit_count())*3**same)
    pi=[Q(w,sum(weights)) for w in weights]
    for i,j in enumerate(flip):
        assert flip[j]==i and pi[i]*r[i]==pi[j]*r[j]
        assert sum(L[i].values())==0
        for k,u in L[i].items():assert pi[i]*u==pi[k]*L[k].get(i,0)
    return pi,r,flip,L

def solve(r,L):
    # Jacobi iteration on (I-L)f=r, followed by exact residual test.
    pairs=[[(j,float(a)) for j,a in row.items() if j!=i] for i,row in enumerate(L)]
    z=[float(1-row[i]) for i,row in enumerate(L)]
    b=list(map(float,r));f=b
    for _ in range(800):
        t=[(v+sum(w*f[j] for j,w in row))/u for v,u,row in zip(b,z,pairs)]
        if max(abs(x-y) for x,y in zip(f,t))<3e-16:
            f=t;break
        f=t
    out=[Q(round(x*10**14),10**14) for x in f]
    assert min(out)>0 and max(out)<=1
    res=max(abs(x-y-u) for x,y,u in zip(out,mv(L,out),r))
    assert res<Q(1,10**12)
    return out,res

def two():
    # Independent four-state check: empty/equal, empty/different, edge/equal, edge/different.
    r=[Q(1),Q(1),Q(1,3),Q(1)]
    K=[[0,1,0,0],[1,0,0,0],[0,0,Q(2,3),Q(1,3)],[0,0,1,0]]
    L=[[Q(-5,4),1,Q(1,4),0],[1,Q(-5,4),0,Q(1,4)],
       [Q(1,3),0,Q(-2,3),Q(1,3)],[0,1,1,-2]]
    col=lambda M,x:[sum(a*b for a,b in zip(row,x)) for row in M]
    f=[Q(v,277) for v in (257,263,153,231)]
    pi=[Q(v,12) for v in (4,4,3,1)]
    assert [x-y for x,y in zip(f,col(L,f))]==r
    dot=lambda u,v:sum(w*x*y for w,x,y in zip(pi,u,v))
    p=sum(w*x for w,x in zip(pi,r));q0=dot(f,f);q1=dot(f,col(K,f))
    assert p==Q(5,6) and q0==Q(166115,230187) and q1==Q(164558,230187)
    assert 2*(q0-q1)==Q(1038,76729)
    # All outcome-word reversal checks for n=2 up to length 7 using the resolvent.
    A=[[Q(int(i==j)-L[i][j]) for j in range(4)]+[Q(int(i==j)) for j in range(4)] for i in range(4)]
    for i in range(4):
        A[i]=[x/A[i][i] for x in A[i]]
        for j in range(4):
            if j!=i:A[j]=[u-A[j][i]*v for u,v in zip(A[j],A[i])]
    B=[row[4:] for row in A]
    def prob(seq):
        x=[Q(1)]*4
        for y in reversed(seq):
            x=col(B,[(r[i]*x[i^1] if y else (1-r[i])*x[i]) for i in range(4)])
        return sum(a*b for a,b in zip(pi,x))
    assert col(B,r)==f
    for k in range(1,8):
        words={word:prob(word) for word in product((0,1),repeat=k)}
        assert sum(words.values())==1 and all(u==words[w[::-1]] for w,u in words.items())
    return [str(y) for y in [p,q0,q1,2*(q0-q1)]]

def model(n,mode):
    pi,r,flip,L=setup(n,mode)
    f,res=solve(r,L)
    p=sum(x*y for x,y in zip(pi,r))
    # Independent check using color counts, without the orbit representation.
    D=4*(n-1) if mode=='A' else 4
    t=Q(D+1,D+3)
    Z=lambda k:sum(comb(k,h)*t**(h*(k-h)) for h in range(k+1))
    assert p==2*t**(n-1)*Z(n-1)/Z(n)
    q0=sum(w*x*x for w,x in zip(pi,f))
    q1=sum(w*x*((1-y)*x+y*f[j]) for w,x,y,j in zip(pi,f,r,flip))
    gap=sum(w*y*(x-f[j])**2 for w,x,y,j in zip(pi,f,r,flip))
    assert gap==2*(q0-q1) and gap>8*res
    assert abs(sum(w*x for w,x in zip(pi,f))-p)<=res
    if n==2:assert abs(gap-Q(1038,76729))<=8*res
    return dict(orbits=len(pi),p=float(p),p_exact=str(p),q0=float(q0),q1=float(q1),
                diff0=float(2*(p-q0)),diff1=float(2*(p-q1)),gap=float(gap),
                max_error=float(8*res))

if __name__=='__main__':
    if not __debug__:raise RuntimeError("Enable assertions")
    vals={k+str(n):model(n,k) for k in 'AB' for n in range(2,6)}
    assert vals.pop('B2')==vals['A2']
    print(json.dumps(dict(exact2=two(),table=vals),indent=1))
