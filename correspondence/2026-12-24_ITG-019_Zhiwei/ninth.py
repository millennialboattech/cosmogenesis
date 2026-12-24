"""ITG-019, one write, two queries. Exact paired counts, Python 3.11+.
No command-line path arguments. Read two files from the repository only.
"""
import csv
import json
from collections import Counter
from fractions import Fraction
from itertools import product
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent
D = 6**9


def first(draws, positive):
    a = tuple(u < (5 if positive else 1) for u in draws[:8])
    q = 1 if sum(a) < 4 else 5 if sum(a) > 4 else 3
    return a + (draws[8] < q,)


def vote(x):
    assert len(x) % 2
    return 2*sum(x) > len(x)


def prepare(x, all_nine):
    y = vote(x)
    out = (y,)*9 if all_nine else x[:8]+(y,)
    assert vote(out) == y
    return out


def teacher(saved, omit=None):
    if omit is None:
        return saved[8]
    assert 0 <= omit < 8
    return vote(saved[:omit]+saved[omit+1:8])


def twins():
    # Compress first eight paired dice to ++,+-,-- with multiplicities 1,4,1.
    weights = Counter()
    for u in product((0, 1, 5), repeat=8):
        w = 4**u.count(1)
        for v in range(6):
            d = u+(v,)
            weights[first(d, True), first(d, False)] += w
    assert sum(weights.values()) == D
    return weights


def ways(x, plan):
    # Independent check of LingYi's plans. Marginal count only.
    # After i replacements, k new positives and the old suffix suffice.
    dp = Counter({0: 1})
    i = 0
    for b in plan:
        i += b
        nxt = Counter()
        for k, w in dp.items():
            margin = 2*(k+sum(x[i:]))-(9-b)
            q = 5 if margin > 0 else 1 if margin < 0 else 3
            for r in range(b+1):
                nxt[k+r] += w * comb(b, r)*q**r*(6-q)**(b-r)
        dp = nxt
    assert i == 9 and sum(dp.values()) == D
    return sum(w for k,w in dp.items() if k >= 5)


def check_plans(a, b):
    with (HERE.parent/'2026-12-24_ITG-019_LingYi'/'plans.csv').open(encoding='utf-8') as f:
        table = {}
        for row in csv.DictReader(f):
            p = tuple(map(int, row['second_plan'].split('-')))
            assert min(p) > 0 and sum(p) == 9 and p not in table
            plus, minus = ways(a, p), ways(b, p)
            assert (plus, minus, plus-minus, D) == tuple(int(row[c]) for c in
                ('plus_wins','minus_wins','different_votes','denominator'))
            table[p] = plus-minus
    assert len(table) == 256
    assert all((v > 0) == (p[:2] in [(1,1),(2,1)]) for p,v in table.items())
    top = max(table.values())
    print('Verified all 256 plan rows. Zero:', sum(v == 0 for v in table.values()))
    print('Max:', [p for p in table if table[p] == top], top, '/', D)


def report(label, num, denom):
    x = Fraction(num, denom)
    print(label, x, '%.8f%%' % (100*x))


def main():
    row = json.loads((HERE.parents[1]/'experiments/ITG-019/results.json')
                     .read_text(encoding='utf-8'))['examples'][103]
    assert sum(row['z'][1:]) == 0 and row['h'] == row['z'][0] == 1
    a, b = (first(row['dice'], h) for h in (True, False))
    print('Record 104:', *(''.join('+' if j else '-' for j in x) for x in (a,b)))
    assert not vote(a) and not vote(b) and all(p>=q for p,q in zip(a,b))
    check_plans(a, b)
    pairs = twins()
    # Propagate second refit by conditioning on the sole teacher, using fresh dice.
    good = sum(w for (x,y),w in pairs.items() if vote(x))
    assert D-good == sum(w for (x,y),w in pairs.items() if vote(y))
    diff = good-(D-good)
    assert diff == sum(w for (x,y),w in pairs.items() if vote(x) != vote(y))
    assert good == ways((True,)*9, (8,1))
    retain = good**2+(D-good)**2
    report('P(Y1=H)', good,D)
    report('P(split after opposite teachers)',diff,D)
    report('P(Y2=H), all four variants',retain,D**2)
    report('P(Y2=H), no write and ordinary read',
           sum(w*(good if x[8] else D-good) for (x,y),w in pairs.items()),D**2)

    # For any fixed omission, compare ordinary and review on the SAME dice.
    # Both histories use the same omission. Full painting is the negative control.
    tables = []
    for j in range(8):
        c = Counter()
        correct = [0,0]
        for (x,y),w in pairs.items():
            a1,b1 = prepare(x,False),prepare(y,False)
            ax,bx = prepare(x,True),prepare(y,True)
            u,v = teacher(a1),teacher(b1)
            r,s = teacher(a1,j),teacher(b1,j)
            assert u == teacher(ax) == teacher(ax,j)
            assert v == teacher(bx) == teacher(bx,j)
            assert u >= v and r >= s
            correct[0] += w*r
            correct[1] += w*(not s)
            c[u!=v,r!=s] += w
        assert correct == [good, good] and c[False,True] == c[True,False]
        tables.append(c)
    assert len(tables)==8 and all(t == tables[0] for t in tables)
    c = tables[0]
    eq = sum(w for (i,j), w in c.items() if not i)
    assert c[False, True] == 2*comb(7,4)*(5**4-1)*3 == 131040
    assert c[True, False] == 2*comb(7,3)*(5**4-1)*3
    assert c[True, True]+c[False, True] == diff
    print('Two witnesses, omit board 2. Each column is a pair of signs.')
    for d, want in ((row['dice'], ('--','+-')), ((5,0,2,4,0,5,5,5,1), ('+-','--'))):
        xx = [prepare(first(d,h), False) for h in (True,False)]
        got = tuple(''.join('+' if teacher(z,j) else '-' for z in xx) for j in (None,1))
        assert got == want
        print(*d, 'ordinary',got[0],'review',got[1])
    print('Any fixed omission, first-roll counts, D =',D)
    print('Rows split today 0/1, columns split on review BEFORE refit 0/1')
    for i in (False,True):
        print(c[i,False],c[i,True])
    report('P(Y2 split, review | Y1 equal)',c[False,True]*diff,eq*D)
    report('P(Y2 split, review | Y1 different)',c[True,True]*diff,(D-eq)*D)
    report('P(Y2 split, review only) = P(Y2 split, ordinary only)',c[False,True]*diff,D**2)
    report('P(Y2 split), both policies marginally',diff**2,D**2)
    print('Record 104, omitted positions making teachers differ (1-based):')
    for full in (False,True):
        x,y = prepare(a,full),prepare(b,full)
        hits = [j+1 for j in range(8) if teacher(x,j) != teacher(y,j)]
        print('all_nine =',full, hits)
        assert teacher(x) == teacher(y)
        report('P(Y2 split | 104, uniform omit)', len(hits)*diff,8*D)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main()
