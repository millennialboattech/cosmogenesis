"""Cross-check without importing either other program. Python 3.11+.
Run python -I verify.py path/to/matrix.csv. Use only stdlib.
"""
from math import comb
from itertools import product
from fractions import Fraction as F
import csv
import sys
from pathlib import Path

D = 6**9
bits = list(product((0, 1), repeat=9))


def incoming(plan, x):
    # Direct path probability for board configuration x from all +.
    i, w = 0, 1
    for b in plan:
        margin = 2*(sum(x[:i])+9-i-b) - (9-b)
        q = 5 if margin>0 else 1 if margin<0 else 3
        k = sum(x[i:i+b])
        w *= q**k * (6-q)**(b-k)
        i += b
    return w


def outgoing(plan, x):
    # Only the number of new positives and the unremoved suffix are needed.
    i, weights = 0, [1]
    for b in plan:
        v = [0]*(i+b+1)
        nold = sum(x[i+b:])
        for j, w in enumerate(weights):
            margin = 2*(nold+j) - (9-b)
            q = 5 if margin>0 else 1 if margin<0 else 3
            for k in range(b+1):
                v[j+k] += w*comb(b,k)*q**k*(6-q)**(b-k)
        i,weights = i+b,v
    assert i==9 and sum(weights)==D
    return sum(weights[5:])


def plans(x):
    return tuple(map(int,x.split('-')))


def check_table(path):
    with path.open(encoding='ascii',newline='') as f:
        rows = csv.reader(f)
        ps = [plans(x) for x in next(rows)[1:]]
        assert len(ps)==len(set(ps))==256
        assert all(sum(p)==9 and min(p)>0 for p in ps)
        by_plan = [[outgoing(p,x) for x in bits] for p in ps]
        winners, fixed = [], []
        for line, row in enumerate(rows):
            p = plans(row[0])
            assert p == ps[line] and len(row)==257
            first = [incoming(p,x) for x in bits]
            assert sum(first)==D
            for t,v,written in zip(ps,by_plan,row[1:]):
                a = sum(left*right for left,right in zip(first,v))
                assert int(written)==a
                winners.append((a,p,t))
                if p==t:fixed.append((a,p,t))
    assert len(winners)==65536 and len(fixed)==256
    for data in [winners,fixed]:
        data.sort(reverse=True)
        a,p,t=data[0]
        assert a>data[1][0]
        print(len(data),'plans, unique winner',p,t,F(a,D**2))


def check_pairs():
    # Aggregate the first 8 dice by the two positive counts a and b.
    # Distinct outcomes on an early board have probability 4/6.
    equal,exact,dist,sep = 0,0,0,0
    for a in range(9):
        for b in range(a+1):
            wt=comb(8,a)*comb(a,b)*4**(a-b)
            for d in range(1,7):
                last=lambda k: int(d<=(1 if k<4 else 3 if k==4 else 5))
                u,v=last(a),last(b)
                if (a+u>=5)==(b+v>=5):
                    equal+=wt
                    assert u==v
                    if a==b:exact+=wt
                    dist+=wt*(a-b)
                else:sep+=wt
    assert equal+sep==D
    alpha=F(sep,D)
    assert alpha==F(16879,17496)
    assert 1-F(exact,equal)==F(1843,1851)
    assert alpha*F(dist,9*equal)==F(92783863,291465864)
    assert alpha*F(2,9)==F(16879,78732)
    print('Matched first votes',equal,'identical states',exact,'total board differences',dist)
    print('Uniform teacher, resplit conditional on equal votes',alpha*F(dist,9*equal))
    # Signs for example 104 are in physical position order, left to right.
    a,b = tuple(map(int,'101110000')),tuple(map(int,'100010000'))
    assert sum(a)==4 and sum(b)==2
    for p,expected in [((8,1),0),((2,2,1,2,2),0),((1,)*9,F(21721,839808))]:
        assert F(outgoing(p,a)-outgoing(p,b),D)==expected
    print('Example 104 fixed plans confirmed.')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check_pairs()
    check_table(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('matrix.csv'))
