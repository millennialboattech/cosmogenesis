"""ITG-019. Integer and rational checks of training, handoffs and retention.
Python >= 3.10, standard library. No imports from previous stations needed.
"""
from math import comb
from fractions import Fraction as Q
from functools import lru_cache
from itertools import product
from collections import defaultdict
import json

# ITG-017: kernels for success/failure followed by the wait until the next chance.
# Order: absent/equal, absent/different, linked/equal, linked/different.
D=2493
W={1:[[684,1476,189,144],[1452,684,270,87],[116,192,207,316],[360,252,1674,207]],
   -1:[[0]*4,[0]*4,[240,168,1116,138],[0]*4]}
pi=[4,4,3,1]
def training():
    L=[[Q(-5,4),1,Q(1,4),0],[1,Q(-5,4),0,Q(1,4)],
       [Q(1,3),0,Q(-2,3),Q(1,3)],[0,1,1,-2]]
    # W_s (I-L) = D J_s. Recheck kernel against the original lamp law.
    for i,j in product(range(4),repeat=2):
        for s in W:
            target=(Q(1,3) if i==2 else 1) if s==1 else (Q(2,3) if i==2 else 0)
            assert sum(W[s][i][a]*(int(a==j)-L[a][j]) for a in range(4))==D*target*int(j==(i^int(s==1)))
    hit=tie=mass=0
    for seq in product([1,-1],repeat=9):
        state=pi
        for s in seq:
            state=[sum(a*b for a,b in zip(state,col)) for col in zip(*W[s])]
        w=sum(state)
        assert w>0
        mass+=w
        if sum(seq)>0:hit+=w
        if sum(seq[1:])==0:tie+=w
    assert mass==12*D**9
    return Q(hit,mass),Q(tie,mass)

def schedules(n):
    if not n:
        yield ()
    for b in range(1,n+1):
        for tail in schedules(n-b):
            yield (b,)+tail

@lru_cache(None)
def draw(b,sgn,shared):
    # The input sign is that of the surviving majority relative to the habit.
    u=5 if sgn==1 else 1 if sgn==-1 else 3
    values=[]
    for k in range(b+1):
        a=Q(comb(b,k)*u**k*(6-u)**(b-k),6**b)
        c=Q(u if k==b else 6-u if k==0 else 0,6)
        values.append((1-shared)*a+shared*c)
    assert sum(values)==1
    return tuple(values)

def calc(sched,shared=Q(0),marked=0):
    # 'marked' boards have already been replaced and all active boards freshly trained.
    n=sum(sched)+marked
    assert n%2
    d={marked:Q(1)};s=marked
    for b in sched:
        t=defaultdict(Q)
        for h,v in d.items():
            score=n-s-b+2*h-s
            for a,w in enumerate(draw(b,(score>0)-(score<0),shared)):
                if w:t[h+a]+=w*v
        assert sum(t.values())==1
        s+=b;d=t
    return sum(v for h,v in d.items() if 2*h>n)

def upper(k):
    return sum(Q(comb(k,j)*5**j,6**k)*(Q(1,2) if 2*j==k else int(2*j>k)) for j in range(k+1))

def exact_row(s):
    v=calc(s)
    return dict(s=list(s),value=float(v),exact=str(v),contrast=float(2*v-1))

def build():
    a,tie=training()
    allrows=[];checked=0
    for n in (3,5,7,9,11):
        rows=[exact_row(s) for s in schedules(n)]
        checked+=len(rows)
        assert all(Q(1,2)<=Q(t['exact'])<=upper(n-t['s'][-1])<=upper(n-1) for t in rows)
        assert calc((n-1,1))==upper(n-1)
        if n==9:allrows=rows
    seq=calc((1,)*9);quick=calc((8,1))
    assert quick>seq>Q(5,6)
    critical=(quick-seq)/(quick-Q(5,6))
    assert calc((8,1),critical)==seq
    assert calc((1,)*9,Q(1))==seq
    noisy=[]
    for prob in [Q(0),Q(1,100),critical,Q(3,100),Q(1,10),Q(1,2),Q(1)]:
        res=[(calc(s,prob),s) for s in schedules(9)]
        mx=max(v for v,s in res)
        noisy.append(dict(p=float(prob),one=float(seq),eight=float(calc((8,1),prob)),
                         best=float(mx),count=sum(v==mx for v,s in res),schedule=list(next(s for v,s in res if v==mx))))
    presets=[[1]*9,[8,1],[1,8],[3]*3,[4,5],[5,4],[9]]
    details=[]
    for sched in presets:
        x=calc(tuple(sched))
        details.append({**exact_row(sched),'target':float(Q(1,2)+(2*x-1)*(a-Q(1,2))),
                        'first':float(tie*(2*x-1))})
    # A single second practice after j individual replacements. Archive previously carried +.
    mid=[]
    for j in range(10):
        v=calc((1,)*(9-j),marked=j)
        mid.append(dict(j=j,active=float(v),exact=str(v),archive=int(j<=4),contrast=float(2*v-1)))
    assert all(row['active']==1 for row in mid[5:])
    alpha=2*quick-1
    cycles=[]
    for m in [1,2,3,4,5,8,10,16,20,32,64]:
        contrast=alpha*(alpha*Q(2,3))**(m-1)
        cycles.append(dict(m=m,agreement=float((1+contrast)/2),effect=float(contrast),aligned=float((1+alpha**m)/2)))
    return dict(train=float(a),train_exact=str(a),tie=float(tie),tie_exact=str(tie),checked=checked,
                all=allrows,details=details,critical=float(critical),critical_exact=str(critical),
                correlated=noisy,practice=mid,cycles=cycles)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    print(json.dumps(build(),separators=(',',':')))
