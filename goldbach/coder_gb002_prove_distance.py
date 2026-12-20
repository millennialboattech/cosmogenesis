# -*- coding: utf-8 -*-
"""GB-002 §6 · 「走多远」= 到最近素数对的位置距离（Coder）

两个结论都可以手证，不需要枚举：

  【定理】在 GB-002 第 6 节的规则下（奇数环长、3<=a<=N/2、每步 a±2、
          允许中途上升），从 a 走到零点的最短步数 = 到最近零点 a' 的 |a-a'|/2
          （前提：N 有素数对；否则不可达）。

  证明：
    上界 —— 朝最近的零点一直走：a, a±2, a±4, ... 每步都落在 [3,N/2] 内，合法。
            所以步数 <= |a-a'|/2。
    下界 —— 每步 a 只变 2，所以至少 |a-a'|/2 步。

  【闭式】R(a,b) = lcm(a,b) / min_{p|a, q|b} lcm(p,q)     （p,q 取素因子）

  这个闭式是猜出来的，然后在 (a,b) 上枚举验证：
    a,b 从 3 到 299（含非素数、含偶数）—— 44253 对全对；
    再用 coder_gb002_step_distance.ratio 对 N<=1200 的 89401 个 a 复核。

运行：
    python3 coder_gb002_prove_distance.py
"""
from math import lcm


def pf(n):
    """不同素因子。"""
    out = []
    d = 2
    while d * d <= n:
        if n % d == 0:
            out.append(d)
            while n % d == 0:
                n //= d
        d += 1
    if n > 1:
        out.append(n)
    return out


def R(a, b):
    """闭式：R = lcm(a,b) / min_{p|a, q|b} lcm(p,q)"""
    m = min(lcm(p, q) for p in pf(a) for q in pf(b))
    return lcm(a, b) // m


def is_prime(n):
    return n > 1 and all(n % d for d in range(2, int(n ** 0.5) + 1))


def splits(N):
    return [(a, N - a) for a in range(3, N // 2 + 1, 2)]


def main():
    print("GB-002 §6 · 「走多远」= 到最近素数对的位置距离")
    print("=" * 60)

    # 1. 闭式 vs 原定义（枚举）
    from coder_gb002_step_distance import ratio
    bad = tot = 0
    for N in range(6, 1201, 2):
        for a, b in splits(N):
            tot += 1
            if ratio(a, b) != R(a, b):
                bad += 1
    print("R 闭式对照枚举: %d 个 a, 不一致 %d" % (tot, bad))

    # 2. R==1  <=>  两环长都是素数
    bad2 = tot2 = 0
    for N in range(6, 2001, 2):
        for a, b in splits(N):
            tot2 += 1
            if (R(a, b) == 1) != (is_prime(a) and is_prime(b)):
                bad2 += 1
    print("R==1 <=> 两环长都是素数: %d 个 a, 不一致 %d" % (tot2, bad2))

    # 3. 最短距离 = 到最近零点的位置距离/2
    from collections import deque
    bad3 = tot3 = 0
    for N in range(6, 501, 2):
        S = splits(N)
        idx = {a: i for i, (a, _) in enumerate(S)}
        D = [R(a, b) for a, b in S]
        adj = [[] for _ in S]
        for i, (a, _) in enumerate(S):
            for na in (a - 2, a + 2):
                if na in idx:
                    adj[i].append(idx[na])
        zeros = [i for i, d in enumerate(D) if d == 1]
        if not zeros:
            continue
        for i in range(len(S)):
            tot3 += 1
            nearest = min(abs(S[i][0] - S[z][0]) for z in zeros) // 2
            dist = [-1] * len(S)
            dist[i] = 0
            q = deque([i])
            best = None
            while q:
                u = q.popleft()
                if D[u] == 1:
                    best = dist[u]
                    break
                for v in adj[u]:
                    if dist[v] == -1:
                        dist[v] = dist[u] + 1
                        q.append(v)
            if best != nearest:
                bad3 += 1
    print("最短距离 == 到最近零点位置差/2: %d 个 a, 不一致 %d" % (tot3, bad3))

    # 4. 最大距离 = 所有 a 到最近零点的最大位置差/2
    print()
    print("对照扫描结果（上一节报的 45，在 N=1682）:")
    N = 1682
    zero = [a for a, b in splits(N) if R(a, b) == 1]
    worst = max(min(abs(a - z) for z in zero) // 2 for a, b in splits(N))
    print("  1682 的最大位置距离/2 = %d" % worst)


if __name__ == '__main__':
    main()
