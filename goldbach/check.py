"""Reproduce the two Goldbach notes. Python 3.9+, standard library only.

Run python3 goldbach/check.py from the root of the goldbach branch.
Use --check to compare the complete report with the saved text.
"""
from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from math import isqrt, lcm
from pathlib import Path


def require(ok, detail):
    if not ok:
        raise AssertionError(detail)


def prime(n):
    return n >= 2 and all(n % k for k in range(2, isqrt(n) + 1))


# Only small integers are needed. The comparison for N-p uses a separate
# table of primality values rather than the residue-vector coordinates.
LIMIT = 2012
PRIMES = [n for n in range(2, LIMIT + 1) if prime(n)]
PRIME_SET = set(PRIMES)


def sieve_report(n):
    candidates = {p for p in PRIMES if 3 <= p <= n // 2}
    mods = [m for m in PRIMES if 3 <= m <= isqrt(n)]
    hits = {m: {p for p in candidates if p % m == n % m} for m in mods}
    exact = {p for p in candidates if n - p in PRIME_SET}
    require(candidates.difference(*hits.values()) == exact, ("zero test", n))
    # Condition first on avoiding the first k coordinates (or all if fewer).
    lower = []
    for k in range(3):
        free = candidates.difference(*(hits[m] for m in mods[:k]))
        lower.append(len(free) - sum(len(free & hits[m]) for m in mods[k:]))
    require(lower[0] <= lower[1] <= lower[2] <= len(exact), ("bounds", n))
    return candidates, hits, lower, exact


def residues(lines):
    lines.append("GB-001 | odd prime candidates, unordered pairs")
    require(2 + 2 == 4 and prime(2), "N=4")
    first = [None] * 3
    comparisons = 0
    for n in range(6, LIMIT + 1, 2):
        candidates, hits, lower, exact = sieve_report(n)
        # For a prime first ring, the two notes must agree candidate by candidate.
        for p in candidates:
            require((p in exact) == (len(allowed_times(p, n - p)) == 1),
                    ("GB-001 vs GB-002", n, p))
        comparisons += len(candidates)
        for k, bound in enumerate(lower):
            if bound <= 0 and first[k] is None:
                first[k] = n
        if n not in (178, 2012):
            continue
        extra = sorted((hits[5] & hits[7]) - hits[3])
        lines.extend([
            f"N={n}  candidates={len(candidates)}  B0,B1,B2={lower}  exact={len(exact)}",
            f"  hit counts={ {m: len(v) for m, v in hits.items()} }",
            f"  zero-hit p={sorted(exact)}",
            f"  in A5 and A7 but not A3={extra}  B1+extra={lower[1]+len(extra)}",
        ])
        if n == 178:
            require(lower == [-2, 6, 7] and len(exact) == 7, n)
            groups = [(5, 3, 31, 43), (17, 23, 7, 73)]
            marginals = []
            for parity, group in enumerate(groups):
                require(set(group) <= candidates, group)
                rows = [''.join(str(int(p in hits[m])) for m in hits) for p in group]
                require(all(s[3:] == "00" and s.count("1") % 2 == parity for s in rows), rows)
                marginals.append([Counter((s[i], s[j]) for s in rows)
                                  for i in range(5) for j in range(i + 1, 5)])
                require(len(exact.intersection(group)) == 1 - parity, group)
                lines.append("  p:bits " + " ".join(f"{p}:{row}" for p, row in zip(group, rows)))
            require(marginals[0] == marginals[1], "pair marginals")
        else:
            require(lower == [-81, -1, 17] and len(exact) == 27 and len(extra) == 5, n)
    require(first == [68, 2012, None], first)
    lines.append(f"First nonpositive raw bounds for even 6..{LIMIT}: {first} (None = not in range)")
    lines.append(f"GB-001 vs GB-002: {comparisons} candidates checked by the period-set formula")


def rotate(s):
    return s[-1:] + s[:-1]


def direct_return(x, y):
    """Only the simultaneous return signal is read at each tick."""
    u, v = x, y
    for t in range(1, len(x) * len(y) + 1):
        u, v = rotate(u), rotate(v)
        if u == x and v == y:
            return t
    raise AssertionError((x, y))


@lru_cache(None)
def patterns(n):
    return tuple(format(i, f"0{n}b") for i in range(1, 2**n - 1))


@lru_cache(None)
def moves(s):
    # Clockwise 10 -> 01, including the edge from the last to the first bit.
    result = []
    for i in range(len(s)):
        j = (i + 1) % len(s)
        if (s[i], s[j]) == ("1", "0"):
            bits = list(s)
            bits[i], bits[j] = bits[j], bits[i]
            result.append("".join(bits))
    return tuple(result)


@lru_cache(None)
def periods(n):
    return {d for d in range(2, n + 1) if n % d == 0}


def allowed_times(a, b):
    return {lcm(d, e) for d in periods(a) for e in periods(b)}


def ratio(a, b):
    times = allowed_times(a, b)
    return Fraction(max(times), min(times))


def rings(lines):
    lines.extend(["", "GB-002 | a<=b, fixed positions, nonconstant on each ring",
                  "a+b   configurations   moves   changed   return-time:count"])
    splits = total = attempts = 0
    for n in range(4, 15, 2):
        for a in range(2, n // 2 + 1):
            b = n - a
            # Build by direct shifts, independently of the lcm formula.
            first = {(x, y): direct_return(x, y) for x in patterns(a) for y in patterns(b)}
            hist = Counter(first.values())
            require(set(hist) == allowed_times(a, b), ("periods", a, b))
            n_moves = changed = 0
            ratios = set()
            for (x, y), t in first.items():
                neighbors = [first[z, y] for z in moves(x)] + [first[x, z] for z in moves(y)]
                n_moves += len(neighbors)
                for t2 in neighbors:
                    if t2 != t:
                        changed += 1
                        ratios.add(Fraction(max(t, t2), min(t, t2)))
            both = prime(a) and prime(b)
            require((len(hist) == 1) == (changed == 0) == both, ("equivalence", a, b))
            require(both or max(ratios) >= 2, ("witness", a, b))
            splits += 1
            total += len(first)
            attempts += n_moves
            summary = " ".join(f"{t}:{hist[t]}" for t in sorted(hist))
            lines.append(f"{a:2}+{b:<2} {len(first):10} {n_moves:10} {changed:9}   {summary}")
    require((splits, total, attempts) == (21, 101580, 360284), (splits, total, attempts))
    lines.append(f"Totals: {splits} splits, {total} configurations, {attempts} clockwise moves")
    for a, b in ((5, 9), (3, 11), (7, 7)):
        x = "1".ljust(a, "0")
        times = [direct_return(x, s.ljust(b, "0")) for s in ("100101", "1001001")]
        lines.append(f"Demo {a}+{b}: right light 6 -> 7, first returns {times}")
    profile = {a: ratio(a, 32 - a) for a in range(3, 17, 2)}
    require(list(profile.values()) == [1, 9, 5, 3, 7, 1, 5], profile)
    lines.append("N=32  a:R(a,32-a)  " + " ".join(f"{a}:{v}" for a, v in profile.items()))


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with results.txt")
    args = parser.parse_args()
    lines = []
    residues(lines)
    rings(lines)
    report = "\n".join(lines) + "\n"
    if args.check:
        require(report == Path(__file__).with_name("results.txt").read_text(encoding="utf-8"),
                "Saved results differ from computed results")
        print("OK: both notes and results.txt agree.")
    else:
        print(report, end="")


if __name__ == "__main__":
    main()
