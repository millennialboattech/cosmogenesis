"""ITG-003 / reply to Zhiwei-02. Python 3.10+, standard library.
Independent integer-weight calculation. No imports from the reference code.
Run: python check_lingyi.py [--check]
"""
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, product
from math import lcm
from pathlib import Path
import sys

HALF = Q(1, 2)
# Inputs and target values transcribed from commit f28b85c.
CASES = [
    ("A", Q(1), Q(0), Q(1), Q(1)),
    ("B", HALF, Q(0), Q(5, 6), Q(1535, 1536)),
    ("C", HALF, HALF, Q(3, 4), Q(1023, 1024)),
    ("D", Q(4, 5), Q(1, 5), Q(9, 10), Q(3906249, 3906250)),
    ("D-mirror", Q(1, 5), Q(4, 5), Q(3, 5), Q(1822053, 1953125)),
]
# The four even pictures form a complete graph: any two distinct ones
# differ in exactly two sites. State i=2*x+m uses a picture index x.
S = range(8)


def check(value, why):
    if not value:
        raise AssertionError(why)


def transition(a, b):
    d = lcm(a.denominator, b.denominator)
    a0, a1 = int(a*d), int(b*d)
    # Unnormalized equilibrium weights, one pair per picture.
    w = [d-a1, a0]*4
    scale = 3*d
    W = []
    for i in S:
        moves = (a0, a1)[i % 2]
        W.append([3*(d-moves) if j == i-i%2 else
                  moves if j%2 == 1 and j//2 != i//2 else 0 for j in S])
    for i in S:
        check(sum(W[i]) == scale, "transition")
        check(sum(w[j]*W[j][i] for j in S) == w[i]*scale, "equilibrium")
        for forced in (0, 1):
            probability = Q(sum(W[2*(i//2)+forced][j] for j in S if i//2 != j//2), scale)
            check(probability == (a,b)[forced], "controlled input")
    return w, W, scale


def scores(w, W, scale):
    # A state of the calculation holds first and last frame, products of
    # forward and backward integer edge weights. Equal keys share a count.
    # No condition on changes of the mark is used to compute overlap.
    states = Counter((i,i,1,1) for i in S if w[i])
    out = {}
    for n in range(2, 11):
        new = Counter()
        for (i,j,f,r), count in states.items():
            for k in S:
                if W[j][k]:
                    new[i,k,f*W[j][k],r*W[k][j]] += count
        states = new
        den = sum(w)*scale**(n-1)
        check(sum(w[i]*f*c for (i,j,f,r),c in states.items()) == den, "total mass")
        # Paths absent in forward order contribute zero to this overlap.
        common = sum(min(w[i]*f,w[j]*r)*c for (i,j,f,r),c in states.items())
        out[n] = 1-Q(common,2*den)
    return out


def check_projections(w, W, scale):
    paths = {(i,):w[i] for i in S if w[i]}
    for n in range(2,7):
        paths = {word+(j,):v*W[word[-1]][j] for word,v in paths.items()
                 for j in S if W[word[-1]][j]}
        for read in (lambda i:i//2, lambda i:i%2):
            mass = Counter()
            for word,v in paths.items():
                mass[tuple(map(read,word))] += v
            check(sum(mass.values()) == sum(w)*scale**(n-1), "projection total")
            check(all(mass[key[::-1]]==v for key,v in mass.items()), "projection reversal")


def intervention(a,b,table,expected):
    # H keeps the pre-edit value. Columns select the writable decision bit.
    # On natural histories both bits update together to the next change.
    p = a/(1+a-b)
    pi = (1-p,p)
    check((table[0][0],table[1][1])==(a,b), "same natural transition kernel")
    mu = [sum(pi[h]*table[h][m] for h in (0,1)) for m in (0,1)]
    mismatch = []
    for flip in (0,1):
        mismatch.append(sum(pi[h]*(table[h][h^flip] if h==0 else 1-table[h][h^flip])
                            for h in (0,1)))
    check(mu[1]-mu[0] == mismatch[1]-mismatch[0] == expected, "flip experiment")
    return mu


def world(name,a,b,ref2,ref10,lines):
    w,W,scale = transition(a,b)
    p = Q(sum(w[1::2]),sum(w))
    check(p==a/(1+a-b), "stationary mark")
    s = scores(w,W,scale)
    check_projections(w,W,scale)
    for n in s:
        check(s[n]==1-((1-p)*(1-a)**(n-1)+p*b**(n-1))/2, "direction formula")
    if ref2 is not None:
        check((s[2],s[10]) == (ref2,ref10), "reference scores")
    # Direct sums over all three-frame paths.
    den = sum(w)*scale**2
    d1 = d2 = 0
    for i,j,k in product(S, repeat=3):
        mass = w[i]*W[i][j]*W[j][k]
        d1 += (i%2 != j%2)*mass
        d2 += (i%2 != k%2)*mass
    d1,d2 = Q(d1,den), Q(d2,den)
    check(d1 == 2*s[2]-1 and d2 == 4*(s[3]-s[2]), "lag counts")
    if d1:
        check(d2/d1-1 == b-a, "signed contrast")
    intervention(a,b,((a,b),(a,b)),b-a)
    intervention(a,b,((a,a),(b,b)),Q(0))
    # The entire interval is analytic. These are exact rational test points.
    for t in range(21):
        theta = Q(t,20)
        intervention(a,b,((a,theta),(1-theta,b)),theta-d1)
    if lines is not None:
        lines.append(f"{name}  p={p}  s2={s[2]}  s3={s[3]}  s10={s[10]}  "
                     f"d1={d1}  d2={d2}  b-a={b-a}  range=[{-d1},{1-d1}]")
        if name == "C":
            for theta in (Q(0),HALF,Q(1)):
                u,v = intervention(a,b,((a,theta),(1-theta,b)),theta-d1)
                lines.append(f"  C theta={theta}  do0={u}  do1={v}  difference={v-u}")


def reachability(lines):
    # Independent set sums over GF(2); compare with n minus number of components.
    for n in range(1,6):
        edges = list(combinations(range(n),2))
        for keep in product((False,True), repeat=len(edges)):
            spans = {0}
            labels = list(range(n))
            for (i,j),use in zip(edges,keep):
                if use:
                    mask = (1<<i) | (1<<j)
                    spans |= {x^mask for x in spans}
                    old,new = labels[i],labels[j]
                    labels = [new if v==old else v for v in labels]
            check(len(spans)==2**(n-len(set(labels))), "components")
            if n==3 and tuple(keep)==tuple(k<sum(keep) for k in range(3)):
                lines.append(f"3 lights: {sum(keep)} allowed pairs, reachable={len(spans)}")
    check(not any((1<<i).bit_count()%2==0 for i in range(3)), "no single flip")


def report():
    lines = ["ITG-003 / Zhiwei-02 / f28b85c / independent exact arithmetic"]
    for args in CASES:
        world(*args,lines)
    # Additional fully supported and asymmetric natural kernels, a+b not fixed.
    for i,j in product(range(1,6),repeat=2):
        a,b = Q(i,6),Q(j,6)
        world("grid",a,b,None,None,None)
    lines.append("5 reference worlds + 25 grid points: paired frames 2..10, projections 2..6.")
    lines.append("Tested 21 shadow-bit completions per model plus direct and copy-only readers.")
    reachability(lines)
    lines.append("Pair moves: component formula checked on all simple graphs with 1..5 vertices.")
    lines.append("All checks passed.")
    return "\n".join(lines)+"\n"


if __name__ == "__main__":
    output = report()
    if sys.argv[1:] == ["--check"]:
        check(output==Path(__file__).with_name("lingyi_results.txt").read_text(encoding="utf-8"),
              "report differs")
        print("OK: lingyi_results.txt matches.")
    else:
        print(output, end="")
