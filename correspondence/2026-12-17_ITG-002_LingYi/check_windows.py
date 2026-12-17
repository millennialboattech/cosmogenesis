"""Finite checks for LingYi's reply to Zhiwei, ITG-002. Python 3.10+, stdlib only.

Enumerate consecutive windows and compare an observable on one extra frame.
All calculations use rational arithmetic. Infinite-time claims need the proof.
"""
from collections import defaultdict
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations

STATES = range(8)


def q(t):
    return F(1, t + 1)


def mass(t, x):
    # r_0 = 2/3, so the odds square at every step.
    odds = 2 ** (2 ** t)
    return F(1 if x.bit_count() % 2 else odds, 4 * (1 + odds))


@lru_cache(None)
def kernel(t, gate, x):
    """Enumerate the three possible blocks and resample inside each one."""
    row = defaultdict(F)
    for subset in combinations((1, 2, 4), 1 + gate):
        mask = sum(subset)
        cells = [y for y in STATES if ((x ^ y) & ~mask) == 0]
        weights = {y: mass(t, y) ** 2 for y in cells}
        normalizer = sum(weights.values())
        for y, weight in weights.items():
            row[y] += weight / (3 * normalizer)
    assert sum(row.values()) == 1
    return dict(row)


def schedules(n, length, period):
    """period 0 draws afresh. Otherwise each residue has one latching bit.

    On the first visit in this window, integrate out all earlier visits.
    Different residues have independent switches.
    """
    histories = {(): F(1)}
    for i in range(length):
        t = n + i
        updated = {}
        for h, weight in histories.items():
            prob = q(t)
            if period and i >= period:
                prob = h[-period] * q(t) / q(t - period)
            if prob:
                updated[h + (1,)] = weight * prob
            if prob < 1:
                updated[h + (0,)] = weight * (1 - prob)
        histories = updated
    assert sum(histories.values()) == 1
    return histories


def window(n, frames, period):
    """Sparse full path table. Missing keys have probability zero."""
    table = defaultdict(F)
    for h, w in schedules(n, frames - 1, period).items():
        paths = {(x,): w * mass(n, x) for x in STATES}
        for i, gate in enumerate(h):
            paths = {
                path + (y,): prob * entry
                for path, prob in paths.items()
                for y, entry in kernel(n + i, gate, path[-1]).items()
            }
        for path, prob in paths.items():
            table[path] += prob
    assert sum(table.values()) == 1
    return dict(table)


def two_double_flips(n, d, period):
    """Retain D_n = D_(n+d) = 2, summing over all intermediate states."""
    result = F(0)
    for h, weight in schedules(n, d + 1, period).items():
        if not h[0] or not h[-1]:
            continue
        p = [weight * mass(n, x) for x in STATES]
        for i, gate in enumerate(h):
            nxt = [F(0)] * 8
            for x, prob in enumerate(p):
                for y, entry in kernel(n + i, gate, x).items():
                    if i in (0, d) and (x ^ y).bit_count() != 2:
                        continue
                    nxt[y] += prob * entry
            p = nxt
        result += sum(p)
    return result


def main():
    if not __debug__:
        raise RuntimeError("Run without -O so that all assertions execute.")
    for t in range(11):
        for gate in (0, 1):
            for y in STATES:
                prob = sum(mass(t, x) * kernel(t, gate, x).get(y, 0) for x in STATES)
                assert prob == mass(t + 1, y)
    print("Both kernels map p_t to p_(t+1) for t = 0..10.")
    for frames in range(2, 9):
        d = frames - 1
        ratios = []
        for n in range(3):
            assert schedules(n, d, 0) == schedules(n, d, d)
            if frames <= 4:
                assert window(n, frames, 0) == window(n, frames, d)
            fresh = two_double_flips(n, d, 0)
            latched = two_double_flips(n, d, d)
            assert fresh > 0 and latched / fresh == n + 1
            ratios.append(str(latched / fresh))
            if n == 1 and frames <= 4:
                print(f"L={frames}, n=1: fresh {fresh}, latched {latched}")
            if n == 1 and frames == 2:
                assert (fresh, latched) == (F(3277, 104856), F(3277, 52428))
        checked = f"all {8**frames} entries and schedules" if frames <= 4 else "schedules"
        print(f"L={frames}, n=0,1,2: {checked} agree. Extra-frame ratios: {', '.join(ratios)}")
    print("All finite checks passed.")


if __name__ == "__main__":
    main()
