"""ITG-019, a matched test for an earlier influence after equal votes.
Python 3.11+, standard library. No network. The optional argument is
experiments/ITG-019/results.json at the cited base.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import product
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import second as m

Z = [1,-1,-1,-1,1,-1,1,1,1]
DICE = [0,5,2,4,0,5,5,5,5]  # zero-based, as stored by voyages.py
BAL = (2,2,1,2,2)


def cutoff(n):
    return 5 if n > 4 else 1 if n < 4 else 3


def first(h, dice):
    out = [int(u < (5 if h > 0 else 1)) for u in dice[:8]]
    out.append(int(dice[8] < cutoff(sum(out))))
    return sum(b << i for i, b in enumerate(out))


def word(x):
    return ''.join('+' if x >> i & 1 else '-' for i in range(9))


def twins():
    # Combine identical outcomes of the first 8 six-sided draws.
    pairs = Counter()
    for u in product((0, 1, 5), repeat=8):
        weight = 4**u.count(1)
        for last in range(6):
            draws = u + (last,)
            hi, lo = first(1, draws), first(-1, draws)
            assert (hi & lo) == lo
            pairs[hi, lo] += weight
    assert sum(pairs.values()) == m.D
    return pairs


def show(name, f):
    print(name, f, '%.8f%%' % (100*f))


def main():
    if len(sys.argv) == 2:
        row = json.loads(Path(sys.argv[1]).read_text(encoding='utf8'))['examples'][103]
        assert row == {'aim':-1, 'h':1, 'dice':DICE, 'z':Z}
    assert Z[0] == 1 and sum(Z[1:]) == 0
    alpha = F(16879,17496)
    quick = m.backward(m.QUICK)
    assert all(F(quick[x], m.D) == (1+(1 if x & 256 else -1)*alpha)/2 for x in m.STATES)
    a, b = first(1, DICE), first(-1, DICE)
    print('104 H+, H-:', word(a), word(b), 'votes', m.WIN[a], m.WIN[b])
    assert m.WIN[a] == m.WIN[b] == 0 and (a ^ b) == 12
    for i in range(9):
        show('104 last teacher '+str(i+1), alpha*((a^b)>>i & 1))
    show('104 uniform teacher', alpha*(a^b).bit_count()/9)
    pairs = twins()
    same = {(x,y): k for (x,y),k in pairs.items() if m.WIN[x] == m.WIN[y]}
    size = sum(same.values())
    assert F(size, m.D) == 1-alpha
    assert all((x ^ y) < 256 for x,y in same)
    print('Conditional on equal first votes under two opposed initial habits:')
    print('Denominator', size, 'out of',m.D)
    show('Nonidentical configurations', F(sum(k for (x,y),k in same.items() if x != y),size))
    by_bit = [F(sum(k*((x^y)>>i & 1) for (x,y),k in same.items()),size) for i in range(9)]
    assert len(set(by_bit[:8])) == 1 and by_bit[-1] == 0
    show('An early board differs', by_bit[0])
    show('Resplit, fixed teacher 1 through 8', alpha*by_bit[0])
    show('Resplit, uniform teacher', alpha*sum(by_bit)/9)
    for s in [m.QUICK, BAL, m.SINGLE]:
        value = m.backward(s)
        # Under the same second-round dice, monotonicity makes the
        # difference of marginal positive probabilities the split rate.
        assert all(value[x]>=value[y] for x,y in pairs)
        rate = F(sum(k*(value[x]-value[y]) for (x,y),k in same.items()),size*m.D)
        show('Resplit, fixed order '+m.label(s),rate)
        show('104 same plan '+m.label(s),F(value[a]-value[b],m.D))
    show('Unconditional: H split, Y1 same, Y2 split with uniform teacher',
         (1-alpha)*alpha*sum(by_bit)/9)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main()
