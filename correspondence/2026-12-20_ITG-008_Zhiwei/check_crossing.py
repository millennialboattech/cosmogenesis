"""ITG-008 response. Python 3.9+, standard library, no random sampling.
One focal lamp, 21 stationary partners. The score is an expectation with T=5.
A step redistributes budget in a candidate plan, not an actual encounter.
"""
from collections import Counter
from decimal import Decimal as D, localcontext
from fractions import Fraction as Q
from functools import lru_cache
from itertools import product
from math import factorial, prod

N = 21
X = Q(2, 7)
STEP = Q(1, 70)
B = Q(4, 5)  # b, not the total budget
INITIAL = (20,) * N  # in units of STEP


@lru_cache(None)
def interval_F(y):
    """Rational lower/upper bounds for F(y), via alternating exponential sums."""
    assert 0 <= y <= 1
    t = s = Q(1)
    for k in range(1, 25):
        t *= -y/k
        s += t
    # s_24 >= exp(-y) >= s_25. F is increasing as a function of p.
    p0, p1 = 1-s, 1-s+t*y/25
    assert 0 <= p0 <= p1 <= 1
    return p0+B*p0*p0, p1+B*p1*p1


def sign(items):
    """Sign of a score difference from equal shares. u/2 is positive."""
    assert sum(items, Q(0)) == len(items)*X
    l0, h0 = interval_F(X)
    pairs = [interval_F(y) for y in items]
    lo = sum(f[0] for f in pairs) - len(items)*h0
    hi = sum(f[1] for f in pairs) - len(items)*l0
    if lo > 0:
        return 1
    if hi < 0:
        return -1
    raise AssertionError("unresolved interval")


def num(v):
    return D(v.numerator)/v.denominator


def gain(plan):
    assert len(plan) == N and sum(plan) == 420 and min(plan) >= 0
    def f(units):
        p = 1-(-D(units)/70).exp()
        return p + D("0.8")*p*p
    return (1-(-num(X)).exp())/2*sum(f(z)-f(20) for z in plan)


def threshold():
    def extremal(d):
        return [X-d]+[X+d/20]*20
    lo, hi = Q("0.2313753241"), Q("0.2313753242")
    assert 16*STEP < lo < hi < 17*STEP
    assert sign(extremal(lo)) == sign(extremal(16*STEP)) == -1
    assert sign(extremal(hi)) == 1
    assert sign([3*STEP]+[21*STEP]*17+[20*STEP]*3) == 1
    assert 11*Q(".02") < lo
    assert sign([X-12*Q(".02")]+[X+Q(".02")]*12+[X]*8) == 1
    print("Root bracket:", num(lo), num(hi))
    print("Required fraction of a single initial allocation:", num(lo/X), "to", num(hi/X), "(strict)")
    print("Endpoint checks: 16/70 fails even spread over 20. 17/70 to 17 succeeds.")
    print("Alternative step cap 0.02: 11 fail, 12 suffice.")


def partitions(n, largest):
    if n == 0:
        yield ()
    for a in range(min(n, largest), 0, -1):
        for rest in partitions(n-a, a):
            yield (a,) + rest


def occupancy(m):
    """Independent count by sequentially placing labeled units into 20 bins."""
    states = {(0,)*20: 1}
    for _ in range(m):
        nxt = Counter()
        for key, multiplicity in states.items():
            for value, count in Counter(key).items():
                new = list(key)
                new[new.index(value)] += 1
                nxt[tuple(sorted(new, reverse=True))] += count*multiplicity
        states = nxt
    return states


def exact_routes():
    m = 17
    hist = occupancy(m)
    counts, wins = Counter(), Counter()
    for row in partitions(m, m):
        bins = len(row)
        # Assign occupancy sizes to receivers, then order the m transfers.
        assignments = factorial(20)//factorial(20-bins)//prod(factorial(c) for c in Counter(row).values())
        orderings = factorial(m)//prod(factorial(a) for a in row)
        count = assignments*orderings
        key = row+(0,)*(20-bins)
        assert hist[key] == count
        counts[key] = count
        if sign([X-m*STEP]+[X+a*STEP for a in key]) == 1:
            wins[key] = count
    assert counts == hist and sum(counts.values()) == 20**17
    assert len(counts) == 297 and len(wins) == 13
    assert min(sum(z > 0 for z in key) for key in wins) == 11
    fixed = Q(sum(wins.values()), 20**17)
    fresh = fixed / 21**16
    print("Receiver patterns:", len(counts), "winning:", len(wins))
    print("Winning ordered recipient lists:", sum(wins.values()), "of", 20**17)
    print(f"One donor, random receivers: {num(fixed):.14f}")
    print(f"Fresh ordered pair each step: {num(fresh):.12E}")
    print("Ratio:", 21**16)


def play(read_plan, swap, source=0, receiver=1, spare=2):
    """Choose lowest-numbered tied recipient only to display one trajectory."""
    plan = list(INITIAL)
    result = [tuple(plan)]
    for j in range(1, 21):
        donor = min(range(N), key=plan.__getitem__) if read_plan and j > 1 else source
        other = [a for a in range(N) if a != donor]
        dest = min(other, key=plan.__getitem__) if j > 1 else receiver
        plan[donor] -= 1
        plan[dest] += 1
        if j == 1 and swap:
            plan[source], plan[spare] = plan[spare], plan[source]
        assert min(plan) >= 0 and sum(plan) == 420
        result.append(tuple(plan))
    return result


def intervention():
    # All possible first sources, receivers and untouched partners.
    checked = 0
    for a, b, c in product(range(N), repeat=3):
        if len({a,b,c}) < 3:
            continue
        rows = [play(read, swap, a,b,c)
                for read,swap in ((False,False),(True,False),(False,True),(True,True))]
        assert rows[0] == rows[1]
        assert rows[2][1] == rows[3][1] and rows[2][2] == rows[0][1]
        assert rows[2][2:] == rows[0][1:-1]
        assert rows[3][17][c] == 3 and rows[2][17][a] == 4
        checked += 1
    print("Source/receiver/swap triples:", checked)
    base = play(False,False)
    named = play(False,True)
    live = play(True,True)
    assert all(sorted(x) == sorted(y) for x, y in zip(base,live))
    for route, first in ((base,17),(named,18),(live,17)):
        signs = [sign([k*STEP for k in plan]) for plan in route[1:]]
        assert signs.index(1)+1 == first
    print("Step | unchanged | swapped, follow name | swapped, follow minimum")
    for j in (1,2,11,16,17,18,20):
        print(j, *(f"{gain(row[j]):+.12f}" for row in (base,named,live)), sep=" | ")


def bit_check():
    rows = list(product((0,1), repeat=3))
    def errors(code):
        e = [sum(k != row[i] for row,k in zip(rows,code)) for i in range(3)]
        return (e[0], sum(e)-6)
    first = [a for a,b,c in rows]
    majority = [int(a+b+c >= 2) for a,b,c in rows]
    rule = [a | (b & c) for a,b,c in rows]
    assert errors(rule) == (1,1)
    assert errors(first) == (0,2) and errors(majority) == (2,0)
    assert sum(rule) == 5 and sum(first) == sum(majority) == 4
    print("One-bit tie coin (copy A or majority): expected regrets 1/8, 1/8.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions.")
    with localcontext() as ctx:
        ctx.prec = 60
        bit_check()
        threshold()
        exact_routes()
        intervention()
    print("Finite checks passed.")
