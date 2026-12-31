"""Window histograms for the 62 odd slots from 3 to 125. Python 3.9+.
The finite prime list defines the example. All reconstruction is on binary words.
"""
from collections import Counter

LIT = (3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,
       89,97,101,103,107,109,113)
TRUTH = ''.join(str(int(i in LIT)) for i in range(3, 126, 2))
DECOY = '11101101101101001100101100101101001010001011001101001001000000'

def hist(s, k):
    return Counter(s[i:i+k] for i in range(len(s)-k+1))

def mirrors(s):
    return sum(a == b == '1' for a,b in zip(s[:len(s)//2], reversed(s)))

def extend_left_to_right(s, k):
    # Use the whole multispectrum through k. Recover the first k-1 bits
    # by subtracting all length-(k-1) suffixes of the length-k windows.
    stock = hist(s,k)
    first = hist(s,k-1)
    for w,n in stock.items():
        first[w[1:]] -= n
    start, = list(first.elements())
    def extend(x):
        if len(x) == len(s):
            assert not any(stock.values())
            yield x
            return
        for b in '01':
            piece = x[-(k-1):] + b
            if stock[piece]:
                stock[piece] -= 1
                yield from extend(x+b)
                stock[piece] += 1
    yield from extend(start)

def from_both_ends(s,k):
    # Independent search, using ONLY the k-window histogram. The outgoing
    # minus incoming imbalance fixes the ends in this example. Build the
    # two halves at once, disallowing a mirrored pair of ones.
    stock = hist(s,k)
    bal = Counter()
    for w,n in stock.items():
        bal[w[:-1]] += n
        bal[w[1:]] -= n
    if any(bal.values()):
        starts = [x for x in bal if bal[x] == 1]
        ends = [x for x in bal if bal[x] == -1]
        assert len(starts) == len(ends) == 1
        boundaries = [(starts[0],ends[0])]
    else:
        boundaries = [(x,x) for x in bal]
    def complete(left,right):
        if len(left)+len(right)==len(s):
            # The middle k-1 windows have not yet been billed.
            # +stock strips zero counts: Python < 3.10 Counter.__eq__ treats
            # zero-count keys as distinct from absent ones (3.10+ treats missing as 0).
            if hist(left[-(k-1):]+right[:k-1],k) == +stock:
                return left+right
            return None
        for a,b in ('10','01','00'):
            u,v = left[-(k-1):]+a, b+right[:k-1]
            if stock[u] < 1 or stock[v] < 1 + (u==v):
                continue
            stock[u] -= 1
            stock[v] -= 1
            r = complete(left+a,b+right)
            stock[u] += 1
            stock[v] += 1
            if r is not None:
                return r
        return None
    for x,y in boundaries:
        if mirrors(x+y) == 0:
            z = complete(x,y)
            if z is not None:
                return z
    return None

def main():
    assert len(TRUTH)==len(DECOY)==62
    assert all(hist(TRUTH,j)==hist(DECOY,j) for j in range(1,6))
    assert hist(TRUTH,6)!=hist(DECOY,6)
    assert mirrors(TRUTH)==3 and mirrors(DECOY)==0
    print('N=128, odd slots 3..125, length 62')
    print('truth',TRUTH)
    print('decoy',DECOY)
    print('true unordered pairs',[(p,128-p) for p in LIT if p<=64 and 128-p in LIT])
    print('same histograms k=1..5, mirrors:',mirrors(TRUTH),mirrors(DECOY))
    for k in (5,6):
        witness=from_both_ends(TRUTH,k)
        assert (witness is None)==(k==6)
        if witness is not None:
            assert hist(TRUTH,k)==hist(witness,k) and mirrors(witness)==0
        print('no-pair word using only k-window counts',k,witness is not None)
    for k in (6,7,8,9):
        counts=Counter()
        best=None
        for w in extend_left_to_right(TRUTH,k):
            r=mirrors(w)
            counts[r]+=1
            if best is None or r<mirrors(best):
                best=w
        assert all(hist(best,j)==hist(TRUTH,j) for j in range(1,k+1))
        print('through',k,'words',sum(counts.values()),'min',min(counts),
              'max',max(counts),'minimizers',counts[min(counts)])
        if k==6:
            assert sum(counts.values())==24720 and min(counts)==1 and counts[1]==2
            print('six-window minimizer',best)
    for k in range(1,33):
        a = '0'*k+'1'+'0'*(2*k)+'1'+'0'*k
        b = '0'*k+'1'+'0'*(2*k-1)+'1'+'0'*(k+1)
        assert len(a)==len(b)==4*k+2
        assert all(hist(a,j)==hist(b,j) for j in range(1,k+1))
        assert (mirrors(a),mirrors(b)) == (1,0)
    print('arbitrary word construction k=1..32 checked')

if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    main()
