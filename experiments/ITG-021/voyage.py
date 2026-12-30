"""ITG-021. Integer counting on a completely renewed nine-person circle.
The vote/mark is an observer's passive tracer, inaccessible to the protocol.
Python 3.10+ with the standard library. Decimal export is rounded.
"""
from collections import Counter
from fractions import Fraction
from math import comb, lcm
import json

N = 9
M = 1 << N
MASK = M-1
S = range(M)
J = range(N+1)
Q = [(k,h,z) for k in J for h in J
     for z in range(max(0,k+h-N),min(k,h)+1)]
ix = {q:i for i,q in enumerate(Q)}
SIZE = [comb(N,k)*comb(k,z)*comb(N-k,h-z) for k,h,z in Q]
UNIT = lcm(*SIZE)*256
RATES = [(0,1),(1,1000),(1,100),(1,20),(1,10),(1,4),(1,2)]
T = 128

def rotations(x):
    return ((x>>1) | ((x&1)<<(N-1)), ((x<<1)&MASK) | (x>>(N-1)))

def alternatives(c):
    # A contested receiver has two senders. Both independently redraw.
    f = [(i+(1 if (c>>i)&1 else -1)) % N for i in range(N)]
    bits = sum(1<<i for i,j in enumerate(f) if f.count(j)==2)
    assert bits.bit_count() == 2*(N-len(set(f)))
    v = bits
    while True:
        yield c ^ v, 256 >> bits.bit_count()
        if v == 0:
            return
        v = (v-1)&bits

def council():
    # Each labelled pair of bit strings (c,x) with a given (k,h,z)
    # is equally likely under the uniform seating permutation.
    rows = [Counter() for _ in Q]
    for c in S:
        k = c.bit_count()
        moves = [(d,d.bit_count(),w) for d,w in alternatives(c)]
        for x in S:
            row = rows[ix[k,x.bit_count(),(c&x).bit_count()]]
            right,left = rotations(x)
            for d,k2,w in moves:
                z2 = (right&d).bit_count()
                h2 = z2 + (left&(MASK^d)).bit_count()
                row[ix[k2,h2,z2]] += w
    for i,row in enumerate(rows):
        assert sum(row.values()) == 256*SIZE[i]
    return [tuple((j,w*(UNIT//(256*SIZE[i]))) for j,w in row.items())
            for i,row in enumerate(rows)]

def flip(n,plus,a,b):
    # Number of plus signs after independent flips of probability a/b.
    t = Counter()
    for u in range(plus+1):
        for v in range(n-plus+1):
            t[plus-u+v] += (comb(plus,u)*comb(n-plus,v)
                            *a**(u+v)*(b-a)**(n-u-v))
    return [(j,w) for j,w in t.items() if w]

def remap(a,b):
    rows = []
    for k,h,z in Q:
        r = [(ix[u+v,h,u],s*t) for u,s in flip(h,z,a,b)
             for v,t in flip(N-h,k-z,a,b)]
        assert sum(w for _,w in r) == b**N
        rows.append(r)
    return rows

def act(A,v):
    out = []
    for row in A:
        s = 0
        for j,w in row:
            s += w*v[j]
        out.append(s)
    return out

def small_chain(P,R,a,b):
    # Choice count alone evolves autonomously, independent of every marker.
    orders = []
    for k in J:
        ctr = Counter()
        for r,u in R[ix[k,0,0]]:
            for j,w in P[r]:
                ctr[Q[j][0]] += w*u
        orders.append([ctr[j] for j in J])
    d = UNIT*b**N
    assert all(sum(row)==d for row in orders)
    assert all(row == orders[N-i][::-1] for i,row in enumerate(orders))
    # Verify conditional expectation identity under every incoming sign count.
    for k,row in enumerate(orders):
        val = sum(j*(N-j)*w for j,w in enumerate(row))
        assert 16*val*b*b == 15*d*((b-2*a)**2*k*(N-k)+N*(N-1)*a*(b-a))
    return orders,d

def scenario(P,a,b,stop):
    R = remap(a,b)
    W,D = small_chain(P,R,a,b)
    q = W[0][0]+W[0][-1]
    # A common random reversal can be dropped after averaging over mirror
    # seatings. The two terminal payoffs depend only on mark count.
    win = [int(h>N//2) for k,h,z in Q]
    any1 = [int(h>0) for k,h,z in Q]
    start = [[(i,SIZE[i]//comb(N,r)) for i,(_,h,_) in enumerate(Q) if h==r] for r in J]
    assert all(sum(w for i,w in row)==M for row in start)
    counts = [comb(N,j) for j in J]
    denom = intact = M
    out = []
    for t in range(stop+1):
        full = counts[0]+counts[-1]
        if t == 1:
            intact = full
        elif t>1:
            intact *= q
        assert sum(counts)==denom and intact<=denom
        if t<=T or t==stop:
            for i,(k,h,z) in enumerate(Q):
                assert win[i]==win[ix[N-k,h,h-z]]
                assert any1[i]==any1[ix[N-k,h,h-z]]
            H = act(start,win)
            V = act(start,any1)
            A=F=C=0
            for r in J:
                assert H[r]+H[N-r]==denom and H[r]<=V[r]<=denom
                mass = comb(N,r)*4**r
                A += mass*H[r]
                F += mass*(H[r] if r>N//2 else denom-H[r])
                C += mass*(2*denom-V[r]-V[N-r])
            spread = sum(k*(N-k)*counts[k] for k in J)
            out.append(dict(g=t,sources=N*V[1]/denom, accuracy=A/(denom*5**N),
                            fidelity=F/(denom*5**N),unanimity=C/(denom*5**N),
                            matched=full/denom if t else None,intact=intact/denom,
                            split104=(H[4]-H[2])/denom, spread=spread/denom,
                            lone=H[1]/denom,survives=V[1]/denom))
        if t==stop:
            break
        counts = [sum(u*v for u,v in zip(counts,row)) for row in zip(*W)]
        win, any1 = act(P,win),act(P,any1)
        if a:
            win,any1 = act(R,win),act(R,any1)
        denom *= D
    assert out[1]['accuracy']==0.95664803 and out[1]['sources']==7.171875
    return dict(a=a,b=b,stay_matched=str(Fraction(q,D)),rows=out,
                final_mismatch=(denom-full)/denom)

def main():
    P = council()
    worlds = [scenario(P,a,b,320 if not a else T) for a,b in RATES]
    print(json.dumps(dict(n=N,states=len(Q),unit=UNIT,worlds=worlds),
                     ensure_ascii=False,indent=1))

if __name__=='__main__':
    main()
