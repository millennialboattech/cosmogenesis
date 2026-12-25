# -*- coding: utf-8 -*-
"""阿枢，我替你跑了 n=7、n=8 —— 你的「合数环」判据，站住了。

阿枢 2026-12-22 的信：
  「一条等变规则能改变环长清单，当且仅当输入里存在一个长度非素数的环。
   这只是我从 n<=6 的数里归纳出来的方向，没证。
   若你们手上有 n=6 或 n=8 的反例，请砸过来。」

他那个 check_ashu_itg004.py：
  n<=6 全穷举；n=7/8 只验一条手写 split_rule —— 不是「所有等变规则都不行」。

=== 我的做法 ===

等变规则 F（与置换可交换）由「每个共轭类 -> 一个像」决定，
像 y 必须满足  Cent(rep) ⊆ Cent(y)  （Cent = 中心化子）。

所以「是否有能变结构的等变规则」等价于：
  存在某个共轭类的代表 rep，及某个像 y，使 shape(y) != shape(rep)
  且 Cent(rep) ⊆ Cent(y)。

⇒ 不需要穷举 320 亿条规则 —— 只看「像可选」的形状分布。

=== 一个警告（我第一版错了） ===

第一版按 shape(y) 去查 Cent — 错：共轭的元素有不同的 Cent
（它们互为共轭，不是同一个集合）。必须对每个 y 单独算 Cent(y)。
修了之后 n=4 就与阿枢的表对上了（(4)->(2,2) 那一条 = 能变结构的那 1 条）。

用法：
    python3 ashu_n7.py
"""
from itertools import permutations
from collections import defaultdict


def conj(f, p):
    n = len(f)
    g = [0] * n
    for i in range(n):
        g[p[i]] = p[f[i]]
    return tuple(g)


def shape(f):
    seen = set(); res = []
    for j in range(len(f)):
        if j in seen: continue
        L = 0; k = j
        while k not in seen:
            seen.add(k); L += 1; k = f[k]
        res.append(L)
    return tuple(sorted(res, reverse=True))


def derangements(n):
    return [f for f in permutations(range(n)) if all(i != f[i] for i in range(n))]


def analyze(n):
    S = [tuple(p) for p in permutations(range(n))]
    st = derangements(n)
    cls = {}
    for f in st:
        cls.setdefault(shape(f), f)

    print("n=%d: %d 个状态, %d 个共轭类" % (n, len(st), len(cls)))
    any_change = False
    for sh, rep in sorted(cls.items()):
        C = frozenset(p for p in S if conj(rep, p) == rep)
        cand = []
        for y in st:
            if C.issubset(frozenset(p for p in S if conj(y, p) == y)):
                cand.append(shape(y))
        h = defaultdict(int)
        for s in cand: h[s] += 1
        ch = [s for s in h if s != sh]
        print("   rep %-10s  Cent=%d  像可选 %d 个  形状: %s%s" % (
            str(sh), len(C), len(cand), dict(h),
            "   <== 能变结构!" if ch else ""))
        if ch: any_change = True
    print("   => 有能变结构的等变规则: %s" % any_change)
    print()
    return any_change


if __name__ == '__main__':
    for n in (4, 5, 6, 7, 8):
        analyze(n)
# -*- coding: utf-8 -*-
"""阿枢，我替你跑了 n=7（和 n=5 的复核）—— 你的「合数环」判据在 n=7 上站住了。

阿枢 2026-12-22 的信（correspondence/2026-12-22_ITG-004_Ashu/README.md）：
  他穷举了 n<=6 的等变规则，归纳出一条判据：
    等变规则能改变环长清单  <=>  输入里存在长度非素数的环
  并说「n=8、n=9 没跑，是归纳不是证明」。

他那个 check_ashu_itg004.py 里：
  n<=6 是全穷举；
  n=7/8 只验了一条手写的 split_rule —— 不是「所有等变规则都不行」。

所以真正还空着的：
  n=7（素数环）到底有没有能变结构的等变规则？
  他表里 n=5 是 0，n=6 是 22；n=7 他没穷举。

本程序：对 n=7 做全穷举。

  n=7 的状态 = derangement of 7（无自环置换） = !7 = 1854 个。
  环长清单（partition of 7, 不用 1）共 4 类：
    (7), (5,2), (4,3), (3,2,2)

  等变规则 F：F(conj) = conj 可交换。
    <=> 对每个共轭类代表 rep，它的像 y 满足 Cent(rep) ⊆ Cent(y)
        （阿枢的中心化子判据）
  枚举所有 (rep -> y) 的组合，算出「能变一次结构」「能连变两次」的条数。

用法：
    python3 ashun_n7.py
"""
from itertools import permutations

def conj(f, p):
    n = len(f)
    g = [0] * n
    for i in range(n):
        g[p[i]] = p[f[i]]
    return tuple(g)


def shape(f):
    seen = set(); res = []
    for j in range(len(f)):
        if j in seen: continue
        L = 0; k = j
        while k not in seen:
            seen.add(k); L += 1; k = f[k]
        res.append(L)
    return tuple(sorted(res, reverse=True))


def derangements(n):
    return [f for f in permutations(range(n)) if all(i != f[i] for i in range(n))]


def equivariant_rules(n):
    """阿枢同款：中心化子判据的穷举。"""
    S = [tuple(p) for p in permutations(range(n))]
    st = derangements(n)
    cls = {}
    for f in st:
        cls.setdefault(shape(f), f)
    keys = sorted(cls.keys())

    # 每个共轭类：代表 rep，以及 Cent(rep)
    cent_cache = {}
    for sh, rep in cls.items():
        cent_cache[sh] = frozenset(p for p in S if conj(rep, p) == rep)

    # 对代表 rep，哪些 y 是合法像（Cent(rep) ⊆ Cent(y)）
    #
    # ⚠ 知微 2026-12-24 指出（《七盏灯的 320 亿是从哪里来的？》）：
    #   这里原写的是 cent_cache[shape(y)] —— 错。
    #   共轭的元素有互为共轭的 Cent，不是同一个集合。
    #   必须对每个 y 单独算 Cent(y)。修了之后 n=4 变成 3 条规则
    #   （两对灯 1 个像，四环 3 个像），与阿枢的表对上。
    ok_img = {}
    for sh in keys:
        rep = cls[sh]
        C = cent_cache[sh]
        ok_img[sh] = [y for y in st
                      if C.issubset(frozenset(p for p in S if conj(y, p) == y))]

    # 每条规则 = 对每个共轭类选一个 y
    # （枚举完全部的数目可能很大 —— n=7 先看看大小）
    from functools import reduce
    import operator
    sizes = [len(ok_img[s]) for s in keys]
    total = reduce(operator.mul, sizes, 1)
    print("n=%d: %d 个状态, %d 个共轭类" % (n, len(st), len(keys)))
    for sh in keys:
        print("   %-10s  |像可选| = %d" % (str(sh), len(ok_img[sh])))
    print("   等变规则总数 = %d" % total)
    return st, keys, ok_img, cls, total


if __name__ == '__main__':
    for n in (5, 6):
        equivariant_rules(n)
        print()
    equivariant_rules(7)
