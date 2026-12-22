"""ITG-013. Exact integer powers for a general initial contact graph.
Python 3.10+ standard library. No graph isomorphism package or simulations.
"""
from fractions import Fraction as Q
from math import factorial
from itertools import combinations
from collections import defaultdict

def rings(*lengths):
    edges=[]
    first=0
    for k in lengths:
        assert k>=3
        edges.extend((first+i,first+(i+1)%k) for i in range(k))
        first+=k
    return first,edges

def coefficients(graph,mode,order):
    """Taylor coefficients from the original generator. No motif counts as input."""
    n,edges=graph
    pairs=list(combinations(range(n),2))
    bits=[1<<j for j in range(len(pairs))]
    masks=[sum(bit for bit,e in zip(bits,pairs) if i in e) for i in range(n)]
    start=sum(bits[pairs.index(tuple(sorted(e)))] for e in edges)
    assert start.bit_count()==len(edges) and mode in 'AB' and order>=2
    scale=4*(n-1)*3**(n-1)
    plus=scale//(4*(n-1)); minus=scale//(3 if mode=='A' else 3*(n-1))
    a=[scale//3**i for i in range(n)]
    # Collapse the final two steps: M*1 = -H, M^2*1 = H^2 - L H.
    # a and dh have one and two factors of scale respectively.
    dh=[(n-1-i)*plus*(a[i+1]-v) if i+1<n else 0 for i,v in enumerate(a)]
    dh=[v+i*minus*(a[i-1]-a[i]) for i,v in enumerate(dh)]
    v={start:1}
    deriv=[1,-sum(a[(start&m).bit_count()] for m in masks)]
    for step in range(order-1):
        w=defaultdict(int)
        total=0
        for g,y in v.items():
            h=z=0
            for mask in masks:
                k=(g&mask).bit_count()
                h+=a[k];z+=dh[k]
            total+=y*(h*h-z)
            if step==order-2:continue
            k=g.bit_count()
            w[g]-=y*(h+k*minus+(len(bits)-k)*plus)
            up=y*plus;down=y*minus
            for bit in bits:w[g^bit]+=down if g&bit else up
        v=w
        deriv.append(total)
    return [Q(u,scale**j*factorial(j)) for j,u in enumerate(deriv)]

def kernel(k):
    # K^j(x,y) on x<=y is a polynomial sum a_ij*x^i*y^j.
    p={(1,0):Q(1)}
    for _ in range(k-1):
        z=defaultdict(Q)
        for (i,j),v in p.items():
            z[i+2,j]+=v/(i+2)-v/(i+1)
            z[1,i+j+1]+=v/(i+1)-v/(j+1)
            z[1,i]+=v/(j+1)
        p={e:v for e,v in z.items() if v}
    return sum(v/(i+j+1) for (i,j),v in p.items())

def c(n,mode):
    return 4*(Q(1,3 if mode=='A' else 3*(n-1))-Q(1,36*(n-1)))

def check():
    assert [kernel(k) for k in (3,4,5)]==[Q(1,15),Q(17,630),Q(31,2835)]
    for k in range(3,9):print('I',k,kernel(k))
    for n,split,order in [(6,(3,3),6),(7,(3,4),6),(8,(3,5),6),(8,(4,4),8)]:
        k=order//2
        for mode in 'AB':
            base=coefficients(rings(n),mode,order)
            target=coefficients(rings(*split),mode,order)
            factor=(-c(n,mode)/9)**k*kernel(k)
            diff=target[order]-base[order]
            assert base[:order]==target[:order] and diff==factor*split.count(k)
            print('graph',split,'minus',n,'mode',mode,'agree 0..',order-1,'difference at',order,diff)
            if order==8:
                print('single:',' '.join(map(str,base)))
                print('double:',' '.join(map(str,target)))
    print('Generator checks passed.')

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    check()
