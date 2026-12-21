"""Additional integer check on six equal-degree lamps, Python 3.9+."""
from itertools import combinations
from fractions import Fraction
from math import factorial

def compare(mode):
    n=6
    edges=list(combinations(range(n),2))
    scale=4860       # 20, 3, 15, 243 divide this integer
    add=scale//20
    drop=scale//(3 if mode=="A" else 15)
    def encode(pairs):
        return sum(1<<edges.index(tuple(sorted(pair))) for pair in pairs)
    ring=encode([(0,1),(1,2),(2,3),(3,4),(4,5),(5,0)])
    two=encode([(0,1),(1,2),(2,0),(3,4),(4,5),(5,3)])
    def triangles(g):
        return sum((g & encode(combinations(t,2)))==encode(combinations(t,2)) for t in combinations(range(n),3))
    assert triangles(two)-triangles(ring)==2
    # Complements have degree three: compare triangular prism to K3,3.
    prism=((1<<len(edges))-1)^ring
    bipartite=((1<<len(edges))-1)^two
    assert triangles(prism)-triangles(bipartite)==2
    c=4*(Fraction(drop,scale)-Fraction(add,9*scale))
    masks=[sum(1<<k for k,e in enumerate(edges) if v in e) for v in range(n)]
    size=1<<len(edges)
    diag=[]
    for g in range(size):
        out=drop*bin(g).count('1')+add*bin((size-1)^g).count('1')
        kill=sum(scale//(3**bin(g&m).count('1')) for m in masks)
        diag.append(out+kill)
    v=[1]*size
    print('rule',mode,'(two triangles minus ring)')
    bits=[1<<j for j in range(len(edges))]
    for j in range(1,16):
        v=[sum((drop if g&b else add)*v[g^b] for b in bits)-val*v[g] for g,val in enumerate(diag)]
        diff=Fraction(v[two]-v[ring],scale**j)
        print('order',j,'derivative difference',diff)
        other=Fraction(v[prism]-v[bipartite],scale**j)
        if j<6:
            assert not diff and not other
        if j==6:
            for delta,degree in ((diff,2),(other,3)):
                expected=-Fraction(2,15)*(c/3**degree)**3
                print('degree',degree,'Taylor coefficient',delta/factorial(j))
                assert delta/factorial(j)==expected
            return j
if __name__=='__main__':
    for mode in ['A','B']:
        compare(mode)
