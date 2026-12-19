"""GB-001 / GB-002, independent check of the reply to Mion.
Python 3.9+, standard library only. Run python3 check_mion_goldbach.py
"""
from itertools import combinations
from math import isqrt, lcm

END = 38_002


def check(ok, info):
    if not ok:
        raise AssertionError(info)


def prime(n):
    return n > 1 and all(n % d for d in range(2, isqrt(n) + 1))


PRIMES = [p for p in range(3, END // 2 + 1, 2) if prime(p)]


def prefix():
    # At n, w[q] = 0 if 3 or 5 hits q, else one minus the number
    # of other active prime coordinates hitting q. Their activation
    # thresholds are EXACTLY the squares, not q-dependent.
    w = [int(bool(q % 3 and q % 5)) for q in range(END + 1)]
    m = 2
    candidates = []
    for n in range(26, END + 1, 2):
        while PRIMES[m] ** 2 <= n:
            r = PRIMES[m]
            for q in range(r, END + 1, 2*r):
                if q % 3 and q % 5:
                    w[q] -= 1
            m += 1
        while len(candidates) < len(PRIMES) and PRIMES[len(candidates)] <= n//2:
            candidates.append(PRIMES[len(candidates)])
        b35 = sum(w[n-p] for p in candidates)
        if n < END:
            check(b35 > 0, ("earlier nonpositive B35", n, b35))
        else:
            check(b35 == 0, ("final B35", b35))
    print("Even 26..38000: B_{3,5} > 0 in all", (END-26)//2, "cases.")


def read_sets(n):
    P = {p for p in PRIMES if 2*p <= n}
    L = [p for p in PRIMES if p*p <= n]
    A = {r: {p for p in P if n % r == p % r} for r in L}
    for r in L:
        if n % r == 0:
            check(A[r] == {r}, ("singleton", r))
    return P, L, A


def exhaustive():
    P, L, A = read_sets(END)

    def bound(F):
        free = P.difference(*(A[r] for r in F))
        debit = sum(len(A[r] & free) for r in L if r not in F)
        return len(free) - debit

    # No exclusions, no heuristics. All unordered pairs in the definition.
    values = {F: bound(F) for F in combinations(L, 2)}
    best = max(values.values())
    winners = [F for F in values if values[F] == best]
    exact = {p for p in P if prime(END-p)}
    check(exact == P.difference(*A.values()), "Goldbach count mismatch")
    check((len(P), len(L), len(values)) == (2158, 43, 903), "sizes")
    check((best, winners, len(exact)) == (0, [(3, 5)], 266), "optimum")
    check((len(P-A[3]-A[5]), bound((3, 5, 7))) == (813, 118), "third coordinate")
    check(41 in P-A[3]-A[5] and [r for r in L if 41 in A[r]] == [7, 11, 17, 29],
          "multiple debits")
    print(END, "candidates", len(P), "coordinates", len(L), "pairs", len(values))
    print("Best pairs and bounds:", sorted(values.items(), key=lambda x:-x[1])[:3])
    print("Winners:", winners, "B_{3,5,7} =", bound((3, 5, 7)), "G =", len(exact))
    for n in (30, 42, 90, 210):
        _, coords, hits = read_sets(n)
        print("Singletons for", n, {r:sorted(hits[r]) for r in coords if not n % r})


def interval(a, b):
    # All realizable first return times, by the lemma in GB-002.
    times = {lcm(d,e) for d in range(2,a+1) if a % d == 0
             for e in range(2,b+1) if b % e == 0}
    return min(times), max(times)


def rings():
    path = [(9,23), (7,25), (5,27), (3,29)]
    scores = [hi*hi-lo*lo for lo,hi in (interval(*v) for v in path)]
    check(scores == [38088,29400,18000,0], "squared gap")
    print("N=32 path and squared gap:", list(zip(path, scores)))
    splits = [(5,205), (7,203), (9,201)]
    spans = [interval(*v) for v in splits]
    check(spans == [(5,205), (7,203), (3,603)], "nested intervals")
    check(interval(11,199) == (2189,2189), "reachable zero elsewhere")
    print("N=210 nested intervals:", list(zip(splits, spans)))


if __name__ == "__main__":
    prefix()
    exhaustive()
    rings()
    print("All checks passed.")
