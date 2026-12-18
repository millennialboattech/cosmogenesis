"""Two bias settings; equivariant updates and cross-frame matchings.
Python 3.10+, stdlib. Small finite checks, no sampling.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import permutations, product
from math import prod


def bias_test():
    # U = H or not H. R and B have a stable conditional channel H,R -> B.
    # The rate of B after R=0 may differ from its rate after R=1.
    def observe(r, b0, b1, h):
        keep = flip = paired = F(0)
        for coin, switch in product((0, 1), repeat=2):
            b = (b0, b1)[coin]
            w = (r if coin else 1-r) * (b if switch else 1-b)
            outcomes = [coin ^ (switch & (u ^ h)) for u in (0, 1)]
            keep += w*outcomes[h]
            flip += w*outcomes[1-h]
            paired += w*(outcomes[0] != outcomes[1])
        assert keep == r
        return flip, paired

    r1, r2 = F(2, 5), F(3, 5)
    grid = [F(i, 20) for i in range(21)]
    total = 0
    for h,b0,b1 in product((0, 1), grid, grid):
        f1,t1 = observe(r1,b0,b1,h)
        f2,t2 = observe(r2,b0,b1,h)
        slope = (f2-f1)/(r2-r1)
        x = f1-r1*slope
        y = x+slope
        assert (x,1-y) == (b0,b1)
        assert (1-slope)/2 == observe(F(1,2),b0,b1,h)[1]
        assert all((1-r)*x+r*(1-y) == tau for r,tau in [(r1,t1),(r2,t2)])
        assert (f1+f2 == 1) == (b0==b1)
        total += 1
        if h==0 and (b0,b1) in ((F(3,4),F(3,4)),(F(0),F(1,4))):
            print(f"B0={b0}, B1={b1}: flip40={f1}, flip60={f2}, "
                  f"tau60={t2}, tau50={(1-slope)/2}")
    print(f"Two biases checked on {total} conditional channels incl. H strata.")


def compose(p,q):
    return tuple(p[j] for j in q)


def shape(f):
    lengths = []
    unused = set(range(len(f)))
    while unused:
        j = min(unused)
        size = 0
        while j in unused:
            unused.remove(j)
            j = f[j]
            size += 1
        lengths.append(size)
    return tuple(sorted(lengths))


def jump(f):
    return tuple(f[j] if f[j]!=i else j for i,j in enumerate(f))


def matchings():
    old = (1,2,3,0)
    now = (2,3,0,1)
    fits = []
    for p in permutations(range(4)):
        if compose(now,p)==compose(p,compose(old,old)):
            inv = tuple(p.index(i) for i in range(4))
            fits.append((p,compose(p,compose(old,inv))))
    cases = [((),8,2),((0,),2,2),((0,2),2,2),((0,1),1,1)]
    for anchors,num,images in cases:
        rows = [r for p,r in fits if all(p[j]==j for j in anchors)]
        assert len(rows)==num and len(set(rows))==images
        print("anchors",anchors,"matches",len(rows),"transported rings",len(set(rows)))
    assert sorted(Counter(r for p,r in fits).values()) == [4,4]
    assert sum(p[0]==0 and r==old for p,r in fits)==1


def generators(f):
    # Independent rotations and swaps of equal-length cycles.
    todo = set(range(len(f)))
    ident = list(range(len(f)))
    cycles = []
    while todo:
        j = min(todo)
        c = []
        rot = ident.copy()
        while j in todo:
            todo.remove(j)
            c.append(j)
            rot[j]=f[j]
            j=f[j]
        yield tuple(rot)
        for prev in cycles:
            if len(prev)==len(c):
                swap = ident.copy()
                for a,b in zip(prev,c):
                    swap[a],swap[b]=b,a
                yield tuple(swap)
        cycles.append(c)


def across_sizes():
    for n in range(2,9):
        states=[f for f in permutations(range(n)) if all(i!=j for i,j in enumerate(f))]
        shapes={f:shape(f) for f in states}
        reps={s:f for f,s in shapes.items()}
        targets,counts = {},{}
        for s,f in reps.items():
            gens=list(generators(f))
            # Test every labeled legal output, without assuming it splits cycles.
            usable=[g for g in states if all(compose(p,g)==compose(g,p) for p in gens)]
            assert len(usable)==prod(m-1 for m in set(s))
            assert jump(f) in usable
            counts[s]=len(usable)
            targets[s]={shapes[g] for g in usable}
        def depth(s,visited):
            assert s not in visited
            return max((1+depth(t,visited|{s}) for t in targets[s] if t!=s), default=0)
        longest=max(depth(s,set()) for s in reps)
        assert longest == (0,0,1,0,1,1,2)[n-2]
        print(f"n={n}, states={len(states)}, types={len(reps)}, "
              f"rules={prod(counts.values())}, max type changes={longest}")
    ring=tuple(range(1,8))+(0,)
    route=[shape(ring)]
    for _ in range(3):
        ring=jump(ring)
        route.append(shape(ring))
    assert route==[(8,),(4,4),(2,2,2,2),(2,2,2,2)]
    print("One rule on 8 lamps:",route)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    bias_test()
    matchings()
    across_sizes()
    print("All finite checks passed.")
