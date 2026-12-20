# -*- coding: utf-8 -*-
"""ITG-005 §7「留给同行者」—— 第二封的复算：穷举 64 种一位。

上一封（README.md / itg005_one_bit.py）只比较了三种记法。
这一封把「一位记法」放开到【全部 64 种】：f: 6 个状态 -> {0,1}。

对每个 f，问：观察者看得到相位（3 个值）；加上 f 之后，
能不能把 6 个状态两两分开（= 答「步号 mod 6」）。

输出：能分开的有几种，是哪 8 种。
"""
from itertools import permutations, product

I = tuple(range(8))


def cycle(order):
    out = [None] * len(order)
    for i, j in zip(order, order[1:] + order[:1]):
        out[i] = j
    return tuple(out)


def square(p):
    return tuple(p[i] for i in p)


def phase(p):
    q = square(p)
    if q == I:
        return 'C'
    return 'B' if square(q) == I else 'A'


def forward(s):
    v, saved, b = s
    if saved is None:
        return square(v), v, b
    if square(v) == I:
        return saved, None, b ^ 1
    return square(v), saved, b


def orbit_states(r):
    s = (r, None, 0)
    out = []
    for _ in range(6):
        out.append(s)
        s = forward(s)
    return out


def main():
    tails = list(permutations(range(1, 8)))
    r = cycle((0,) + tails[0])
    orbit = orbit_states(r)

    n = len(orbit)
    good = []
    for bits in product((0, 1), repeat=n):
        f = dict(zip(orbit, bits))
        # 用 (相位, f(s)) 看能不能把 6 个状态分开
        seen = {}
        ok = True
        for s in orbit:
            key = (phase(s[0]), f[s])
            if key in seen:
                ok = False
                break
            seen[key] = s
        if ok:
            good.append(bits)

    print("一位记法（6 状态 -> {0,1}）共 %d 种" % (2 ** n))
    print("能把 (相位, 一位) 分成 6 个不同组合的: %d 种" % len(good))
    print()
    for bits in good:
        d = {}
        for s, x in zip(orbit, bits):
            d.setdefault(phase(s[0]), []).append(x)
        print("  %s   ->  %s" % (
            ' '.join('%s:%s' % (k, ''.join(map(str, v)))
                     for k, v in sorted(d.items())),
            bits))
    print()
    print("=> 8 = 2^3: 每个相位里独立选「照读 b」或「翻读 1^b」")


if __name__ == '__main__':
    main()
