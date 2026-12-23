"""ITG-017. Exact two-lamp packet statistics. Standard Python 3.10+."""
from fractions import Fraction as Q
from math import lcm,comb
from itertools import product
from functools import lru_cache
import json

L=[[Q(-5,4),1,Q(1,4),0],[1,Q(-5,4),0,Q(1,4)],
   [Q(1,3),0,Q(-2,3),Q(1,3)],[0,1,1,-2]]
r=[Q(1),Q(1),Q(1,3),Q(1)]
PI=(4,4,3,1)
def inv(M):
    A=[[Q(x) for x in row]+[Q(i==j) for j in range(4)] for i,row in enumerate(M)]
    for i in range(4):
        A[i]=[v/A[i][i] for v in A[i]]
        for t in range(4):
            if i!=t:A[t]=[v-A[t][i]*u for v,u in zip(A[t],A[i])]
    return [row[4:] for row in A]
R=inv([[int(i==j)-z for j,z in enumerate(row)] for i,row in enumerate(L)])
assert all(sum(row)==1 and min(row)>0 for row in R)
for i,j in product(range(4),repeat=2):
    assert PI[i]*L[i][j]==PI[j]*L[j][i]
    assert PI[i]*R[i][j]==PI[j]*R[j][i]
    assert PI[i]*r[i]==PI[i^1]*r[i^1]
T={s:[[R[i^int(s==1)][j]*(r[i] if s==1 else 1-r[i]) for j in range(4)]
      for i in range(4)] for s in (1,-1)}
den=lcm(*(v.denominator for m in T.values() for row in m for v in row))
W={s:[[int(v*den) for v in row] for row in m] for s,m in T.items()}
for j in range(4):
    assert sum(PI[i]*W[s][i][j] for s in W for i in range(4))==den*PI[j]
assert sum(a*b for a,b in zip(PI,r))/12==Q(5,6)
def advance(v,s):
    return tuple(sum(n*e for n,e in zip(v,col)) for col in zip(*W[s]))
@lru_cache(None)
def word(seq):
    if not seq:return PI
    return advance(word(seq[:-1]),seq[-1])
def masses(signs):
    # Sum signed pulses, with exact hidden-state mass at the next opportunity.
    a={0:PI}
    for w in signs:
        b={}
        for k,v in a.items():
            for e in W:
                dest=k+e*w
                vals=advance(v,e)
                if dest in b:vals=tuple(x+y for x,y in zip(b[dest],vals))
                b[dest]=vals
        a=b
    assert sum(map(sum,a.values()))==12*den**len(signs)
    return a
def read(signs,now=1):
    a=masses(signs)
    assert 0 not in a
    x=sum(sum(v) for k,v in a.items() if k<0)
    y=sum(sum(advance(v,now*(1 if k>0 else -1))) for k,v in a.items())
    d=12*den**len(signs)
    return Q(x,d),Q(y,d*den)
def stats(w):
    q=[];seen=[]
    for j in range(w+1):
        p,s=read([-1]*(w-j)+[1]*j)
        q.append(p);seen.append(s)
    assert all(x+y==1 for x,y in zip(q,reversed(q)))
    assert sum(q[:-1])==Q(w,2)+Q(1,2)-q[-1]
    acc=q[0];area=sum(q[:-1])-w*q[-1]
    assert area==(w+1)*(acc-Q(1,2))
    iid=sum(Q(comb(w,j)*5**j,6**w) for j in range(w//2+1,w+1))
    return dict(w=w,hit=float(acc),mirror=float(1-acc),reported=float(seen[-1]),iid=float(iid),
                area=float(area),raw=float(sum(q[:-1])),q=list(map(float,q)),seen=list(map(float,seen)),
                exact={key:str(x) for key,x in [('accuracy',acc),('report',seen[-1]),('area',area)]})
def ordered(w):
    # Equal-prior Bayes rule for a fixed channel and w consecutive compensated bits.
    rows=list(product((1,-1),repeat=w))
    flip=lambda s:tuple(-v for v in s)
    law={s:sum(word(s)) for s in rows}
    total=12*den**w
    assert sum(law.values())==total
    vote=lambda s:1 if sum(s)>0 else -1
    rule={s:(vote(s) if law[s]==law[flip(s)] else (1 if law[s]>law[flip(s)] else -1)) for s in rows}
    assert all(rule[s]==rule[s[::-1]]==-rule[flip(s)] for s in rows)
    q=[]
    for j in range(w+1):
        q.append(Q(sum(n for s,n in law.items() if rule[flip(s[:w-j])+s[w-j:]]<0),total))
    assert all(x+y==1 for x,y in zip(q,reversed(q)))
    assert sum(x-q[-1] for x in q[:-1])==(w+1)*(q[0]-Q(1,2))
    assert q[0]==Q(sum(max(v,law[flip(s)]) for s,v in law.items()),2*total)
    out=dict(w=w,accuracy=float(q[0]),area=float((w+1)*(q[0]-Q(1,2))),
             disagreements=sum(rule[s]!=vote(s) for s in rows),q=list(map(float,q)))
    if w==5:
        out['patterns']={''.join('+' if x>0 else '-' for x in s):dict(
            prob=float(Q(law[s],law[s]+law[flip(s)])),choice=rule[s],majority=vote(s)) for s in rows}
    return out

def graph():
    # All bipartite observation graphs with 3 outgoing and 3 incoming channels.
    # Vertex 0 is fixed to +. Count distinct edge-product tables.
    edges=list(product(range(3),range(3,6)))
    signs=[(1,)+s for s in product((1,-1),repeat=5)]
    for mask in range(512):
        picked=[e for k,e in enumerate(edges) if mask>>k&1]
        comps=list(range(6))
        for a,b in picked:
            i,j=comps[a],comps[b]
            comps=[i if x==j else x for x in comps]
        buckets={}
        for s in signs:
            spec=tuple(s[i]*s[j] for i,j in picked)
            buckets[spec]=buckets.get(spec,0)+1
        assert set(buckets.values())=={2**(len(set(comps))-1)}
    return 512

if __name__=="__main__":
    if not __debug__:raise RuntimeError('enable assertions')
    for k in range(1,12):
        for seq in product((1,-1),repeat=k):
            assert sum(word(seq))==sum(word(seq[::-1]))
    data=[stats(k) for k in [1,3,5,7,9,11,15,21,31,41,63]]
    bayes=[ordered(w) for w in range(1,14,2)]
    for v in bayes:
        for x in data:
            if x['w']==v['w']:assert v['accuracy']+1e-15>=x['hit']
    print(json.dumps(dict(kernel_den=den,weights=W,table=data,bayes=bayes,graphs=graph()),indent=1))
