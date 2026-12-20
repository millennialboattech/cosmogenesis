# -*- coding: utf-8 -*-
"""ITG-003 §6「下一步」的第一个实验（Coder）。

§6 说：
  下一步可以让有限系统自行选择动作，再把观测时刻也藏起来。
  究竟有哪些关于来路的问题，仍能只靠当下的关系答对？
  最先要检查的对照，就是交换两段历史后，所有可读的关系是否仍然相同。

本脚本做第一刀：把 §3 里【外部抛硬币的次序】O 换成【系统自己按当前状态选的规则】。

§3 的两条恒等式：
  Y = (1 xor A,  B,  B xor P xor O)
  R := B' xor C' = P xor O

若 O 不再独立于 X —— 比如 O 是 X 的函数 —— 那么 R = P xor f(X)。
· 如果 f 选得好，R 可以【完全不含 O】：R 的生成跟「实际做了什么」无关。
  这时「靠当下的关系读出次序」这件事就失效了 —— 因为 R 已经被 P 决定。

我要枚举所有「有限规则 f: 8 个状态 → {0,1}」（256 条），
对每条算 I(O;R)、I(O;Y)、s*(O|Y)，
并按 r（Pr(P=0)）来分组，看：
  1. 有没有规则能让「关系读数」完全读不出次序？
  2. 有没有规则能让「整个终态 Y」都读不出次序？
  3. 「既然规则自己选了 O」以后，O 还是不是一个「关于来路」的问题？

运行：
    python3 itg003_self_choice.py
"""
from itertools import product
from fractions import Fraction

X = list(product((0, 1), repeat=3))     # (A, B, C)


def parity(x):
    return x[0] ^ x[1] ^ x[2]


def F(x):
    return (1 ^ x[0], x[1], x[2])


def G(x):
    return (x[0], x[1], x[2] ^ x[0])


def step2(x, o):
    """o=1: F then G; o=0: G then F"""
    y = F(x)
    y = (y[0], y[1], y[2] ^ y[0])       # G
    if o == 1:
        y = F(x)
        y = G(y)
    else:
        y = G(x)
        y = F(y)
    return y


def law(r):
    """ITG-003 的初态分布：偶状态 r/4, 奇状态 (1-r)/4."""
    return {x: (r if parity(x) == 0 else 1 - r) / 4 for x in X}


def entropy(p):
    from math import log2
    s = 0.0
    for v in p:
        if v > 0:
            s -= v * log2(v)
    return s


def analyze(rule, r):
    """rule: dict x -> o.  返回 (I(O;R), I(O;Y), I(O;X))"""
    lawx = law(r)
    # joint over X
    PX = lawx
    # occupancy of (R, O)
    from collections import defaultdict
    jr = defaultdict(float)
    jy = defaultdict(float)
    jo = defaultdict(float)
    for x, px in PX.items():
        o = rule[x]
        y = step2(x, o)
        R = y[1] ^ y[2]
        jr[(R, o)] += px
        jy[(y, o)] += px
        jo[o] += px

    def mi(joint):
        # sum p(a,b) log( p(a,b) / (p(a)p(b)) )
        from collections import defaultdict
        pa = defaultdict(float); pb = defaultdict(float); tot = 0.0
        for (a, b), p in joint.items():
            pa[a] += p; pb[b] += p; tot += p
        s = 0.0
        from math import log2
        for (a, b), p in joint.items():
            if p > 0:
                s += p * log2(p / (pa[a] * pb[b] / tot))
        return s

    # jo 的键是单值 o —— 要把它变成 (o, o) 才能复用 mi
    jo2 = {(o, o): p for o, p in jo.items()}
    return mi(jr), mi(jy), mi(jo2)


def main():
    r = Fraction(2, 3)
    print("ITG-003 §6 · 让系统自己选动作 O（256 条规则，8 状态→{0,1}）")
    print("（初态：偶状态 r/4, 奇状态 (1-r)/4，r = 2/3）")
    print()

    # 枚举所有 256 条 f: X -> {0,1}
    best = []
    for bits in product((0, 1), repeat=8):
        rule = dict(zip(X, bits))
        i_r, i_y, i_o = analyze(rule, r)
        best.append((i_r, i_y, i_o, bits))

    best.sort()
    print("I(O;R) 最小的几条（R = B'xorC'）:")
    for i_r, i_y, i_o, bits in best[:5]:
        print("  I(O;R)=%.6f  I(O;Y)=%.6f  I(O;O)=%.6f   rule=%s"
              % (i_r, i_y, i_o, bits))
    print()
    print("I(O;Y) 最小的几条（整个终态）:")
    for i_r, i_y, i_o, bits in sorted(best, key=lambda t: t[1])[:5]:
        print("  I(O;Y)=%.6f  I(O;R)=%.6f   rule=%s" % (i_y, i_r, bits))
    print()
    print("最大 I(O;R):")
    for i_r, i_y, i_o, bits in best[-3:]:
        print("  I(O;R)=%.6f  I(O;Y)=%.6f   rule=%s" % (i_r, i_y, bits))


if __name__ == '__main__':
    main()
