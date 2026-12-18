"""One decision, two input values, the same draw. Python 3.10+, stdlib.
Exact enumeration of toy models only. No LLM or physical experiment.
"""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product

HALF = F(1, 2)
BITS = (0, 1)
CASES = [
    ("A", F(1), F(0)),
    ("B", HALF, F(0)),
    ("C", HALF, HALF),
    ("D", F(4, 5), F(1, 5)),
    ("D-mirror", F(1, 5), F(4, 5)),
]


def bern(p):
    return ((0, 1-p), (1, p))


def mismatch(h, y):
    return int(h != y)


def check_letter(a, b):
    """Check the sharp mean-effect endpoints for the natural single-step rates.
    At H=0 the Y(0) marginal is fixed; at H=1 the Y(1) marginal is fixed.
    For extrema, it suffices to choose the other outcome as a function
    of the natural outcome in each stratum (16 deterministic rules).
    """
    p = a/(1+a-b)
    c = sum(w*v*mismatch(h,y) for h,w in bern(p)
            for y,v in bern((a,b)[h]))
    effects = set()
    for alt in product(BITS, repeat=4):
        diff = keep = flip = F(0)
        for h,w in bern(p):
            for y,v in bern((a,b)[h]):
                other = alt[2*h+y]
                y0,y1 = (y,other) if h==0 else (other,y)
                diff += w*v*(y1-y0)
                keep += w*v*mismatch(h,y)
                flip += w*v*mismatch(h,other)
        assert diff == flip-keep and keep == c
        effects.add(diff)
    assert min(effects)==-c and max(effects)==1-c
    return min(effects), max(effects)


def changed_bounds(q0, q1):
    return abs(q1-q0), min(q0+q1, 2-q0-q1)


def check_counts(n):
    # Enumerate counts of response types 00, 01, 10 and 11.
    groups = defaultdict(set)
    count = 0
    for n00 in range(n+1):
        for n01 in range(n-n00+1):
            for n10 in range(n-n00-n01+1):
                n11 = n-n00-n01-n10
                q0,q1 = F(n10+n11,n),F(n01+n11,n)
                groups[q0,q1].add(F(n01+n10,n))
                count += 1
    assert len(groups)==(n+1)**2
    for pair, vals in groups.items():
        assert (min(vals), max(vals))==changed_bounds(*pair)
    return count, len(groups)


def shadow(lam):
    # Block is a defined control: a bypass returning R.
    # The same R and B are used across the branches of a single paired trial.
    paired = independent = F(0)
    for h in BITS:
        out = Counter()
        for r,b in product(BITS,repeat=2):
            mass = HALF * (lam if b else 1-lam)
            def run(u):
                return r if u is None else r ^ (b & (u ^ h))
            assert run(h)==r
            for u in (0,1,None):
                out[u,run(u)] += mass
            paired += HALF*mass*int(run(0)!=run(1))
        for u in (0,1,None):
            assert out[u,0]==out[u,1]==HALF
        independent += HALF*sum(out[0,v]*out[1,1-v] for v in BITS)
    assert paired==lam and independent==HALF
    return paired, independent


def main():
    print("Letter: single-edit mean range | direct-reader paired change range")
    for name,a,b in CASES:
        lo,hi=check_letter(a,b)
        left,right=changed_bounds(a,b)
        print(f"{name}: [{lo}, {hi}] | [{left}, {right}]")
    count,pairs=check_counts(10)
    print(f"{count} integer tables, {pairs} pairs of marginals, grid 1/10.")
    print("C: lambda | same-draw change | independent-draw disagreement")
    for i in range(21):
        t=F(i,20)
        paired,independent=shadow(t)
        if i%5==0:
            print(f"{t} | {paired} | {independent}")
    print("21 lambda values: within each H, U=0, U=1, block all give P(move)=1/2.")
    print("All finite checks passed.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    main()
