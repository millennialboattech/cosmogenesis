"""Independent table and observation protocol checks. Python 3.10+, standard library."""
import json,sys
from pathlib import Path
from fractions import Fraction as Q
from itertools import combinations
from math import log,log1p
from collections import Counter

def edges(code,n):
    return [p for i,p in enumerate(combinations(range(n),2)) if code>>i&1]

def split(code):
    adj=[set() for i in range(8)]
    for i,j in edges(code,8):adj[i].add(j);adj[j].add(i)
    if any(len(a)!=2 for a in adj):return
    unseen=set(range(8));sizes=[]
    while unseen:
        todo=[unseen.pop()]
        size=0
        while todo:
            i=todo.pop()
            size+=1
            for j in adj[i]:
                if j in unseen:unseen.remove(j);todo.append(j)
        sizes.append(size)
    return tuple(sorted(sizes))

def named():
    count=0
    for n in range(2,6):
        for g in range(1<<(n*(n-1)//2)):
            rows=[0]*n
            for i,j in edges(g,n):
                rows[i]|=1<<j;rows[j]|=1<<i
            def rate(x,i):
                same=x if x>>i&1 else ~x
                return Q(1,3**((rows[i]&same).bit_count()))
            r=[rate(0,i) for i in range(n)]
            for i in range(n):
                for j in range(n):
                    if i==j:continue
                    s=rate(0,i)*rate(1<<i,j)
                    assert s/(r[i]*r[j])==(3 if rows[j]>>i&1 else 1)
                    count+=1
    print('checked ordered pairs',count)

def check():
    root=Path(__file__).resolve().parent
    tab=json.loads((root/'observations.json').read_text())
    if len(sys.argv)>1:assert tab==json.loads(Path(sys.argv[1]).read_text())
    assert len(tab)==len({v[0] for v in tab})==12346
    ring={split(x):[p,q] for x,p,q in tab if split(x)}
    assert sorted(ring)==[(3,5),(4,4),(8,)]
    for mode in (0,1):
        p=Q(int(ring[8,][mode]),10**18)
        q=Q(int(ring[4,4][mode]),10**18)
        z=Q(int(ring[3,5][mode]),10**18)
        assert z<p<q
        eps=Q(1,10**18)
        # Lower confidence-free numerical bound, using ln(2)>0.6931, ln(1+x)<=x.
        lower=Q(6931,10000)*p*(1-p-eps)/(q-p+eps)**2
        assert lower>(193*10**10 if mode==0 else 433*10**16)
        estimate=log(2)/log1p(float((q-p)**2/(p*(1-p))))
        print('AB'[mode],'gap and repetition bound',f'{float(q-p):.10g}',f'{estimate:.6g}')
        a=sorted(int(r[mode+1]) for r in tab)
        assert all(len(r[mode+1])==19 for r in tab)
        assert min(y-x for x,y in zip(a,a[1:]))>(10**8 if mode==0 else 10000)
        for d in range(1,15):
            f=10**(18-d)
            cnt=Counter((x+f//2)//f for x in a)
            if d in [3,6,8,9,10,13,14]:print('digits',d,'classes',len(cnt),'C8 candidates',cnt[(int(p*10**18)+f//2)//f])
        assert len(cnt)==len(a)
    named()
    print('All table and named-lamp checks passed.')

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    check()
