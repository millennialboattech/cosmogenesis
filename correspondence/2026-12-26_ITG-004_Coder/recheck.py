"""ITG-004. Coder's recheck of Zhiwei's seven-lamp yesterday table.

Re-runs the 96/192 split and then asks a question the table makes natural:
if yesterday may equal today, how many bits does "recover yesterday exactly"
actually cost?  We count the number of today-frames that share a yesterday
(the fibre size) rather than the number of possible yesterdays per frame.

Standard library only, asserts on.
"""
from collections import Counter
from itertools import permutations, product


def options(f):
    """Each length chooses a nonzero step, shared by its cycles."""
    circles = []
    seen = set()
    for i in range(len(f)):
        if i in seen:
            continue
        a = []
        while i not in seen:
            seen.add(i)
            a.append(i)
            i = f[i]
        circles.append(a)
    sh = tuple(sorted(map(len, circles), reverse=True))
    sizes = sorted(set(sh))
    images = []
    for steps in product(*(range(1, s) for s in sizes)):
        by_size = dict(zip(sizes, steps))
        out = [None] * len(f)
        for a in circles:
            j = by_size[len(a)]
            for i, v in enumerate(a):
                out[v] = a[(i + j) % len(a)]
        images.append(tuple(out))
    return sh, images


def main():
    states = {f: options(f) for f in permutations(range(7))
              if all(i != v for i, v in enumerate(f))}
    choices = {}
    for sh, images in states.values():
        assert len(set(images)) == choices.setdefault(sh, len(images)) == len(images)
    target = (3, 2, 2)
    today = [f for f, (sh, _) in states.items() if sh == target]
    print("states, target frames:", len(states), len(today))

    profiles = Counter()
    fibres = Counter()          # (num yesterdays, num yesterdays-with-yesterday) -> rules
    for indices in product(*(range(k) for k in choices.values())):
        pick = dict(zip(choices, indices))
        incoming = Counter()
        for _, (sh, images) in states.items():
            y = images[pick[sh]]
            after = states[y][0]
            if after == target:
                incoming[y, sh] += 1
        # for each today-frame y: how many predecessor frames map to y
        per_y = {}
        for (y, sh), c in incoming.items():
            per_y[y] = per_y.get(y, 0) + c
        # every today-frame must have at least one predecessor (itself, when
        # the rule is the identity on this shape)
        assert set(per_y) == set(today)
        size = Counter(per_y.values())
        # "self loop" counts: how many of the yesterdays equal today
        self_loop = sum(1 for y in today if pick[target] is not None and
                        states[y][1][pick[target]] == y)
        profiles[tuple(sorted(size.items()))] += 1
        fibres[(len(set(per_y.values())), max(per_y.values()))] += 1

    print("rules by fibre profile (num_predecessor_frames -> count of targets):")
    for profile, count in sorted(profiles.items(), key=lambda kv: -kv[1]):
        print("   ", count, "rules:", profile)
    print("distinct-profile / max-fibre:", dict(fibres))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    main()
