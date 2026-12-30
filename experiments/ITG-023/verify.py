"""Independent cross-check of ITG-023. Integers use bit 0 for the first seat."""
import json
from itertools import product
from collections import Counter
from pathlib import Path
D=json.loads(Path(__file__).with_name('theory.json').read_text())
bc=int.bit_count


def word(x,n):
    return format(x,'0%db'%n)[::-1]


def evolve(x,n,cut=False):
    # Write each site independently from the old state and explicit boundary fluxes.
    m=(1<<n)-1
    l=((x<<1)&m)|(0 if cut else x>>(n-1))
    r=(x>>1)|((1 if cut else (x&1))<<(n-1))
    return (l&~x)|(x&r)


def cycle(x,n):
    return ((x<<1)&((1<<n)-1))|(x>>(n-1))


def views(x,n):
    s=word(x,n)
    return {int(s[i-1]+s[i]+s[(i+1)%n],2) for i in range(n)}


def table(n,x,k):
    h=bc(x)
    z=x
    for _ in range(n-1):
        z=evolve(z,n,True)
        assert bc(z)==h
    assert z==(1<<n)-(1<<(n-h))
    # Change coordinate to one based at the marker. Check every threshold.
    for q in range(1,n+1):
        carried=z
        for _ in range(q-1):carried=cycle(carried,n)
        for j in range(n):
            assert (carried>>((j+n-1)%n))&1==int(h>=q)
            carried=cycle(carried,n)
    # Universal code in lab coordinates. Each seat sees a unique valid phase.
    deliveries=[[] for _ in range(n)]
    a=n-1
    for phase in range(n):
        if phase:z=cycle(z,n)
        for hop in range(n):
            if hop:
                z=cycle(z,n)
                a=(a+1)%n
            left=(z>>a)&1
            right=(z>>((a+1)%n))&1
            if phase==0 and left==right:
                deliveries[a].append(left*n)
            elif phase and right>left:
                deliveries[a].append(phase)
    assert deliveries==[[h] for _ in range(n)]
    assert bc(z)==h
    if n==9 and x in (29,17):
        pair=D['A' if x==29 else 'B']
        assert word(k,n)==pair['after']
        # Reconstruct the complete second query from the post-read state.
        for _ in range(8): k=evolve(k,n,True)
        for _ in range(3): k=cycle(k,n)
        replay=[]
        for i in range(n):
            seat=(n-1+i)%n
            replay.append([seat,(k>>seat)&1,word(k,n)])
            k=cycle(k,n)
        assert replay==pair['second'] and replay[-1][2]==pair['final']


assert evolve(int('001100000'[::-1],2),9)==evolve(int('010100000'[::-1],2),9)==int('001010000'[::-1],2)

for ring in D['rings']:
    n=ring['n']; m=n//2; mask=(1<<n)-1; X=range(mask+1)
    # Derive the conservative rule set from coefficient equations.
    R=[]
    for r in range(256):
        z,a,b,c,d,e,f,u=[(r>>i)&1 for i in range(8)]
        if z==0 and u==1 and a+b+d==1 and c+e+f==2 and a+c+f+d==2:
            R.append(r)
    assert R==ring['rules']
    # Saturated low/high witnesses. Translation invariance checked on their orbits.
    seen=Counter()
    for x in X:
        h=bc(x); y=x; touched=0
        l0=False
        for tick in range(n+m-2):
            assert bc(y)==h
            if tick>=m-1:
                same=~(y^cycle(y,n))&mask
                active=same|(same>>1)|((same&1)<<(n-1))
                assert (active&y)==(active if h>m else 0)
                touched |= active
                if touched==mask and not l0:
                    l0=True;seen[tick]+=1
            if tick<n+m-3:y=evolve(y,n)
        assert touched==mask
        table(n,x,y)
    assert {str(t):c for t,c in seen.items()}==ring['first_full_coverage']
    assert all(views((1<<(2*i))//3,n) <= views(5,n) for i in range(m+1))
    # A distinct check: pairwise containment constraints on ANY shift-only witnesses.
    constraints=set()
    stable={}
    for x in X:
        right=cycle(x,n)
        if (x&right)==0 or (x|right)==mask:
            stable.setdefault(bc(x),set()).add(frozenset(views(x,n)))
    for h,j in product(stable,repeat=2):
        if any(a<=b for a in stable[h] for b in stable[j]):constraints.add((h,j))
    possible=sorted(word(q,n+1) for q in range(1<<(n+1))
                    if all(((q>>i)^(q>>j))&1==0 for i,j in constraints))
    assert possible==ring['plain']['maximal_candidates']
    print(n,'seats:',2**n,'inputs passed. Worst latency',max(seen),'. Possible unmarked tables:',len(possible))

# Nine seats, exhaustive test of all short update prefixes (mirrored, shifted or idle).
def main9():
    n=9
    def images(x):
        return [x,cycle(x,9),(x>>1)|((x&1)<<8),evolve(x,n),511-evolve(511-x,n)]
    G=[images(x) for x in range(512)]
    v=[views(x,9) for x in range(512)]
    for t in range(3):
        for chain in product(range(5),repeat=t):
            S=[set(),set()]
            for x in range(512):
                y=x
                for r in chain:y=G[y][r]
                S[int(bc(x)>=5)] |= v[y]
            assert {1,2,3,4,5,6}<=(S[0]&S[1])
    print('All 31 prefixes before t=3 exhibit local ambiguity on the near-alternating pair.')
main9()
