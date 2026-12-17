"""Exact checks for Zhiwei's reply. Python 3.10+, standard library only.
Generate schedules forward from time zero, keeping the actual machine state.
No history is supplied to step() except for the state and the external time.
"""
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from math import isqrt

one = F(1)
def q(t):
    return one / (t + 1)

def block(j, d):
    return d*j*j, d*(j+1)*(j+1)-d

def survival(j, d):
    a,b = block(j,d)
    return F(b-a+1,b+1)

def coin(p, yes, no):
    assert 0 <= p <= 1
    return [(w,h,z) for w,(h,z) in ((p,yes),(1-p,no)) if w]

def step(kind,d,t,z):
    if kind == 'fresh':
        return coin(q(t),(1,0),(0,0))
    if kind == 'wheel':
        # Low bit is next on duty; rebuild by shifting.
        p = q(t) if t < d else (z & 1)*q(t)/q(t-d)
        return coin(p,(1,(z>>1)+(1<<(d-1))),(0,z>>1))
    if kind == 'age':
        # z = trailing zero count, capped at d.
        if t < d or z < d-1:
            p = q(t)
        elif z == d-1:
            p = q(t)/q(t-d)
        else:
            p = F(0)
        return coin(p,(1,0),(0,min(z+1,d)))
    assert kind == 'blocks' and d >= 2
    # 0 retired, 1 alive waiting for first one, 2 alive after first one.
    j = isqrt(t//d)
    a,b = block(j,d)
    if t > b:
        return coin(q(t),(1,z),(0,z))
    if not z:
        return [(one,0,0)]
    p = q(t) / (1-F(t,b+1)) if z==1 else q(t)
    out = coin(p,(1,2),(0,z))
    if t < b:
        return out
    u = survival(j+1,d)/survival(j,d)
    assert 0 < u < 1
    assert all(v==2 for w,h,v in out)
    return [(w*prob,h,r) for w,h,v in out for prob,r in [(u,1),(1-u,0)]]

def windows(kind,d,length,count):
    # At t: law of (machine state before update, recent output bits).
    law = {(int(kind=='blocks'),0):one}
    mask = (1<<length)-1
    for t in range(count+length-1):
        nxt = defaultdict(F)
        cache = {z:step(kind,d,t,z) for z,_ in law}
        for (z,bits),mass in law.items():
            for w,h,v in cache[z]:
                nxt[v,((bits<<1)+h)&mask] += mass*w
        law = nxt
        if t+1 >= length:
            p = [F(0)]*(mask+1)
            for (z,bits),mass in law.items():
                p[bits] += mass
            assert sum(p)==1
            yield p

def rank(matrix):
    a = [row.copy() for row in matrix]
    n = len(a)
    r = 0
    for j in range(n):
        pivot = next((k for k in range(r,n) if a[k][j]),None)
        if pivot is None:
            continue
        a[r],a[pivot] = a[pivot],a[r]
        for i in range(r+1,n):
            if a[i][j]:
                factor = a[i][j]/a[r][j]
                for k in range(j,n):
                    a[i][k] -= factor*a[r][k]
        r += 1
    return r

def two_ones(i,j,d):
    """Probability both specified gates fire, from time 0; no large table."""
    law={1:one}
    for t in range(j+1):
        nxt=defaultdict(F)
        for z,mass in law.items():
            for w,h,v in step('blocks',d,t,z):
                if h or t not in (i,j):
                    nxt[v] += mass*w
        law=nxt
    return sum(law.values())

def block_cut(d):
    # Inside main block 2, use events straddling both surrounding gaps.
    i,j = block(1,d)[1],block(2,d)[0]
    k,l = j+1,block(3,d)[0]
    B = [[one,q(k),q(l)]]
    for t in (i,j):
        B.append([q(t),two_ones(t,k,d),two_ones(t,l,d)])
    assert B[2][1] == q(j)*q(k)
    assert rank(B)==3

def test():
    # Original letter. Compare joint probabilities without importing its code.
    r = lambda i: 1 - F(1,1+2**(2**i))
    same = lambda i:r(i)*r(i+1)+(1-r(i))*(1-r(i+1))
    for d in (1,2,3):
        g = (r(1)*r(2)*r(3)+(1-r(1))*(1-r(2))*(1-r(3))
             if d==1 else same(1)*same(1+d))
        fresh, wheel = q(1)*q(1+d)*g/4, q(1+d)*g/4
        print('L =',d+1,'n = 1, two doubles:',fresh,wheel)
    for d in range(1,8):
        count = 25*d+1
        fresh = list(windows('fresh',d,d+1,count))
        for kind in ('wheel','age','blocks'):
            if d==1 and kind=='blocks':
                continue
            detected = []
            for n,p in enumerate(windows(kind,d,d+1,count)):
                a = fresh[n]
                # Remove the last gate, keep the first d.
                assert [x+y for x,y in zip(p[::2],p[1::2])] == [
                    x+y for x,y in zip(a[::2],a[1::2])]
                ratio = sum(p[(1<<d)+1::2]) / sum(a[(1<<d)+1::2])
                if kind=='wheel':
                    expected = n+1
                elif kind=='age':
                    expected = 1+F(n*(n+1),n+d)
                else:
                    j = isqrt(n//d)
                    expected = 1/survival(j,d) if n==block(j,d)[1] else 1
                assert ratio==expected
                assert (p != a)==(ratio!=1)
                if ratio!=1:
                    detected.append(n)
            assert detected[0]==(3*d if kind=='blocks' else 1)
            if kind == 'blocks':
                block_cut(d)
                print('d',d,kind,'augmented moment rank inside main block 2 = 3')
            elif d<=5:
                cut = 1
                p = list(windows(kind,d,2*d,cut+1))[-1]
                width = 1<<d
                J = [p[i:i+width] for i in range(0,len(p),width)]
                rk = rank(J)
                assert rk==(width if kind=='wheel' else d+1)
                print('d',d,kind,'rank at start',cut,'=',rk)
        print('d',d,'windows from 0 to',count-1,'exact checks passed')
    print('All finite checks passed.')

if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions enabled')
    test()
