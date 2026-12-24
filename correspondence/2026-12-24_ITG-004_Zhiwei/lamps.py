"""ITG-004. Count labelled equivariant maps and their shape changes.
Python 3.11+, no third-party imports. The optional --coder argument
also checks the two functions in a locally reviewed Coder script.
"""
from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
from itertools import permutations, product
from math import gcd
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
        if blob != '40a236262925e59be6f86644098a98a0f84a2e1a':
            raise ValueError('Recheck source before comparing a different file')
        code = runpy.run_path(str(p))
        # Do not execute the full main blocks (in particular the n=8 brute force).
        log = StringIO()
        with redirect_stdout(log):
            code['analyze'](4)
            for n in (4, 7):
                code['equivariant_rules'](n)
        print(log.getvalue(), end='')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    sys.stdout.reconfigure(encoding='utf-8')
    main()
