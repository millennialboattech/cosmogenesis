"""ITG-018. Exact checks. Python >= 3.10, standard library."""
from fractions import Fraction as F
from itertools import combinations, product
from collections import defaultdict
import json
S=(-1,1)
# The two-lamp opportunities from ITG-017. Rows are unnormalised.
D=2493
PI=(4,4,3,1)
W={1:[[684,1476,189,144],[1452,684,270,87],[116,192,207,316],[360,252,1674,207]],
   -1:[[0]*4,[0]*4,[240,168,1116,138],[0]*4]}
def kernel():
    L=[[F(-5,4),1,F(1,4),0],[1,F(-5,4),0,F(1,4)],
       [F(1,3),0,F(-2,3),F(1,3)],[0,1,1,-2]]
    for i,j in product(range(4),repeat=2):
        for s in S:
            v=(F(1,3) if i==2 else 1) if s==1 else (F(2,3) if i==2 else 0)
            assert sum(W[s][i][k]*(int(k==j)-L[k][j]) for k in range(4))==D*v*int(j==(i^int(s==1)))
        assert sum(PI[k]*W[s][k][j] for k in range(4) for s in S)==PI[j]*D
def step(v,s):
    return tuple(sum(a*b for a,b in zip(v,col)) for col in zip(*W[s]))
def blocks(width):
    # Sign of the product of the completed block votes, current sum, next state.
    dist={(1,0):PI}
    for b in range(3):
        for t in range(width):
            out=defaultdict(lambda:[0]*4)
            for (p,z),v in dist.items():
                for s in S:
                    key=(p,z+s) if t+1<width else (p*(1 if z+s>0 else -1),0)
                    for i,a in enumerate(step(v,s)):out[key][i]+=a
            dist=out
        mass=12*D**(width*(1+b))
        assert sum(sum(v) for v in dist.values())==mass
        if b==0:q=F(sum(dist[1,0]),mass)
    joined=F(sum(dist[1,0]),mass)
    fresh=(1+(2*q-1)**3)/2
    return dict(w=width,single=float(q),fresh=float(fresh),joined=float(joined),
                rational=dict(single=str(q),fresh=str(fresh),joined=str(joined)))
def choices():
    # Same order everywhere: original, paper changed, pen changed, both.
    masks={'all':'1111','pen':'1100','paper':'1010','pair':'1000','diagonal':'1001'}
    def command(h,m):return tuple(h if c=='1' else 1 for c in m)
    assert len({command(1,m) for m in masks.values()})==1
    assert len({command(-1,m) for m in masks.values()})==5
    counts={}
    for n in range(4):
        for tests in combinations([1,2,3],n):
            counts[''.join(map(str,tests)) or 'none']=len({tuple(m[i] for i in tests) for m in masks.values()})
    assert counts=={'none':1,'1':2,'2':2,'3':2,'12':4,'13':4,'23':4,'123':5}
    # All configurations of pen and paper signs, with c00 fixed negative.
    factor=defaultdict(int)
    for a,b,c,d in product(S,repeat=4):
        if a*c==-1:
            m=''.join('1' if v<0 else '0' for v in (a*c,a*d,b*c,b*d))
            factor[m]+=1
    assert set(factor)==set(masks.values())-{'1000'} and set(factor.values())=={2}
    for m in product('01',repeat=3):
        assert (('1'+''.join(m)) in factor)==(sum(map(int,m))%2==1)
    # Population inversion on all 1/12 grids and joint events.
    def read(counts):
        vec=list(masks.values())
        xyz=[sum(n*int(m[j]) for n,m in zip(counts,vec)) for j in (1,2,3)]
        u=sum(n*int(m[1]=='1' and m[2]=='1') for n,m in zip(counts,vec))
        return (*xyz,u)
    assert read((1,0,0,2,0))==(1,1,1,1)
    assert read((0,1,1,0,1))==(1,1,1,0)
    checked=0
    for sep in combinations(range(16),4):
        cuts=(-1,)+sep+(16,)
        ns=tuple(b-a-1 for a,b in zip(cuts,cuts[1:]))
        x,y,z,g=read(ns)
        assert (g,x-g,y-g,12-x-y-z+2*g,z-g)==ns
        checked+=1
    return dict(masks=masks,sign_assignments=dict(factor),pattern_counts=counts,grid_checked=checked)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    kernel()
    theory=choices()
    theory['widths']=[blocks(w) for w in (1,3,5,7,9,11,15,21)]
    print(json.dumps(theory,indent=2))
