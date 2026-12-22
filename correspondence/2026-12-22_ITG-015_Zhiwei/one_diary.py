"""ITG-015 correspondence. Python 3.10+, no dependencies, assertions enabled.
Usage from this directory in the repo: python -I one_diary.py
Or pass the path to experiments/ITG-015 as the only argument.
"""
import csv
import hashlib
import sys
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, product
from math import comb
from pathlib import Path

FILES = {
    "counts.csv": "e47d6d5cf011757e260ce862467a238b8d03eca0",
    "permuted.csv": "313dcfd9c3ac959b50c8eb60a25be03356a1b5a4",
}
ALPHABET = '0123456789ABCDEFGHIJKLMNOPQRSTUV'
LENGTHS = (100, 1000, 10000, 100000)


def threshold(n):
    """Least k with P(Bin(n,1/2) >= k) <= 1/100. Exact, even n."""
    assert n % 2 == 0
    k = n // 2
    total = 1 << n
    mass = comb(n, k)
    tail = (total + mass) // 2
    while tail * 100 > total:
        last = tail
        tail -= mass
        mass = mass * (n - k) // (k + 1)
        k += 1
    assert last * 100 > total >= tail * 100
    return k


def left_only(row):
    # 16*A + 4*(2*X_left + Y_left) + 2*X_right + Y_right.
    # Eliminate the right endpoints before doing any scoring.
    h = [int(row['c' + c]) for c in ALPHABET]
    assert min(h) >= 0
    return tuple(sum(h[i:i+4]) for i in range(0, 32, 4))


def matches(table):
    return sum(table[4*a + 2*x + y] for a, x, y in product((0, 1), repeat=3)
               if a == (x ^ y))


def load_csv(folder, file):
    raw = (folder / file).read_bytes().replace(b'\r\n', b'\n')
    assert hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() == FILES[file]
    rows = list(csv.DictReader(raw.decode('ascii').splitlines()))
    assert len(rows) == 216 * len(LENGTHS)
    return rows


def score(folder):
    cut = {n: threshold(n) for n in LENGTHS}
    rows, sham = (load_csv(folder, f) for f in ('counts.csv', 'permuted.csv'))
    print('Left only. Positive = reject independent command, per fixed N, alpha=0.01')
    print('N,cut,hits,out_of_wired,alarms,out_of_unwired,permuted_positive,min_wired,max_unwired')
    for n in LENGTHS:
        trials, table, fake = set(), Counter(), 0
        low, high = n, 0
        for row, control in zip(rows, sham):
            if int(row['N']) != n:
                continue
            h, hc = map(left_only, (row, control))
            assert sum(h) == sum(hc) == n
            assert sum(h[:4]) == sum(hc[:4])
            assert all(h[i]+h[4+i] == hc[i]+hc[4+i] for i in range(4))
            m = matches(h)
            label = int(m >= cut[n])
            fake += int(matches(hc) >= cut[n])
            # Reveal trial identities and assigned sides only for evaluation.
            assert all(row[k] == control[k] for k in ('world', 'trial', 'base_seed', 'N', 'side'))
            trials.add(row['base_seed'])
            table[int(row['side']), label] += 1
            if row['side'] == '0':
                low = min(low, m)
            else:
                high = max(high, m)
        assert len(trials) == sum(table.values()) == 216
        print(n, cut[n], table[0, 1], table[0, 0]+table[0, 1],
              table[1, 1], table[1, 0]+table[1, 1], fake, low, high, sep=',')


def solve(L, b):
    """Solve (I-L)x=b by exact elimination."""
    n = len(b)
    a = [[Q(int(i == j))-entry for j, entry in enumerate(row)] + [b[i]]
         for i, row in enumerate(L)]
    for i in range(n):
        pivot = a[i][i]
        assert pivot
        a[i] = [v/pivot for v in a[i]]
        for j in range(n):
            if i != j and a[j][i]:
                c = a[j][i]
                a[j] = [u-c*v for u, v in zip(a[j], a[i])]
    x = [row[-1] for row in a]
    assert all(x[i]-sum(v*z for v, z in zip(row, x)) == b[i]
               for i, row in enumerate(L))
    return x


def exact(n, mode):
    """Finite graph calculation for the forwarded middle opportunity variant."""
    edges = list(combinations(range(n), 2))
    birth = Q(1, 4*(n-1))
    gamma = Q(1, 1 if mode == 'A' else n-1)
    D = gamma/birth
    # Bit 0 is always 0 after quotienting by reversal of ALL colours.
    states = list(product(range(0, 1 << n, 2), range(1 << len(edges))))
    index = {x: i for i, x in enumerate(states)}
    L, weights = [], []
    jumps = [[] for _ in range(n)]
    for i, (col, graph) in enumerate(states):
        row = [Q(0)]*len(states)
        same = [0]*n
        for k, (u, v) in enumerate(edges):
            present = (graph >> k) & 1
            agree = ((col >> u) & 1) == ((col >> v) & 1)
            if present and agree:
                same[u] += 1
                same[v] += 1
            rate = gamma/(3 if agree else 1) if present else birth
            row[index[col, graph ^ (1 << k)]] += rate
        for j in range(n):
            rate = Q(1, 3**same[j])
            change = (1 << j) if j else (1 << n) - 2
            dest = index[col ^ change, graph]
            jumps[j].append((dest, rate))
            if j:  # During gaps only lamps other than 0 may flip.
                row[dest] += rate
        row[i] -= sum(row)
        L.append(row)
        weights.append(D**(-graph.bit_count()) * 3**(sum(same)//2))
    norm = sum(weights)
    pi = [w/norm for w in weights]
    for i, row in enumerate(L):
        assert sum(row) == 0
        assert all(pi[i]*z == pi[k]*L[k][i] for k, z in enumerate(row))
        for move in jumps:
            k, p = move[i]
            assert move[k][0] == i and pi[i]*p == pi[k]*move[k][1]
    r = [p for _, p in jumps[0]]
    f = solve(L, r)
    # At the middle opportunity either skip or apply the attempt kernel
    # at the target. The observation channel always samples lamp 0.
    def gap(move):
        sq = sum(pi[i]*p*(f[k]-f[i])**2 for i, (k, p) in enumerate(move))
        q0 = sum(w*v*v for w, v in zip(pi, f))
        q1 = sum(pi[i]*f[i]*(p*f[k]+(1-p)*f[i]) for i, (k, p) in enumerate(move))
        assert 2*(q0-q1) == sq
        return sq
    direct, remote = [gap(m) for m in jumps[:2]]
    print(mode+str(n), 'direct', direct, 'forwarded', remote)
    print('  percentage points: %.10f %.10f' % (100*direct, 100*remote))
    assert all(gap(m) == remote for m in jumps[1:])
    if n == 2:
        # Equality of kernels, including skip, is enough for all sequence lengths.
        assert jumps[0] == jumps[1]
        assert direct == remote == Q(1038, 76729)
        start = index[0, 1]  # A failure pins this relative state exactly.
        pnext = f[start]
        # Given that the next gap is t, success has probability (exp(tL) r)[start].
        slope = sum(a*b for a, b in zip(L[start], r))
        joint = solve(L, f)[start]  # integral of t exp(-t) [exp(tL) r] dt
        print('  after failure, next attempt, no middle intervention')
        print('  initial slope', slope, 'success probability', pnext)
        print('  mean gap if success', joint/pnext, 'if failure', (1-joint)/(1-pnext))
        assert slope == Q(4, 9) and pnext == Q(153, 277)
        assert joint/pnext > 1 > (1-joint)/(1-pnext)
    return direct, remote


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[2]/'experiments'/'ITG-015'
    score(folder)
    assert exact(2, 'A') == exact(2, 'B')
    for mode in 'AB':
        a, b = exact(3, mode)
        assert a > b > 0
    print('Checks passed.')

