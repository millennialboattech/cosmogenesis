"""ITG-022 • finite ring experiments, Python 3.10+, standard library only."""
from collections import Counter
from fractions import Fraction
from itertools import product
from math import comb
import json

T, V = 184, 232
PLAN = ((T,V,160), (T,T,174), (T,T,236), (128,), (128,128,128))
A, B = '101110000', '100010000'


def step(s, rule):
    return ''.join(str(rule >> int(s[i-1]+c+s[(i+1)%len(s)], 2) & 1)
                   for i,c in enumerate(s))


def run(s, rules):
    for r in rules:
        s = step(s, r)
    return s


def words(n):
    return [''.join(t) for t in product('01',repeat=n)]


def weight(s):
    return s.count('1')


def seated(s, order):
    return ''.join(s[i-1] for i in order)


def order_for(s, target):
    # Given a displayed example, fix one order of *travellers*, 1-based.
    pool = {c:iter([i for i,b in enumerate(s,1) if b==c]) for c in '01'}
    return [next(pool[c]) for c in target]


def mapping(rules, inputs):
    rows = [Counter() for _ in range(len(inputs[0])+1)]
    for s in inputs:
        rows[weight(s)][weight(run(s, rules))] += 1
    return [[c[i] for i in range(len(rows))] for c in rows]


def image(row, counts):
    return sorted({j for i in counts for j,x in enumerate(row[i]) if x})


def classify(n):
    inputs = words(n)
    fixed = (T,)*(n//2-1)+(V,)*(n//2)
    errors = [s for s in inputs if run(s,fixed)!=str(int(weight(s)>n//2))*n]
    assert not errors
    return dict(n=n, tested=len(inputs), rules=fixed, errors=len(errors))


def statistics(rows):
    assert all(row==rows[9-i][::-1] for i,row in enumerate(rows))
    E = [Fraction(0)]
    for h in range(1,5):
        c = rows[h]
        assert sum(c[h+1:])==0 and c[h]<sum(c)
        E.append((sum(c)+sum(c[j]*E[j] for j in range(h)))/(sum(c)-c[h]))
    tails = []
    for start in range(5):
        p = [Fraction(int(h==start)) for h in range(5)]
        tail = []
        for t in range(33):
            tail.append(str(1-p[0]))
            p = [sum(p[h]*rows[h][j]/comb(9,h) for h in range(5)) for j in range(5)]
            assert sum(p)==1
        tails.append(tail)
    return dict(expected_blocks=list(map(str,E)),unfinished=tails)


def main():
    nine = words(9)
    for s in nine:
        assert weight(step(s,T))==weight(s)
    tv = mapping((T,V),nine)
    eligible = {}
    for rule in range(256):
        m = mapping((rule,),nine)
        a, b = image(m,range(5)), image(m,range(5,10))
        if set(a).isdisjoint(b):
            agg = [row.index(sum(row)) for row in m]
            assert agg==list(range(10)) or agg==list(reversed(range(10)))
            eligible[str(rule)] = agg
    assert len(eligible)==10
    bounds = [[list(range(5)),list(range(5,10))]]
    for block in PLAN:
        m = mapping(block,nine)
        pair = [image(m,c) for c in bounds[-1]]
        assert set(pair[0]).isdisjoint(pair[1])
        bounds.append(pair)
    assert bounds[-1]==[[0],[9]]
    # Freeze this seating tape before replay. It works for any nine-bit input.
    s, sample = A, []
    for block, wanted in zip(PLAN,(2,4,7,5,0)):
        candidates = [x for x in nine if weight(x)==weight(s) and weight(run(x,block))==wanted]
        target = s if s in candidates else min(candidates)
        order = order_for(s,target)
        sample.append(dict(order=order,start=target,after=run(target,block)))
        s = run(target,block)
    trapped = next(s for s in nine if weight(s)==weight(run(s,(T,V)))==4)
    q = {}
    for name, s in [('A',A),('B',B)]:
        first = run(s,(T,)*3+(V,)*4)
        q[name]=dict(initial=s,at_least_five=first,
                     at_least_four=run(s+'11',(T,)*4+(V,)*5),
                     after_first_read=run(first+'11',(T,)*4+(V,)*5))
    print(json.dumps(dict(one_step=eligible, TV=tv, **statistics(tv), plan=PLAN,
          boundaries=bounds, example=sample, repeatable=[trapped,step(trapped,T),run(trapped,(T,V))],
          fixed_ring=[classify(i) for i in (9,11)], question104=q), indent=2))


if __name__=='__main__':
    main()
