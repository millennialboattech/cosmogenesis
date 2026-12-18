"""Three lights and the memory of one transition. Python 3.10+, stdlib.
No sampling. All tests use rational probabilities. A forced guess uses
equal prior probability for a movie and its time reversal.
"""
from collections import defaultdict
from fractions import Fraction as F
from itertools import combinations, product

HALF = F(1, 2)
EVEN = tuple(x for x in range(8) if x.bit_count() % 2 == 0)
PAIRS = tuple((1 << i) | (1 << j) for i, j in combinations(range(3), 2))
# Rates are actual double-flip probabilities, NOT probabilities of selecting
# the two-site conditional resampling kernel in ITG-002.
WORLDS = {
    "A": (F(1), F(0)),
    "B": (HALF, F(0)),
    "C": (HALF, HALF),
    "D": (F(4, 5), F(1, 5)),
    "D-mirror": (F(1, 5), F(4, 5)),
}


def edges(x, mark, rates):
    q = rates[mark]
    if q < 1:
        yield (x, 0), 1-q
    if q > 0:
        for mask in PAIRS:
            yield (x ^ mask, 1), q/len(PAIRS)


def best(law):
    """Optimal probability after an observation map, including ties."""
    rev = {word[::-1]: w for word, w in law.items()}
    assert sum(law.values()) == 1
    return HALF * sum(max(law.get(k, 0), rev.get(k, 0))
                      for k in set(law) | set(rev))


def projected(law, i):
    table = defaultdict(F)
    for path, w in law.items():
        table[tuple(frame[i] for frame in path)] += w
    return table


def formula(rates, n):
    a, b = rates
    p = a/(1+a-b)
    return 1-HALF*((1-p)*(1-a)**(n-1)+p*b**(n-1))


def check_movies(rates):
    a, b = rates
    p = a/(1+a-b)
    initial = {(x,m): w/4 for x in EVEN for m,w in enumerate((1-p,p))}
    paths = {(z,): w for z, w in initial.items()}
    for n in range(2, 7):
        nxt = defaultdict(F)
        for path, w in paths.items():
            x, mark = path[-1]
            for end, prob in edges(x, mark, rates):
                assert end[0] in EVEN and end[1] == int(end[0] != x)
                nxt[path+(end,)] += w*prob
        paths = nxt
        end_law = defaultdict(F)
        for path, w in paths.items():
            end_law[path[-1]] += w
            both_directions = path[::-1] in paths
            assert both_directions == (len({m for _,m in path}) == 1)
            if both_directions:
                assert paths[path[::-1]] == w
        assert end_law == initial
        assert best(projected(paths,0)) == best(projected(paths,1)) == HALF
        assert best(paths) == formula(rates,n)
        if n == 2:
            two = best(paths)
    return two


def check_ten(rates):
    """Sum over mark strings and visible change flags. Uniform choice
    of which pair moved adds the same factor to both playback orders.
    """
    a,b = rates
    p = a/(1+a-b)
    law = {}
    for marks in product((0,1), repeat=10):
        w = p if marks[0] else 1-p
        for s,t in zip(marks,marks[1:]):
            w *= rates[s] if t else 1-rates[s]
        if w:
            # Interleave stored marks and changes. Reversal of this word
            # reverses both the sequence of frames and the nine gaps.
            word = (marks[0],) + tuple(k for m in marks[1:] for k in (m,m))
            law[word] = w
    score = best(law)
    assert score == formula(rates,10)
    return score


def check_intervention(rates):
    # Override current mark, keep the same visible x. Sum the entire
    # next-frame distribution for each intervention, with no conditioning.
    for x in EVEN:
        probs = tuple(sum((w for (y,_),w in edges(x,m,rates) if y!=x), F(0))
                      for m in (0,1))
        assert probs == rates
    return probs[1]-probs[0]


def reachability():
    # Structural check, independent of whether motion is ordered this step.
    # An invalid move is disallowed, not passed on as a new configuration.
    for label, masks in (("single", (1,2,4)), ("fixed pair", (3,)),
                         ("two pairs", (3,5)), ("all pairs", PAIRS)):
        out = set()
        for x in EVEN:
            seen, front = {x}, {x}
            degree = len({x^m for m in masks if (x^m) in EVEN})
            while front:
                front = {y^h for y in front for h in masks if (y^h) in EVEN} - seen
                seen |= front
            out.add((degree, len(seen)))
        assert len(out)==1
        print(label, "one-step changes, reachable states incl. start:", out.pop())


def main():
    if not __debug__:
        raise RuntimeError("Keep assertions enabled")
    print("world, rates, stationary move, intervention (1 minus 0), two frames, ten frames")
    for name, rates in WORLDS.items():
        a,b = rates
        p = a/(1+a-b)
        delta = check_intervention(rates)
        two = check_movies(rates)
        ten = check_ten(rates)
        print(f"{name}, ({a} {b}), {p}, {delta}, {two}, {ten}")
    print("Frames 2..6: full path enumeration, light-only and mark-only scores = 1/2.")
    print("Frame count 10: exact sum over mark strings and change flags.")
    reachability()
    print("All finite checks passed.")


if __name__ == "__main__":
    main()
