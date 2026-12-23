"""An exact four-state check, separate from both Monte Carlo programs."""
from fractions import Fraction as F
from itertools import product
from math import log2

S = range(4)
D = (0, 1)
# high bit = edge, low bit = different colours
pi = [F(n, 12) for n in (4, 4, 3, 1)]
r = [F(1), F(1), F(1, 3), F(1)]
edge = [F(1, 4), F(1, 4), F(1, 3), F(1)]


def gap():
    # Invert I-L with exact row operations.
    a = [[F(i == j) for j in S]*2 for i in S]
    for i in S:
        a[i][i] += r[i]+edge[i]
        a[i][i ^ 1] -= r[i]
        a[i][i ^ 2] -= edge[i]
    for i in S:
        a[i] = [x/a[i][i] for x in a[i]]
        for j in S:
            if i != j:
                a[j] = [v-a[j][i]*w for v, w in zip(a[j], a[i])]
    g = [row[4:] for row in a]
    for i in S:
        assert sum(g[i]) == 1 and min(g[i]) > 0
        for j in S:
            assert pi[i]*g[i][j] == pi[j]*g[j][i]
            assert ((1+r[i]+edge[i])*g[i][j] - r[i]*g[i ^ 1][j]
                    - edge[i]*g[i ^ 2][j]) == int(i == j)
    return g


G = gap()


def law(target, window):
    h = {a: F(0) for a in product(D, repeat=3)}
    for i, x, j, b, k, y in product(S, D, S, D, S, D):
        p = pi[i]*(r[i] if x else 1-r[i])*G[i ^ x][j]
        p *= (r[j] if b else 1-r[j])*G[j ^ b][k]
        p *= r[k] if y else 1-r[k]
        # Parity of the two background gaps comes only from lamp 1.
        background = (i ^ x ^ j ^ (j ^ b) ^ k) & 1
        z = b*int(target == window) ^ (window*background)
        h[x, z, y] += p
    assert sum(h.values()) == 1
    return h


def info(h):
    def marginal(i, j=None, k=None):
        return sum(p for (x, z, y), p in h.items()
                   if i == x and j in (z, None) and k in (y, None))
    return sum(float(p)*log2(p*marginal(x)/(marginal(x, z)*marginal(x, None, y)))
               for (x, z, y), p in h.items() if p)


def main():
    print('Wide: window target P(Z=1) decimal I(Y;Z|X) in bits per observation')
    for window, target in product(D, repeat=2):
        h = law(target, window)
        rate = sum(h[x, 1, y] for x, y in product(D, repeat=2))
        print(window, target, rate, '%.8f %.8f' % (rate, info(h)))
        if window == target == 0:
            assert sum(h[1, z, 1] for z in D) == F(164558, 230187)
            for x, den, cond in [(0, F(1, 6), F(153, 277)),
                                 (1, F(5, 6), F(1232, 1385))]:
                assert sum(h[x, 1, y] for y in D) == den*cond
                assert h[x, 0, 1] == den*(1-cond)*F(153, 277)
    q = [sum(G[i][j]*G[j][k] for j, k in product(S, repeat=2) if (k ^ i) & 1)
         for i in S]
    print('Rest: P(other lamp changed | state after X) =', *map(str, q))
    print('Minimum', min(q), float(min(q)))
    print('Conditional upper bound on 8 silent probes', float((1-min(q))**8))
    assert min(q) > 0


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main()
