"""Exact absorption, perfect-route survival and time-dependent checks. Standard library."""
from fractions import Fraction as F
from math import comb
import json
import voyage as v

def cycle(m):
    return 9*comb(9-m,m)//(9-m)

def q(e):
    return sum(F(cycle(m),4**m)*(e**m*(1-e)**(9-m)+(1-e)**m*e**(9-m))
               for m in range(5))

def curve(start,ex,stop=512):
    a = F(1)
    vals = [1]
    for t in range(1,stop+1):
        a *= q(start/t**ex)
        vals.append(float(a))
    return vals

def solve(P):
    # Boundary conditions: all methods agree or all tags agree.
    Q,I,D = v.Q,v.ix,v.UNIT
    unknown = [i for i,(k,h,z) in enumerate(Q) if 0<k<9 and 0<h<9]
    idx = {i:j for j,i in enumerate(unknown)}
    def payoff(h):
        return [int(h>0),int(h>=5),int(h==9)]
    ans = {i:list(map(F,payoff(h))) for i,(k,h,z) in enumerate(Q) if i not in idx}
    L = len(unknown)
    mat = []
    for i in unknown:
        row = [0]*(L+3)
        row[idx[i]]=D
        for j,w in P[i]:
            if j in idx:
                row[idx[j]] -= w
            else:
                for b,n in enumerate(payoff(Q[j][1])):
                    row[L+b] += w*n
        mat.append(list(map(F,row)))
    # Rational triangular elimination, no floating-point pivots.
    for i in range(L):
        u = mat[i]
        assert u[i]
        u[i:] = [x/u[i] for x in u[i:]]
        for j in range(i+1,L):
            row = mat[j]
            a = row[i]
            if a:
                for b in range(i,L+3):
                    if u[b]:
                        row[b] -= a*u[b]
    for i in reversed(range(L)):
        ans[unknown[i]] = [mat[i][L+b]-sum(mat[i][j]*ans[unknown[j]][b]
                             for j in range(i+1,L) if mat[i][j]) for b in range(3)]
    for i in range(len(Q)):
        for b in range(3):
            assert sum(w*ans[j][b] for j,w in P[i])==D*ans[i][b]
        assert 0<=ans[i][2]<=ans[i][1]<=ans[i][0]<=1
    def mean(h,z):
        return sum(v.SIZE[i]*ans[i][z] for i,(_,r,_) in enumerate(Q) if h==r)/(512*comb(9,h))
    a = f = c = F(0)
    for h in range(10):
        prob = F(comb(9,h)*4**h,5**9)
        a += prob*mean(h,1)
        f += prob*(mean(h,1) if h>=5 else 1-mean(h,1))
        c += prob*(1-mean(h,0)+mean(h,2))
    result = dict(sources=9*mean(1,0),accuracy=a, fidelity=f,unanimity=c,matched=F(1),
                  intact=q(F(1,2)),split104=mean(4,1)-mean(2,1),lone=mean(1,1),survives=mean(1,0))
    return L,{k:dict(fraction=str(x),value=float(x)) for k,x in result.items()}

def main():
    P = v.council()
    for row,(k,h,z) in zip(P,v.Q):
        assert sum(w*v.Q[j][1] for j,w in row)==v.UNIT*h
    size,ans = solve(P)
    for a,b in v.RATES:
        m,d = v.small_chain(P,v.remap(a,b),a,b)
        assert F(m[0][0]+m[0][9],d)==q(F(a,b))
    # The curves condition on nine sources and a perfect route at the start.
    schedules = [curve(F(1,100),r) for r in range(3)]
    print(json.dumps(dict(transient=size, limits=ans,counts=[cycle(m) for m in range(5)],
                          schedules=schedules),ensure_ascii=False,indent=1))

if __name__=='__main__':
    main()
