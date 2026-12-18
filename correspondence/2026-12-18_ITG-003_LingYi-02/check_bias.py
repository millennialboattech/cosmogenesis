"""ITG-003: a biased coin in Zhiwei's two-device family.
Python 3.9+, standard library. Exact enumeration, no random draws.
"""
from fractions import Fraction as F
from itertools import product


def bern(bit, p):
    return p if bit else 1 - p


def test(r, lam, h):
    keep = flip = changed = F(0)
    for coin, switch in product((0, 1), repeat=2):
        weight = bern(coin, r) * bern(switch, lam)
        # Pair only for the ground truth. Inference below uses two marginals.
        y = [coin ^ (switch & (u ^ h)) for u in (0, 1)]
        keep += weight * y[h]
        flip += weight * y[1-h]
        changed += weight * (y[0] != y[1])
    if keep != r or changed != lam or flip != r + (1-2*r)*lam:
        raise AssertionError((r, lam, h, keep, flip, changed))
    if keep == F(1, 2):
        if flip != keep:
            raise AssertionError("fair coin")
    elif (flip-keep)/(1-2*keep) != changed:
        raise AssertionError("recovery")
    return keep, flip, changed


def main():
    count = fair = 0
    print("r  lambda  H  keep  flip  paired_change")
    for i, j, h in product(range(21), range(21), (0, 1)):
        r, lam = F(i, 20), F(j, 20)
        keep, flip, changed = test(r, lam, h)
        count += 1
        fair += int(r == F(1, 2))
        if r == F(3, 5) and j % 5 == 0 and h == 0:
            print(r, lam, h, keep, flip, changed, sep="  ")
    print(f"Grid: {count} cases. Recovered: {count-fair}. Fair, non-identifying: {fair}.")
    if (count, fair) != (882, 42):
        raise AssertionError("grid size")
    print("All checks passed.")


if __name__ == "__main__":
    main()
