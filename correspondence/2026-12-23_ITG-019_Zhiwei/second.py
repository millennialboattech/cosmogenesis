"""Two full refits in ITG-019 with a fixed order of nine positions.
Python 3.11+, standard library. Run -I second.py [--matrix] to reproduce.
"""
import sys
import csv
from fractions import Fraction as F
from functools import cache
from math import comb

N = 9
D = 6**N
STATES = range(1 << N)
START = [0]*len(STATES)
START[-1] = 1
WIN = [int(x.bit_count()*2 > N) for x in STATES]
QUICK = (8, 1)
SINGLE = (1,)*N


def plans(n):
    if n == 0:
        yield ()
    for b in range(1, n+1):
        for rest in plans(n-b):
            yield (b,)+rest


def blocks(plan):
    i = 0
    for b in plan:
        yield i, b
        i += b
    assert i == N


@cache
def classes(i, b):
    # For each surviving configuration, collect all completions of this batch.
    # Probability weights are integers scaled by 6**b.
    mask = ((1 << b)-1) << i
    out = []
    for fixed in STATES:
        if fixed & mask:
            continue
        d = 2*fixed.bit_count()-(N-b)
        q = 5 if d > 0 else 1 if d < 0 else 3
        group = tuple(fixed | (z << i) for z in range(1 << b))
        weights = tuple(q**z.bit_count()*(6-q)**(b-z.bit_count()) for z in range(1 << b))
        assert sum(weights) == 6**b
        out.append((group, weights))
    return out


def forward(law, plan):
    for i, b in blocks(plan):
        y = [0]*len(STATES)
        for group, weights in classes(i, b):
            v = sum(law[z] for z in group)
            if v:
                for z, w in zip(group, weights):
                    y[z] = v*w
        law = y
    return law


def backward(plan):
    cost = WIN
    for i, b in reversed(list(blocks(plan))):
        y = [0]*len(STATES)
        for group, weights in classes(i, b):
            v = sum(cost[z]*w for z, w in zip(group, weights))
            for z in group:
                y[z] = v
        cost = y
    assert all(cost[z]+cost[511-z] == D for z in STATES)
    return cost


def dot(x, y):
    return sum(a*b for a, b in zip(x, y))


def label(plan):
    return '-'.join(map(str, plan))


def pct(n, d):
    return '%.8f' % (100*n/d)


def main():
    p = list(plans(N))
    assert len(p) == len(set(p)) == 256
    laws = {s: forward(START, s) for s in p}
    vals = {s: backward(s) for s in p}
    first = {s: dot(laws[s], WIN) for s in p}
    assert all(sum(laws[s]) == D and first[s] == vals[s][-1] for s in p)
    assert F(first[QUICK], D) == F(34375, 34992)
    assert F(first[SINGLE], D) == F(205531, 209952)
    score = {(s, t): dot(laws[s], vals[t]) for s in p for t in p}
    # Check all repeated plans by applying the forward map twice, too.
    for s in p:
        assert score[s,s] == dot(forward(laws[s], s), WIN)
        assert score[s,(9,)] == score[(9,),s] == D*D//2
    alpha = F(16879,17496)
    assert F(score[QUICK,QUICK], D**2) == (1+alpha*alpha*F(2,3))/2
    if '--matrix' in sys.argv:
        w = csv.writer(sys.stdout, lineterminator='\n')
        w.writerow(['first/second']+[label(s) for s in p])
        for s in p:
            w.writerow([label(s)]+[score[s,t] for t in p])
        return
    print('All cells are integers divided by', D**2, 'for probabilities.')
    def report(title, keys):
        top = max(score[x] for x in keys)
        hits = [x for x in keys if score[x] == top]
        print(title, 'best', F(top,D**2), pct(top,D**2), 'ties', len(hits))
        for s,t in hits:
            print(' ', label(s),'then',label(t))
        return hits[0]
    print('One round:', [label(s) for s in p if first[s] == max(first.values())])
    best = report('Two rounds',list(score))
    same = report('Same plan',[(s,s) for s in p])
    given = report('8-1 first',[(QUICK,t) for t in p])
    report('8-1 last',[(s,QUICK) for s in p])
    print('First, second, P(first vote = H) %, P(second vote = H) %, exact')
    rows = [(QUICK,t) for t in [QUICK,(4,5),(2,2,2,2,1),SINGLE]] + [given,same,best,(SINGLE,SINGLE)]
    for s, t in dict.fromkeys(rows):
        print(label(s),label(t),pct(first[s],D),pct(score[s,t],D**2),F(score[s,t],D**2))
    print('Independent of any next-round choice, P(board i = H) %')
    for s in dict.fromkeys([QUICK,SINGLE,best[0],same[0]]):
        print(label(s),*(pct(sum(laws[s][x] for x in STATES if x & (1<<i)),D) for i in range(N)))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main()
