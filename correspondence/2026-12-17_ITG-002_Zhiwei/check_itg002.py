"""Exact finite checks for Zhiwei's reading of ITG-002 v0.1 (Python 3.9+).
No external files, dependencies, randomness or network. Infinite-time claims
in the accompanying note are proved separately.
"""
from fractions import Fraction as F
from itertools import product
from math import comb

X = tuple(range(8))
Z, O = F(0), F(1)
def bits(x):
    return bin(x).count('1')
def even(x):
    return bits(x) % 2 == 0
def law(r):
    return [(r if even(x) else 1-r)/4 for x in X]
def square(r):
    return r**2/(r**2+(1-r)**2)
def advance(p, K):
    return [sum(p[x]*K[x][y] for x in X) for y in X]

# For the parity family all retained fibers of equal dimension have
# the same normalizer. Count admissible blocks by Hamming distance.
def kernel(p, k):
    rows = []
    for x in X:
        w = []
        for y in X:
            h = bits(x ^ y)
            count = comb(3-h, k-h) if h <= k else 0
            w.append(count*p[y]**2)
        z = sum(w)
        rows.append([v/z for v in w])
    return rows

# A separate computation for arbitrary input, where the shortcut above
# need not hold. Aggregate old probability per fiber before resampling.
def direct(p, k):
    q = [Z]*8
    for mask in (a for a in X if bits(a) == 3-k):
        for key in {x & mask for x in X}:
            cells = [x for x in X if (x & mask) == key]
            z = sum(p[x]**2 for x in cells)
            if z == 0:
                continue
            mass = sum(p[x] for x in cells)/comb(3,k)
            for y in cells:
                q[y] += mass*p[y]**2/z
    return q

for i in range(101):
    r = F(i,100)
    p, s = law(r), square(r)
    a = r*(1-s)+(1-r)*s
    d2 = 4-2*(2*r-1)**2
    assert a == (d2-2)/(2*(6-d2))
    for k in (1,2):
        M = kernel(p,k)
        assert advance(p,M) == direct(p,k) == law(s)
        assert all(sum(row[y] for y in X if even(y)) == s for row in M)
        dist = [sum(p[x]*M[x][y] for x,y in product(X,repeat=2)
                    if bits(x ^ y) == h) for h in range(4)]
        expected = [1-a,a,Z,Z] if k == 1 else [(1-a)/2,a,(1-a)/2,Z]
        assert dist == expected
print("ITG-002: 101 grids x 2 kernels; parity and D=0,1,2,3 OK")
biased = [F(3,16) if x < 4 else F(1,16) for x in X]
assert [sum(direct(biased,k)[:4]) for k in (1,2)] == [F(4,5),F(17,20)]
print("off-family A=0: 4/5, 17/20")

# Prefix of the exceptional-bit sequence. Propagate all eight states,
# grouping histories by an integer whose low bit is the earliest frame.
def check_prefix(r, k, length):
    favored = r > F(1,2)
    rho = min(r,1-r)/max(r,1-r)
    p = law(r)
    m = {int(b):[p[x] if (even(x)!=favored)==b else Z for x in X]
         for b in (False,True)}
    for n in range(1,length):
        K = kernel(law(r),k)
        nxt = {}
        for key,v in m.items():
            q = advance(v,K)
            for b in (False,True):
                nxt[key + (int(b)<<n)] = [
                    q[x] if (even(x)!=favored)==b else Z for x in X]
        m = nxt
        r = square(r)
    for key,v in m.items():
        assert sum(v) == (1-rho)*rho**key/(1-rho**(2**length))

for start,k in product((F(2,3),F(1,3)),(1,2)):
    check_prefix(start,k,6)
print("6-frame prefixes: 2 starts x 2 kernels x 64 histories OK")

# T[x,y,z] for a fresh or a latched block selector. y is one step after x.
def triples(r,n,latched):
    u,v = F(1,n+1),F(1,n+2)
    w = ([[1-u,Z],[u-v,v]] if latched else
         [[(1-u)*(1-v),(1-u)*v],[u*(1-v),u*v]])
    p = law(r)
    a = [kernel(p,k) for k in (1,2)]
    b = [kernel(law(square(r)),k) for k in (1,2)]
    return {(x,y,z):p[x]*sum(w[i][j]*a[i][x][y]*b[j][y][z]
                            for i,j in product(range(2),repeat=2))
            for x,y,z in product(X,repeat=3)}

def twice(T):
    return sum(t for (x,y,z),t in T.items() if bits(x^y)==bits(y^z)==2)

r = F(2,3)
for n in range(6):
    A,B = (triples(r,n,latched) for latched in (False,True))
    assert sum(A.values()) == sum(B.values()) == 1
    for x,y in product(X,repeat=2):
        assert sum(A[x,y,z]-B[x,y,z] for z in X) == 0
        assert sum(A[z,x,y]-B[z,x,y] for z in X) == 0
    s = square(r)
    t = square(s)
    g = r*s*t+(1-r)*(1-s)*(1-t)
    assert twice(A) == g/(4*(n+1)*(n+2))
    assert twice(B) == g/(4*(n+2))
    print("n =",n,"both adjacent marginals equal; D=2 twice, ratio =",twice(B)/twice(A))
    if n == 1:
        print("fresh, latched:",twice(A),twice(B))
    r = s
