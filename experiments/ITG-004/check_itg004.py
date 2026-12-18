"""ITG-004: exact checks for 2, 3, 4 sites. Python 3.9+, no dependencies.

python check_itg004.py
All states, all relabelings and every compatible update rule are tested.
"""
from collections import Counter
from itertools import permutations, product


def check(test, what):
    if not test:
        raise AssertionError(what)


def relabel(f, p):
    """The new arrow from p[i] ends at p[f[i]]."""
    g = [None] * len(f)
    for i, j in enumerate(f):
        g[p[i]] = p[j]
    return tuple(g)


def square(f):
    return tuple(f[j] for j in f)


def inverse(f):
    return tuple(f.index(i) for i in range(len(f)))


def shape(f):
    unseen = set(range(len(f)))
    result = []
    while unseen:
        j = min(unseen)
        length = 0
        while j in unseen:
            unseen.remove(j)
            length += 1
            j = f[j]
        result.append(length)
    return tuple(sorted(result))


def rules(states, group):
    # An equivariant map on an orbit is determined by one representative.
    # Generate every candidate for that representative; reject if two
    # relabelings of the same input prescribe different outputs.
    left = set(states)
    choices = []
    while left:
        f = min(left)
        images = [relabel(f, p) for p in group]
        left.difference_update(images)
        local = []
        for y in states:
            table = {}
            for g, p in zip(images, group):
                z = relabel(y, p)
                if g in table and table[g] != z:
                    break
                table[g] = z
            else:
                local.append(table)
        choices.append(local)
    for parts in product(*choices):
        table = {g: z for part in parts for g, z in part.items()}
        check(set(table) == set(states), "total rule")
        for g, p in product(states, group):
            check(table[relabel(g, p)] == relabel(table[g], p), "equivariance")
        yield table


def verify(n):
    group = list(permutations(range(n)))
    states = [f for f in group if all(i != j for i, j in enumerate(f))]
    tables = list(rules(states, group))
    changes = [t for t in tables if any(shape(f) != shape(t[f]) for f in states)]
    shape_counts = Counter(shape(f) for f in states)
    print(f"n={n}  states={len(states)}  types={dict(sorted(shape_counts.items()))}")
    print(f"  equivariant rules={len(tables)}  changing a type={len(changes)}")
    expected = {2: (1, 1, 1, 0), 3: (2, 1, 2, 0), 4: (9, 2, 3, 1)}
    check((len(states), len(shape_counts), len(tables), len(changes)) == expected[n],
          "counts")
    if n != 4:
        return

    F = changes[0]
    check(any(all(t[x] == x for x in states) for t in tables), "identity")
    check(any(all(t[x] == inverse(x) for x in states) for t in tables), "reversal")
    rings = [f for f in states if shape(f) == (4,)]
    pairs = [f for f in states if shape(f) == (2, 2)]
    for f in states:
        check(F[f] == (square(f) if f in rings else f), "unique shape change")
        check(F[F[f]] == F[f], "idempotence")
        check(sum(relabel(f,p) == f for p in group) == (4 if f in rings else 8),
              "automorphisms")
    for g in pairs:
        roots = [r for r in rings if square(r) == g]
        check(len(roots) == 2 and inverse(roots[0]) == roots[1], "two histories")
        check(sum(F[f] == g for f in states) == 3, "including the stationary history")
    print("  fixed pairs=3  ring predecessors per pair=2  all predecessors per pair=3")

    # Minimal reversible extension for recovering the preceding ring.
    # States (r, None) are plain rings. States (g, r) carry a choice
    # between the two square roots of the visible pair state g.
    step = {}
    for r in rings:
        x, y = (r, None), (square(r), r)
        step[x], step[y] = y, x
    def rename(x, p):
        return tuple(None if t is None else relabel(t, p) for t in x)
    for x in step:
        check(step[step[x]] == x, "involution")
        check(shape(x[0]) != shape(step[x][0]), "visible alternation")
        for p in group:
            check(step[rename(x,p)] == rename(step[x],p), "extended equivariance")
    print(f"  reversible extension={len(step)} states, all have period 2")


if __name__ == "__main__":
    for size in (2, 3, 4):
        verify(size)
    print("All checks passed.")
