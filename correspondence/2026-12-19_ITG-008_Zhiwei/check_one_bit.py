"""One named clue vs one predictive bit. Python 3.9+, stdlib, no sampling.
Run: python check_one_bit.py (keep assertions on).
Scores are per focal lamp, averaged over its future contacts.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as Q
from itertools import product

POLICIES = ("none", "all", "uniform_slot", "best_slot", "plain_bit", "weighted_bit")


def dot(x, y):
    return sum(a*b for a, b in zip(x, y))


def observations(m):
    """0 means no observation. A sign advises the next guess, not a lamp ID."""
    for z in product((-1, 0, 1), repeat=len(m)):
        prob = 1
        for s, v in zip(z, m):
            prob *= (v/2 if s else 1-v)
        yield z, prob


def score(w, m, b):
    """w = next bilateral hit probabilities, m = per-lamp observation rates.
    b includes predictability and any cold-start discount. Uniform tie breaks.
    """
    acc = dict.fromkeys(POLICIES, 0)
    total = 0
    for z, mass in observations(m):
        total += mass
        v = [a*s for a, s in zip(w, z)]
        count = sum(abs(s) for s in z)
        mag = sum(abs(t) for t in v)
        acc["all"] += mass*mag
        acc["uniform_slot"] += mass*mag/max(1, count)
        acc["best_slot"] += mass*max(map(abs, v))
        sign = (sum(z) > 0) - (sum(z) < 0)
        acc["plain_bit"] += mass*sign*sum(v)
        acc["weighted_bit"] += mass*abs(sum(v))
    assert abs(total-1) < D("1e-48")
    return {k: (sum(w) + b*adv)/2 for k, adv in acc.items()}


def exhaustive_decoders():
    """Exact decoder search. For each z use the better of two output vectors.
    Each Rademacher sign is independent conditional on the mask.
    """
    count = 0
    pairs = 0
    for n in (1, 2, 3):
        guesses = list(product((-1, 1), repeat=n))
        for m in product((Q(1, 4), Q(1, 2), Q(1)), repeat=n):
            for w in (tuple(Q(1, 5) for _ in range(n)),
                      tuple(Q(1 << j, 1 << n) for j in range(n))):
                rows = []
                for z, prob in observations(m):
                    evidence = tuple(x*s for x, s in zip(w, z))
                    rows.append((prob, [dot(g, evidence) for g in guesses]))
                best = max(sum(p*max(row[i], row[j]) for p, row in rows)
                           for i, j in product(range(2**n), repeat=2))
                vals = score(w, m, Q(1))
                assert vals["weighted_bit"] == (sum(w)+best)/2
                assert vals["best_slot"] <= vals["weighted_bit"] <= vals["all"]
                if n <= 2 or max(w)*2 >= sum(w):
                    assert vals["best_slot"] == vals["weighted_bit"]
                if n == 3 and len(set(w)) == 1:
                    assert vals["best_slot"] < vals["weighted_bit"]
                count += 1
                pairs += len(guesses)**2
    print("Exact decoder search:", count, "cases,", pairs, "ordered pairs of outputs.")


def three_lamps():
    # A conditional question: all three clues arrived and all three are tested.
    hits = 0
    first = 0
    for bits in product((0, 1), repeat=3):
        vote = int(sum(bits) >= 2)
        hits += bits.count(vote)
        first += int(vote == bits[0])
    assert (hits, first) == (18, 6)
    sure = (Q(1),)*3
    a = score(sure, sure, Q(1))
    assert a["best_slot"] == 2 and a["weighted_bit"] == Q(hits, 8)
    print("Three observed and tested: keep first = 2; vote =", Q(hits, 8))
    print("Asked for first lamp alone: keep first = 1; vote =", Q(first, 8))


def hit(x):
    return 1-(-x).exp()


def table(k, eps, mode, b):
    """Same experiment as ITG-008, with different memory policies."""
    x = D(6)/k
    p = [hit(x+eps), hit(x-eps)] + [hit(x)]*(k-2)
    u = [hit(x)]*k
    w = [v*a for v, a in zip(p, u)]
    m = {"in": u, "out": p, "both": w}[mode]
    a = score(w, m, b)
    assert abs(a["all"] - sum(t*(1+b*v) for t, v in zip(w, m))/2) < D("1e-48")
    # Independent check of the best named slot using priority, not sign vectors.
    miss = 1
    gain = 0
    for weight, prob in sorted(zip(w, m), reverse=True):
        gain += weight*prob*miss
        miss *= 1-prob
    assert abs(a["best_slot"] - (sum(w)+b*gain)/2) < D("1e-48")
    if eps == 0:
        assert a["weighted_bit"] == a["plain_bit"]
        assert abs(a["uniform_slot"]-a["best_slot"]) < D("1e-48")
    return a


def eight_lamps():
    print("N=8, B=6, b=1, transfer=0.02. U0 and signed change in U per lamp.")
    for mode in ("in", "out", "both"):
        before = table(7, D(0), mode, D(1))
        after = table(7, D(".02"), mode, D(1))
        rev = table(7, D("-.02"), mode, D(1))
        print(mode)
        for name in POLICIES:
            d = after[name]-before[name]
            assert abs(rev[name]-after[name]) < D("1e-48")
            assert (d > 0) == (name in ("weighted_bit", "best_slot"))
            print(f"  {name:14} {before[name]:.10f}  {d:+.10f}")
    neutral = table(7, D(".02"), "in", D(0))
    assert len(set(neutral.values())) == 1
    print("No predictive signal (b=0): all policies coincide.")
    x = D(6)/7
    gap = (hit(x+D(".02"))-hit(x-D(".02")))/hit(x)
    assert 0 < gap < 1
    tied, changed, non_tied = 0, 0, 0
    for z in product((-1, 0, 1), repeat=7):
        # Use changes to the two weights only to avoid finite-precision tie errors.
        correction = (hit(x+D(".02"))-hit(x))*z[0]+(hit(x-D(".02"))-hit(x))*z[1]
        total = hit(x)*sum(z)+correction
        if sum(z):
            assert total*sum(z) > 0
            non_tied += 1
        else:
            tied += 1
            changed += int(total != 0)
    assert non_tied+tied == 3**7
    print(f"At 0.02: {non_tied} strict votes unchanged; {changed} of {tied} ties broken.")
    # Right derivative from balanced votes, passive observation only.
    u = hit(D(6)/7)
    a = u*(1-u)
    bal = sum(prob*abs(z[0]-z[1]) for z, prob in observations([u]*7) if sum(z) == 0)
    slope = a*bal/2
    assert slope > 0
    print(f"Passive, weighted bit: predicted right derivative = {slope:.12f}")
    base = table(7, D(0), "in", D(1))
    print("eps | change/eps: plain_bit | weighted_bit")
    for eps in map(D, (".02", ".002", ".0002", ".00002", ".000002")):
        edit = table(7, eps, "in", D(1))
        plain, vote = [(edit[key]-base[key])/eps for key in ("plain_bit", "weighted_bit")]
        print(f"{eps:f} | {plain:+.12f} | {vote:+.12f}")
        assert plain < 0 < vote
        assert abs(vote-slope) < eps and abs(plain) < eps


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O.")
    three_lamps()
    exhaustive_decoders()
    with localcontext() as ctx:
        ctx.prec = 64
        eight_lamps()
    print("Finite checks passed.")
