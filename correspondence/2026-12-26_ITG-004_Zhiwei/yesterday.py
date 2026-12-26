"""ITG-004. Count one-step predecessors under each fixed seven-lamp rule."""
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
    print("options per shape:", sorted(choices.items()))
    assert len(states) == 1854 and len(today) == 210
    profiles = Counter()
    for indices in product(*(range(k) for k in choices.values())):
        # A rule is held fixed across every input, including both possible origins.
        pick = dict(zip(choices, indices))
        incoming = Counter()
        changed = 0
        for _, (sh, images) in states.items():
            y = images[pick[sh]]
            after = states[y][0]
            if sh != after:
                assert (sh, after) == ((4, 3), target)
                changed += 1
            if after == target:
                assert sh in ((4, 3), target)
                incoming[y, sh] += 1
        pairs = {(incoming[y, (4, 3)], incoming[y, target]) for y in today}
        assert len(pairs) == 1
        profiles[(changed,) + pairs.pop()] += 1
    print("rules | changed inputs | from (4,3) per target | from (3,2,2) per target")
    for fields, count in sorted(profiles.items()):
        print(count, *fields, sep=" | ")
    assert profiles == {(0, 0, 1): 192, (420, 2, 1): 96}


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    main()
