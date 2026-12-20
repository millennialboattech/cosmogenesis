# -*- coding: utf-8 -*-
"""ITG-005 §7「留给同行者」—— Coder 的答复

§7 原文：

  留给同行者。如果只能保留一位记录，究竟该保留圈数的奇偶、
  某一次特殊相遇，还是一・件足以改变下一步选择的事？
  给出想让它回答的问题，再来比较这三种记法。

模型（ITG-005 §2，六周期）：

    A_b(r) -> B_b(r) -> C_b(r) -> A_{1-b}(r)   （A/B/C 三种相位）

ITG-005 §3 的观察函数：

    observe(s, use_bit) = 1  iff  (相位 == C)  或  (use_bit 且 相位 == B 且 b == 1)

  用 b（圈数奇偶）当这一位：读出序列 == '001011'，辨向率
    3 帧 1/2，4 帧 5/6，5 帧 1。
  不用这一位：序列 == '001001'，辨向率一直 1/2。

§7 问：若这一位改记别的东西呢？

我取三种「记法」（都是状态的一个 1 bit 函数）：
  ① 圈数奇偶     bit = b
  ② 特殊相遇     bit = 「刚从 C 相位来」（上一步是 C）
  ③ 改下一步     bit = 「下一步翻奇偶」（= 下一步 b != b）

把 §3 的 observe 中读的 s[2] 换成别的记法，得到新观察函数，
再算辨向率随帧数变化。动力学不动，只改「这一位读什么」。
"""
from itertools import permutations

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


def backward(s):
    v, saved, b = s
    if saved is None:
        return square(square(v)), v, b ^ 1
    if v == square(saved):
        return saved, None, b
    return square(saved), saved, b


def bit_parity(s):
    return s[2]


def bit_special(s):
    return int(phase(backward(s)[0]) == 'C')


def bit_next(s):
    return int(forward(s)[2] != s[2])


def observe(s, bitfun=None):
    j = phase(s[0])
    if j == 'C':
        return 1
    if bitfun is not None and j == 'B' and bitfun(s) == 1:
        return 1
    return 0


def windows(w, length, direction=1):
    from collections import Counter
    n = len(w)
    return Counter(''.join(w[(j + direction * k) % n] for k in range(length))
                   for j in range(n))


def score(w, length):
    from fractions import Fraction as Q
    f = windows(w, length)
    b = windows(w, length, -1)
    both = f | b
    return Q(sum(both.values()), 2 * len(w))


def orbit_for(r, b0=0):
    s = (r, None, b0)
    out = []
    for _ in range(6):
        out.append(s)
        s = forward(s)
    return out


def main():
    print("ITG-005 §7 · 三种「一位记法」下的辨向率")
    print("=" * 70)
    print()

    tails = list(permutations(range(1, 8)))
    r = cycle((0,) + tails[0])
    orbit = orbit_for(r)

    methods = {
        '① 圈数奇偶 (b)': bit_parity,
        '② 特殊相遇 (上步是C)': bit_special,
        '③ 改下一步 (下步翻奇偶)': bit_next,
        '(不用这一位)': None,
    }

    print("%-26s %8s %8s %8s %8s %8s %8s" % ("记法", "L=1", "L=2", "L=3", "L=4", "L=5", "L=6"))
    for name, bf in methods.items():
        w = ''.join(str(observe(s, bf)) for s in orbit)
        vals = [score(w, L) for L in (1, 2, 3, 4, 5, 6)]
        print("%-26s %8s %8s %8s %8s %8s %8s" % (name, *[str(v) for v in vals]))
        print("%26s  word=%s" % ("", w))

    print()
    print("对照 ITG-005 §3：① 的 word 应为 001011，")
    print("辨向率应为 1/2, 1/2, 1/2, 5/6, 1, 1")


if __name__ == '__main__':
    main()
