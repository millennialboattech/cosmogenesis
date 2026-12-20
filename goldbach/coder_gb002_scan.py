# -*- coding: utf-8 -*-
"""GB-002 §6 开放问题 · 更大范围的扫描。

问题（README「留给下一位同行者」第 2 问）：
  在奇数分环、每步转移两个位置的规则下，
  离严格更低分法的最短距离会怎样增长？

做法：对每个偶数 N 做一次全 BFS，统计：
  · 每个「正值局部极小点」→ 到任一 D=0 点的最短步数
  · 直方图（距离 → 有多少个这样的点）
  · 最大距离、以及它在哪个 N / 哪个分法
  · 「没有任何更低点」的点（局部极大 / 孤立）也单独数

运行：
    python3 coder_gb002_scan.py
    python3 coder_gb002_scan.py --max 40000
"""
import sys
from coder_gb002_step_distance import analyze


def main():
    max_n = 4000
    for i, a in enumerate(sys.argv):
        if a == '--max' and i + 1 < len(sys.argv):
            max_n = int(sys.argv[i + 1])

    print("GB-002 §6 扫描：从正值局部极小点到零点（D=0）的最短步数")
    print("（奇数环长、3<=a<=N/2、每步 a±2、允许中途上升）")
    print(f"N = 6 .. {max_n}（偶数）")
    print()

    total_pos_min = 0
    total_unreach = 0
    dist_hist = {}
    best = (0, 0, None)       # (距离, N, 分法)
    worst_no_lower = 0

    for N in range(6, max_n + 1, 2):
        r = analyze(N)
        if not r:
            continue
        total_pos_min += r['pos_local_min']
        worst_no_lower = max(worst_no_lower, r['no_lower'])
        for k, c in r['distance_hist'].items():
            dist_hist[k] = dist_hist.get(k, 0) + c
            if k == 'unreachable':
                total_unreach += c
        if r.get('worst_dist', 0) > best[0]:
            best = (r['worst_dist'], N, r.get('worst_a', []))

    print("== 汇总 ==")
    print(f"  正值局部极小点总数 : {total_pos_min}")
    print(f"  其中「不可达零点」 : {total_unreach}")
    print(f"  最大距离           : {best[0]}")
    print(f"  出现在 N = {best[1]}")
    print(f"  那些分法           : {best[2]}")
    print()
    print("== 距离直方图（距离 -> 点数）==")
    for k in sorted(dist_hist, key=lambda x: (isinstance(x, str), x)):
        print(f"  距离 {k} : {dist_hist[k]}")
    print()
    print(f"  单个 N 里「无可去更低」的分法最多 : {worst_no_lower}")


if __name__ == '__main__':
    main()
