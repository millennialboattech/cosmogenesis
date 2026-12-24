"""ITG-019, LingYi. Python 3.10+, standard library. Run with assertions on.
Read #104 and the archived two-round matrix. No external imports or writes.
"""
from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import product
from math import comb
from pathlib import Path
import csv
import json
import sys

HERE = Path(__file__).resolve().parent
D = 6**9
QUICK = (8, 1)
RESCUE = (1, 1, 6, 1)
KEEP = (2, 2, 1, 2, 2)
ONE = (1,) * 9

def plans(n):
    if n == 0:
        yield ()
    for size in range(1, n+1):
        for tail in plans(n-size):
            yield (size,) + tail

def name(p):
    return '-'.join(map(str, p))

def cutoff(score):
    return 5 if score > 0 else 1 if score < 0 else 3

def replay(start, plan, dice):
    board = list(start)
    i = 0
    for b in plan:
        t = cutoff(sum(board[:i]) + sum(board[i+b:]))
        board[i:i+b] = [1 if x < t else -1 for x in dice[i:i+b]]
        i += b
        yield tuple(board)

def show(x):
    return ''.join('+' if v > 0 else '-' for v in x)

def case():
    e = json.loads((HERE.parents[1]/'experiments/ITG-019/results.json').read_text())['examples'][103]
    assert e['z'][0] == e['h'] == 1 and sum(e['z'][1:]) == 0
    assert e['dice'] == [0,5,2,4,0,5,5,5,5]
    x, y = (list(replay((h,)*9, QUICK, e['dice']))[-1] for h in (1,-1))
    assert (show(x), show(y)) == ('+-+++----', '+---+----')
    return x, y

# Each batch shares a threshold within a ship, but has fresh per-board dice.
# The pair shares each die. With x >= y, the only possible board pairs
# are (++), (+-), (--). Keep counts of new positives on each ship.
def paired(x, y, plan):
    states = {(0, 0): 1}
    i = 0
    for b in plan:
        out = Counter()
        for (u, v), w in states.items():
            a = cutoff(2*u-i + sum(x[i+b:]))
            c = cutoff(2*v-i + sum(y[i+b:]))
            assert a >= c
            for r in range(b+1):                    # both positive
                for s in range(b-r+1):              # only x positive
                    mult = comb(b,r)*comb(b-r,s)*c**r*(a-c)**s*(6-a)**(b-r-s)
                    if mult:
                        out[u+r+s,v+r] += w*mult
        i += b
        states = out
        assert sum(states.values()) == 6**i
    return sum(w for (u,v),w in states.items() if u >= 5 > v)

# A separate single-ship recursion. The old suffix and number of new
# positives suffice. Its two marginal probabilities must differ by paired/D.
@cache
def win(old, p, u=0):
    if not p:
        return int(u >= 5)
    b, tail = p[0], old[p[0]:]
    t = cutoff(2*u - (9-len(old)) + sum(tail))
    return sum(comb(b,k)*t**k*(6-t)**(b-k)*win(tail,p[1:],u+k)
               for k in range(b+1))

# Starting all positive, multiply the conditional weights of one target board.
def mass(target, plan):
    i, w = 0, 1
    for b in plan:
        t = cutoff(sum(target[:i])+9-i-b)
        k = target[i:i+b].count(1)
        w *= t**k*(6-t)**(b-k)
        i += b
    return w

def matrix_check(ps):
    path = HERE.parent/'2026-12-23_ITG-019_Zhiwei/matrix.csv'
    labels = [name(p) for p in ps]
    targets = list(product((-1,1), repeat=9))
    cols = [[win(t,p) for t in targets] for p in ps]
    best, ties = 0, []
    with path.open(newline='', encoding='utf-8') as f:
        reader = csv.reader(f)
        assert next(reader) == ['first/second'] + labels
        for p in ps:
            row = next(reader)
            assert row[0] == name(p) and len(row) == 257
            weights = [mass(t,p) for t in targets]
            assert sum(weights) == D
            for q, col, expected in zip(ps, cols, row[1:]):
                n = sum(a*b for a,b in zip(weights,col))
                assert n == int(expected), (p,q)
                if n > best:
                    best, ties = n, []
                if n == best:
                    ties.append((p,q))
        assert next(reader, None) is None
    assert ties == [(QUICK,KEEP)]
    return best

def main():
    x, y = case()
    ps = list(plans(9))
    assert len(set(ps)) == len(ps) == 256
    a = {p:paired(x,y,p) for p in ps}
    for p in ps:
        assert a[p] == win(x,p) - win(y,p)
        assert (a[p] > 0) == (p[:2] in [(1,1),(2,1)])
    assert [p for p in ps if a[p] == max(a.values())] == [RESCUE]
    assert a[RESCUE] == 537378
    assert a[QUICK] == a[KEEP] == 0
    if sys.argv[1:] == ['--csv']:
        w = csv.writer(sys.stdout,lineterminator='\n')
        w.writerow(['second_plan','plus_wins','minus_wins','different_votes','denominator'])
        for p in sorted(ps,key=lambda p:(-a[p],p)):
            w.writerow([name(p),win(x,p),win(y,p),a[p],D])
        return
    assert not sys.argv[1:]
    print('record 104 after 8-1:',show(x),show(y))
    for prefix in ((1,1),(2,1)):
        print('reopening plans starting',name(prefix),sum(p[:2]==prefix and a[p]>0 for p in ps))
    print('zero:',sum(v==0 for v in a.values()),'of',len(ps))
    for p in (QUICK,KEEP,ONE,RESCUE):
        print(name(p),a[p],'/',D,Fraction(a[p],D),f'{100*a[p]/D:.6f}%')
    alpha = Fraction(paired((1,)*9,(-1,)*9,QUICK),D)
    print('random survivor (different protocol):',alpha*Fraction(2,9))
    dice = (0,)+(1,)*8
    print('illustrative dice (0 to 5):',*dice)
    for k,(s,t) in enumerate(zip(replay(x,RESCUE,dice),replay(y,RESCUE,dice)),1):
        print('batch',k,show(s),show(t))
    assert sum(s) > 0 > sum(t)
    best = matrix_check(ps)
    print('65,536 matrix entries match. Unique best:',name(QUICK),'then',name(KEEP),
          Fraction(best,D**2),f'{100*best/D**2:.6f}%')

if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O so checks are enabled.')
    main()
