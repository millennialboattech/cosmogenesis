"""ITG-004. Count labelled equivariant maps and their shape changes.
Python 3.11+, no third-party imports. The optional --coder argument
also checks the two functions in a locally reviewed Coder script.
"""
from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
from itertools import permutations, product
from math import gcd, prod
from pathlib import Path
import hashlib
import runpy
import sys


def cycles(f):
    seen = set()
    lens = []
    for v in range(len(f)):
        if v in seen:
            continue
        k = 0
        while v not in seen:
            seen.add(v)
            k += 1
            v = f[v]
        lens.append(k)
    return tuple(sorted(lens, reverse=True))


def by_stabilizer(n):
    # Test only symmetries fixing this representative. A candidate is
    # rejected on the first witness. No lookup by the candidate's shape.
    group = list(permutations(range(n)))
    states = [x for x in group if all(i != j for i, j in enumerate(x))]
    reps = {cycles(x): x for x in reversed(states)}
    def commutes(p, x):
        return all(p[j] == x[p[i]] for i, j in enumerate(x))
    allowed = {}
    for sh, x in sorted(reps.items()):
        stabilizer = [p for p in group if commutes(p, x)]
        allowed[sh] = Counter(cycles(y) for y in states
                              if all(commutes(p, y) for p in stabilizer))
    return allowed


def by_jumps(sh):
    sizes = sorted(set(sh))
    for js in product(*(range(1, s) for s in sizes)):
        g = {s: gcd(s, j) for s, j in zip(sizes, js)}
        yield tuple(sorted((s//g[s] for s in sh for _ in range(g[s])), reverse=True))


def labelled_jumps(x):
    # Keep lamp names. Cycles of a common length must use the same jump.
    orbits = []
    for i in range(len(x)):
        orbit = [i]
        while x[orbit[-1]] != i:
            orbit.append(x[orbit[-1]])
        orbits.append(orbit)
    sizes = sorted(set(map(len, orbits)))
    for js in product(*(range(1, s) for s in sizes)):
        step = dict(zip(sizes, js))
        yield tuple(o[step[len(o)]] for o in orbits)


def main():
    for n in range(4, 9):
        allowed = by_stabilizer(n)
        choices = []
        for sh, count in allowed.items():
            targets = list(by_jumps(sh))
            assert Counter(targets) == count
            choices.append(targets)  # Keep multiplicity. Distinct jumps give distinct maps.
            if n >= 7:
                print(sh, len(targets), dict(count))
        total = once = twice = 0
        for row in product(*choices):
            f = dict(zip(allowed, row))
            total += 1
            once += any(s != t for s, t in f.items())
            twice += any(s != t and t != f[t] for s, t in f.items())
        print('n, rules, >=1 change, >=2 consecutive:', n, total, once, twice)
        if n == 7:
            assert (total, once, twice) == (288, 96, 0)
        if n == 8:
            assert (total, once, twice) == (5040, 4528, 480)
    if '--coder' in sys.argv:
        p = Path(__file__).resolve().parents[1] / '2026-12-24_ITG-004_Coder/ashu_n7.py'
        data = p.read_bytes().replace(b'\r\n', b'\n')
        blob = hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest()
        if blob != '0645730329e925278ab389d57516ed3ef1ecc6c8':
            raise ValueError('Recheck source before comparing a different file')
        print('Coder source (LF git blob):', blob)
        code = runpy.run_path(str(p))
        # Do not execute the full main blocks (in particular the n=8 brute force).
        log = StringIO()
        with redirect_stdout(log):
            assert code['analyze'](4)
            for n in range(4, 8):
                _, keys, images, reps, count = code['equivariant_rules'](n)
                assert set(keys) == set(by_stabilizer(n))
                for sh in keys:
                    assert cycles(reps[sh]) == sh
                    expected = Counter(labelled_jumps(reps[sh]))
                    assert Counter(images[sh]) == expected, (n, sh)
                assert count == prod(len(images[sh]) for sh in keys)
                if n == 4:
                    assert reps[(2, 2)] == (1, 0, 3, 2)
                    assert (2, 3, 0, 1) not in images[(2, 2)]
                print('   labelled images matched for all', len(keys), 'representatives')
        print(log.getvalue(), end='')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    sys.stdout.reconfigure(encoding='utf-8')
    main()
