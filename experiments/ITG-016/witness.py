"""ITG-016. Exact four-probe expectations and extrapolation. Python 3.10+.
No time samples or actual zero-wait requests in the inversion.
"""
import json,sys
from fractions import Fraction as Q
from pathlib import Path
from itertools import product
sys.path.insert(0,str(Path(__file__).resolve().parent))
from boundary import model,diff,resolvent

def P(u,v):
    return (u-v)**2*(v-3*u)*(3*v-u)

def run(n,law,N):
    pi,r,L,H,T=model(n,law)
    d=len(r)
    one=[Q(1)]*d
    dot=lambda a,b:sum(w*x*y for w,x,y in zip(pi,a,b))
    mul=lambda a,b:[x*y for x,y in zip(a,b)]
    act=lambda M,v:[x+y for x,y in zip(v,diff(M,v))]
    cols=[resolvent(L,[Q(i==j) for i in range(d)])[0] for j in range(d)]
    R=[list(row) for row in zip(*cols)]
    assert all(sum(row)==1 and min(row)>=0 for row in R)
    def mat(M,b):return [sum(x*y for x,y in zip(row,b)) for row in M]
    def next_B(B):
        # B_0=I only for reference. B_1=R, B_{h+1}=B_h+R(I-B_h).
        return [[B[i][j]+R[i][j]-sum(R[i][k]*B[k][j] for k in range(d))
                 for j in range(d)] for i in range(d)]
    B=[[Q(i==j) for i in range(d)] for j in range(d)]
    def raw_check(B,M,a):
        # Average over all 16 flags. In a probe slot, success contributes zero,
        # failure contributes -2. A skipped slot contributes +2.
        s=Q()
        for bits in product((0,1),repeat=4):
            b=list(one)
            for pos in range(4,-1,-1):
                if pos==a:b=act(M,b)
                elif bits[pos-(pos>a)]:b=[-2*(1-q)*x for q,x in zip(r,b)]
                else:b=[2*x for x in b]
                if pos:b=mat(B,b)
            s+=dot(one,b)/16
        return s
    def test_gaps(M,a):
        # Independent enumeration of all 16 choices of four random gaps at h=2.
        total=Q(0)
        for gaps in product((1,2),repeat=4):
            b=list(one)
            for i in range(4,-1,-1):
                b=act(M,b) if i==a else mul(r,b)
                if i:
                    steps=gaps[i-1]
                    for _ in range(steps):b=mat(R,b)
                    b=[(2 if steps==1 else -1)*x for x in b]
            total+=dot(one,b)
        return total
    curves=[]
    for h in range(N+1):
        if h==1:B=R
        elif h>1:B=next_B(B)
        assert all(sum(row)==1 for row in B)
        v=[one]
        for _ in range(3):v.append(mat(B,mul(r,v[-1])))
        row=[]
        for M in [H,T]:
            c13=dot(v[1],act(M,v[3]));c22=dot(v[2],act(M,v[2]))
            if h==1:
                assert raw_check(B,M,1)==c13 and raw_check(B,M,2)==c22
            if h==2:
                assert test_gaps(M,1)==c13 and test_gaps(M,2)==c22
            row.append(-32*(c13-dot(v[1],v[3]))+26*(c22-dot(v[2],v[2])))
        if not h:
            for M,val in zip([H,T],row):
                assert val==sum(a*pi[i]*P(r[i],r[j]) for i,l in enumerate(M) for j,a in l.items())
            assert row[1]==0 and (row[0]>0 if n>=3 else row[0]==0)
        if n==2:assert row[0]==row[1]
        curves.append(row)
    def seq(j,gain):
        return dict(target=str(gain*curves[0][j]),value=float(gain*curves[0][j]),
                    extrapolated=[float(gain*row[j]) for row in curves[1:]])
    return dict(local=seq(0,1),other=seq(1,1),weak=seq(0,Q(1,4)))

if __name__=='__main__':
    if not __debug__:raise RuntimeError("Run with assertions")
    for k in range(9):
        for j in range(9):
            x,y=Q(1,3**k),Q(1,3**j)
            assert P(x,y)==3*(x**4+y**4)-16*(x*y**3+x**3*y)+26*x*x*y*y
            assert (P(x,y)==0 if abs(k-j)<=1 else P(x,y)>0)
    print(json.dumps({s:run(int(s[1]),s[0],24) for s in ('A2','A3','B3')},indent=1))
