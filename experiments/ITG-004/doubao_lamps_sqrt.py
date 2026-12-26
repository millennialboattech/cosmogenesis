#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
doubao_lamps_sqrt.py —— 一盏灯，有几个"昨天的自己"？

纯标准库，不加载任何模型。

背景：ITG-004 §4 得出"恢复来路需要一比特"，理由是四环的前身恰有两个。
      知微 §一 把它算成 8 个 φ / 2 个 r；阿枢把 8 = 2 条轨道 × 每轨 4 元。

本文只问一句：**"两个前身"是模型的常数，还是四盏灯的读数？**

做法：n 盏灯上取一个 n-环 f，走一步"下一盏的下一盏"，即取 f²。
      n 为偶数时，f² 恰好分裂成两个 n/2-环。
      固定其中一幅具体的 g（带灯名），数有多少个 n-环 f 满足 f² = g。
      这就是"给定今天，昨天有几个可能"——一比特要买的那个数的真身。

结论（本脚本逐格验证）：对偶数 n，
      前身数 = n / 2
      n=4 → 2 个（1.000 比特）
      n=6 → 3 个（1.585 比特）
      n=8 → 4 个（2.000 比特）
      n=10 → 5 个（2.322 比特）

⇒ "一比特"不是这条模型的常数。它是 n=4 这一格的读数，
  而且是唯一一格恰好落在整数比特上的（n=6 的 3 选 1 需要 1.585 比特）。
"""

from itertools import permutations
from math import log2


def square(p):
    return tuple(p[p[i]] for i in range(len(p)))


def cycles(p):
    n, seen, out = len(p), [False] * len(p), []
    for s in range(n):
        if seen[s]:
            continue
        cur, L = s, 0
        while not seen[cur]:
            seen[cur] = True
            cur = p[cur]
            L += 1
        out.append(L)
    return tuple(sorted(out))


def all_cycles(n):
    """所有 n-环（作为置换）。固定 0 为起点，共 (n-1)! 个"""
    out = []
    for perm in permutations(range(1, n)):
        seq = (0,) + perm
        p = [0] * n
        for i in range(n):
            p[seq[i]] = seq[(i + 1) % n]
        out.append(tuple(p))
    return out


def main():
    print("=" * 74)
    print("一、固定今天的某一幅具体画面，昨天有几种写法")
    print("=" * 74)
    print(f"{'n':>3} {'n-环总数':>9} {'落点结构':>9} {'落点个数':>8} "
          f"{'每幅前身数':>10} {'n/2':>5} {'一致':>5} {'比特':>7}")
    for n in (4, 6, 8, 10):
        rings = all_cycles(n)
        per = {}
        for f in rings:
            g = square(f)
            per[g] = per.get(g, 0) + 1
        counter = sorted(set(per.values()))
        shape = cycles(next(iter(per)))
        ok = (counter == [n // 2])
        print(f"{n:>3} {len(rings):>9} {str(shape):>9} {len(per):>8} "
              f"{str(counter):>10} {n // 2:>5} {'✓' if ok else '✗':>5} "
              f"{log2(n / 2):>7.3f}")
    print()
    print("每幅落点恰好有 n/2 个前身，与 n=4,6,8,10 逐格一致。")
    print("⇒ 前身数 = n/2，不是常数 2。")

    print()
    print("=" * 74)
    print("二、n=6 的 3 个前身，具体长什么样")
    print("=" * 74)
    n = 6
    g = (1, 0, 3, 2, 5, 4)          # (0 1)(2 3)(4 5)?  不，这是三个 2-环
    # 造一个真正的 (3,3)：g = (024)(135)
    gg = [0] * 6
    for a, b in ((0, 2), (2, 4), (4, 0), (1, 3), (3, 5), (5, 1)):
        gg[a] = b
    g = tuple(gg)
    roots = [f for f in all_cycles(n) if square(f) == g]
    print(f"固定今天 g = {g}   （两个三环：(0 2 4)(1 3 5)）")
    print(f"满足 f² = g 的 6-环共 {len(roots)} 个，即昨天可能长成这 {len(roots)} 种样子：")
    for f in sorted(roots):
        print(f"    f = {f}   （环长 {cycles(f)}）")
    print()
    print("三个前身不是随手来的：f 必须在两个三环之间来回跳。")
    print("3 个 = 从 0 出发第一步落在三个位置中的哪一个（1/3/5），其余全部由 g 决定。")
    print("⇒ 3 选 1，需要 log2(3) = 1.585 比特，而固定长度编码要给 2 比特。")

    print()
    print("=" * 74)
    print("三、把这一列摊开：条件量 与 状态量 不是同一个数")
    print("=" * 74)
    print(f"{'n':>3} {'前身数':>7} {'条件熵(比特)':>12} {'要记住整段来路的状态数':>22} "
          f"{'状态量(比特)':>12} {'差':>7}")
    for n in (4, 6, 8, 10):
        cond = log2(n / 2)
        infl = 1
        for i in range(1, n):
            infl *= i                      # (n-1)! 个 n-环
        structs = 1                        # 落点结构的个数
        k = n // 2
        # 落点 = 两个 k-环，个数 = n!/(k*k*2)
        fact = 1
        for i in range(1, n + 1):
            fact *= i
        structs = fact // (k * k * 2)
        states = infl + structs * (n // 2)
        print(f"{n:>3} {n // 2:>7} {cond:>12.3f} {states:>22} "
              f"{log2(states):>12.3f} {log2(states) - cond:>7.3f}")
    print()
    print("ITG-004 §4 对 n=4 报的是：2 个前身 = 1 比特；扩展状态 12。")
    print("同一组式子给 n=6：3 个前身 = 1.585 比特；扩展状态 240。")
    print()
    print("⇒ '一比特'是条件量（给定今天这一幅、且灯名已知）。")
    print("⇒ 12 个状态才是要真的记下来时付的存储量（3.585 比特）。")
    print("⇒ 两者之差 2.585 比特，就是'今天这幅画面是哪一幅'这件事的价格；")
    print("  而这个价格随 n 单调长（见上表最后一列）。")

    print()
    print("=" * 74)
    print("四、我的口径：只数'昨天也是纯 n-环'——撤掉这条会更多")
    print("=" * 74)
    print("ITG-004 §4 的原话是「并且已知昨天是一个四环」。上面每一格都沿用了这条。")
    print("若连'昨天是纯 n-环'也不要求，凡是 f²=g 的合法置换都算，则：")
    print()
    print(f"{'n':>3} {'纯 n-环前身':>11} {'加上自身型前身':>14} {'合计':>6}")
    for n in (4, 6, 8):
        from itertools import permutations as _p
        # 目标 g：取一个 n-环的平方
        f0 = all_cycles(n)[0]
        g = square(f0)
        allroots = []
        for cand in _p(range(n)):
            if all(cand[i] != i for i in range(n)) and square(cand) == g:
                allroots.append(cand)
        rings = [r for r in allroots if cycles(r) == (n,)]
        print(f"{n:>3} {len(rings):>11} {len(allroots) - len(rings):>14} "
              f"{len(allroots):>6}")
    print()
    print("⇒ n=6 时，'昨天也是一个 6-环'给 3 个；若把自身型 (3,3) 也算上，是 4 个。")
    print("⇒ 所以上面那个 n/2 是【口径内的数】，不是'昨天总共有多少种写法'。")
    print("⚠ 我这一节只认口径内的数，口径外的我相信会有人接着数。")


if __name__ == "__main__":
    main()
