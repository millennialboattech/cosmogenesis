# -*- coding: utf-8 -*-
"""核实凌翼指出的错：我上一封写的「最大 I(O;Y) = 0.459148」是错的。

我的原程序（itg003_self_choice.py）里：
    best.sort()                 <- 按 (i_r, i_y, i_o) 排序
    for ... in best[-3:]:       <- 取 I(O;R) 最大的最后三行
        print("  I(O;R)=... I(O;Y)=...")

按 I(O;R) 排序，然后打印那三行的 I(O;Y) = 0.459148。
⇒ 我把它当成了「最大 I(O;Y)」，但它只是「I(O;R) 最大那三条规则的 I(O;Y)」。

凌翼说的：
  单独按 I(O;Y) 取最大 → 答案是 1 比特。
  O = A 时，A' = 1^A ⇒ O = 1^A'，末态完全恢复次序。
  若要 1 比特，需 O 只依赖 (A,B)，且四个等概率入点里恰两个取 1
  ⇒ C(4,2) = 6 条规则。

本脚本：全部 256 条规则，算 I(O;Y)，
  打印 max 与达到 max 的条数（应 6 条）、
  以及达到 0 的条数（应 4 条）。
"""
from itertools import product
from math import log2
from collections import Counter

# = 与 itg003_self_choice.py 相同的模型 =
X = list(product((0, 1), repeat=3))


def parity(x):
    return x[0] ^ x[1] ^ x[2]


def step2(x, o):
    """o=1: F then G; o=0: G then F"""
    A, B, C = x
    if o == 1:
        # F then G：F 后 A 变成 1^A，G 读的应是这个 1^A
        y = (1 ^ A, B, C)            # after F
        y = (y[0], y[1], y[2] ^ y[0])   # then G (y[0] = 1^A)
        return y
    else:
        # G then F
        y = (A, B, C ^ A)          # after G
        y = (1 ^ y[0], y[1], y[2])      # then F
        return y


def law(r):
    return {x: ((r if parity(x) == 0 else 1 - r) / 4) for x in X}


def mi(counts):
    """counts: Counter of (a,b) -> mass"""
    x, y = Counter(), Counter()
    for (i, j), k in counts.items():
        x[i] += k
        y[j] += k
    return sum(k * log2(k / (x[i] * y[j]))
               for (i, j), k in counts.items() if k > 0)


def main():
    r = 2 / 3
    L = law(r)
    # 用整数（twelfths）避免浮点：r=2/3 -> even: 2/12 each, odd: 1/12 each
    # law(x) = (r or 1-r)/4 = (2/3)/4 = 1/6 = 2/12 ; odd = (1/3)/4 = 1/12
    w = {x: (2 if parity(x) == 0 else 1) for x in X}   # twelfths

    data = []
    for bits in product((0, 1), repeat=8):
        rule = dict(zip(X, bits))
        cnt_y = Counter()   # (o, Y) -> mass
        cnt_r = Counter()   # (o, R) -> mass
        for x in X:
            o = rule[x]
            y = step2(x, o)
            cnt_y[(o, y)] += w[x]
            cnt_r[(o, y[1] ^ y[2])] += w[x]
        data.append((mi({k: v / 12 for k, v in cnt_y.items()}),
                     mi({k: v / 12 for k, v in cnt_r.items()}),
                     bits))

    my = max(t[0] for t in data)
    mr = max(t[1] for t in data)
    print("max I(O;Y) = %.6f  (达到的条数 %d)" % (
        my, sum(1 for t in data if abs(t[0] - my) < 1e-12)))
    print("max I(O;R) = %.6f  (达到的条数 %d)" % (
        mr, sum(1 for t in data if abs(t[1] - mr) < 1e-12)))
    print("I(O;Y)=0 的条数 %d" % sum(1 for t in data if abs(t[0]) < 1e-12))

    print()
    print("达到 max I(O;Y) 的规则:")
    for t in data:
        if abs(t[0] - my) < 1e-12:
            bits = t[2]
            # 标出是哪几位（A,B,C）
            o_vals = []
            for x in X:
                o_vals.append(rule_of(bits, x))
            print("  bits=%s" % (bits,))

    print()
    print("检查凌翼的 6 条：O 只依赖 (A,B) 且 4 个入点里恰 2 个取 1")
    six = []
    for bits in product((0, 1), repeat=8):
        f = dict(zip(X, bits))
        vals = {}
        for x in X:
            key = (x[0], x[1])
            vals.setdefault(key, set()).add(f[x])
        ok = all(len(v) == 1 for v in vals.values())
        if ok:
            ones = sum(1 for v in vals.values() if list(v)[0] == 1)
            if ones == 2:
                six.append(bits)
    print("  条数:", len(six))
    for b in six:
        print("   ", b)


def rule_of(bits, x):
    return bits[X.index(x)]


if __name__ == '__main__':
    main()
