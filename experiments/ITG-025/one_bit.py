"""Derive an explicit contradiction for an 11-frame, one-bit decision.
No search library. Regenerate a short certificate for verify.py to check independently.
Run with python3 -B one_bit.py from this directory."""
import json
from observer import hist,q,stable

# Only these 31 out of 152 stable inputs are needed.
SUBSET="""000100001 001000001 111101110 111110110 000100101 000101001
010010010 010100001 011101101 011110101 100100010 101000010
101101101 101101110 101110101 101110110 110101110 110110110
111101010 001010101 010010101 010100101 010101001 010101010
010101101 010110101 100101010 101010101 101010110 101101010 110101010""".split()


def indices(b):
    return [i for i in range(b.bit_length()) if b>>i & 1]


class Contradiction(Exception):pass


def prove():
    seq=[hist(s,11) for s in SUBSET]
    assert all(stable(s) for s in SUBSET)
    ix={}
    def bit(p):
        if not p:return 0
        return 1<<ix.setdefault(p,len(ix)+1)
    x=[[bit(h[:j]) for j in range(12)] for h in seq]
    basis={}
    steps=[]
    def reduce(v):
        tr=0
        while v>1:
            key=v.bit_length()-1
            if key not in basis:break
            a,b=basis[key]
            v^=a
            tr^=b
        return v,tr
    def append(row,record):
        a,b=reduce(row)
        if a==0:return False
        steps.append(record)
        b ^= 1<<(len(steps)-1)
        if a==1:
            steps.append(['contradiction',indices(b)])
            raise Contradiction(steps)
        basis[a.bit_length()-1]=a,b
        return True
    for i,s in enumerate(SUBSET):
        append(x[i][-1]^int(q(s)==1),['goal',i])
    groups=[]
    for t in reversed(range(11)):
        for v in sorted(set(h[t] for h in seq)):
            g=[i for i,h in enumerate(seq) if h[t]==v]
            if len(g)>1:groups.append((t,g))
    while True:
        n=len(basis)
        for t,g in groups:
            for idx,a in enumerate(g):
                for b in g[:idx]:
                    dx=x[a][t]^x[b][t]
                    dy=x[a][t+1]^x[b][t+1]
                    vx,tx=reduce(dx)
                    vy,ty=reduce(dy)
                    if vx==0 and vy!=0:
                        append(dy,['same',t,a,b,indices(tx)])
                    elif vy==1:
                        # Distinct outputs force this local bit map to be a permutation.
                        for i in g[1:]:
                            row=x[g[0]][t]^x[g[0]][t+1]^x[i][t]^x[i][t+1]
                            append(row,['permutation',t,a,b,g[0],i,indices(ty)])
                    elif vx==1 and vy==0:
                        # Opposite inputs with the same output force a constant.
                        for i in g[1:]:
                            row=x[g[0]][t+1]^x[i][t+1]
                            append(row,['constant',t,a,b,g[0],i,indices(tx),indices(ty)])
        if len(basis)==n:raise AssertionError('inconclusive')


if __name__=='__main__':
    try:prove()
    except Contradiction as done:
        steps=done.args[0]
        print(json.dumps(dict(worlds=SUBSET,steps=steps),separators=(',',':')))

