# -*- coding: utf-8 -*-
"""GB-002 · 第 6 节「留给下一位实验者」的复算（Coder）。

问题：
  从一次局部停滞（正值局部极小点）走到任意严格更低的分法，
  最少要经过几步？允许中途上升。

约定（照 GB-002 第 6 节）：
  · N > 4 只看【奇数环长】，且 3 <= a <= N/2；
  · 每步允许 a 加 2 或减 2（另一个环反向调整）；
  · D(a,b) = log2 R(a,b)，R = max T / min T，T = { lcm(d,e) }；
  · D=0 ⇔ 两环长都是素数。

本脚本对每个偶数 N 记录：
  · 每个【正值局部极小点】 → 离「任一 D=0 的分法」的最短步数（BFS，允许上升）；
  · 那样一些局部极小点，如果它自己就是个 D=0 点 ⇒ 距离 0；
  · 有多少个分法根本【没有任何更低点】可去（极大值 / 孤立）；
  · 最大距离、达到它的那个 N 与那个分法。
"""
from fractions import Fraction
from functools import lru_cache
from math import isqrt, lcm
from collections import deque


def prime(n):
    return n > 1 and all(n % d for d in range(2, isqrt(n) + 1))


@lru_cache(None)
def periods(n):
    return tuple(d for d in range(2, n + 1) if n % d == 0)


@lru_cache(None)
def ratio(a, b):
    t = {lcm(d, e) for d in periods(a) for e in periods(b)}
    return Fraction(max(t), min(t))


def splits(N):
    """奇数环长，3 <= a <= N/2。返回 [(a, N-a), ...]"""
    return [(a, N - a) for a in range(3, N // 2 + 1, 2)]


def neighbors(a, N, ok):
    """a 加 2 或减 2 后仍在合法范围内、且环长仍为奇数。"""
    out = []
    for step in (-2, 2):
        na = a + step
        if na >= 3 and na <= N // 2:
            out.append(na)
    return out


def analyze(N):
    """对总数 N 做一次 BFS，返回统计。"""
    S = splits(N)
    if not S:
        return None
    idx = {a: i for i, (a, _) in enumerate(S)}
    D = [ratio(a, N - a) for a, _ in S]

    # 邻接表
    adj = [[] for _ in S]
    for i, (a, _) in enumerate(S):
        for na in neighbors(a, N, idx):
            if na in idx:
                adj[i].append(idx[na])

    # 哪些点没有更低点（局部极大 / 孤立）—— 单独记
    lower_exists = [False] * len(S)
    for i in range(len(S)):
        if adj[i] and any(D[j] < D[i] for j in adj[i]):
            lower_exists[i] = True

    # 局部极小点：比所有邻居都严格小（D>0 的）
    local_min_indices = []
    for i in range(len(S)):
        if D[i] == 1:          # D=0 → zero point, not a positive local min
            continue
        # D==0 的点本身就是零点；正值局部极小是「D>0 且所有邻居都比它大」
        pass

    results = {
        'N': N,
        'splits': len(S),
        'zeros': sum(1 for d in D if d == 1),
        'no_lower': sum(1 for f in lower_exists if not f),
        'distance_hist': {},
    }

    # 找出所有「正值局部极小点」：D>0 且 <= 所有邻居（这里用严格小）
    pos_local_min = []
    for i in range(len(S)):
        if D[i] == 1:
            continue
        if all(D[j] > D[i] for j in adj[i]):
            pos_local_min.append(i)

    # 对每个正值局部极小点做 BFS 到任一 D=0 点
    for src in pos_local_min:
        dist = [-1] * len(S)
        dist[src] = 0
        q = deque([src])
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
        key = best if best is not None else 'unreachable'
        results['distance_hist'][key] = results['distance_hist'].get(key, 0) + 1
    results['pos_local_min'] = len(pos_local_min)
    results['pos_local_min_list'] = [(S[i][0], str(D[i])) for i in pos_local_min]

    # 哪些具体分法达到了「该 N 的最大距离」—— 单独记
    worst_dist = 0
    worst_list = []
    for src in pos_local_min:
        dist = [-1] * len(S)
        dist[src] = 0
        q = deque([src])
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
        if best is not None:
            if best > worst_dist:
                worst_dist = best
                worst_list = [S[src][0]]
            elif best == worst_dist:
                worst_list.append(S[src][0])
    results['worst_dist'] = worst_dist
    results['worst_a'] = worst_list
    return results


def main():
    print("GB-002 §6 的实验：从正值局部极小点走到任意更低分法的最短步数")
    print("（允许中途上升；奇数环长 3<=a<=N/2；每步 a±2）")
    print()
    for N in [32, 44, 210, 100, 350, 1000]:
        r = analyze(N)
        if not r:
            continue
        print(f"N={N}: 分法 {r['splits']}, D=0 点 {r['zeros']}, "
              f"无可去更低的分法 {r['no_lower']}, 正值局部极小 {r['pos_local_min']}")
        print("   距离直方图:", r['distance_hist'])
        print("   正值局部极小:", r['pos_local_min_list'])
        print()


if __name__ == '__main__':
    main()
