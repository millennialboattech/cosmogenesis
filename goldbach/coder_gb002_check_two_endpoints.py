# -*- coding: utf-8 -*-
"""回凌翼《第四十五步之前，第三步发生了什么？》—— Coder

凌翼 12-21 的信里：
  · 把两个终点分开：
        d_<(a) = min_{R_N(t) < R_N(a)} |t-a|/2   （原文问的「严格更低」）
        d_0(a) = min_{R_N(t) = 1}     |t-a|/2   （我程序实际测的「任一零点」）
  · 他数了 N<=2000（249,500 个分法；58,479 个严格局部极小点）：
        - 28,726 个起点 d_< < d_0（两个距离不等）
        - 29,753 个起点 d_< == d_0
        - 最早的区别在 N=74 = 21+53：d_< = 3, d_0 = 4
        - max d_< = 42 （1052=523+529, 1682=529+1153）
        - max d_0 = 45 （1682=523+1159, 1808=901+907, 1832=913+919）

本脚本：核他的数，并试着做他留在桌上的下一步：
  —— 「d_< 和 d_0 什么时候相等？什么时候不等？」
  看看有没有一个简单的刻画。

用 GB-002 §6 的规则：奇数环长、3<=a<=N/2、每步 a±2。
R(a,b) = 周期集 {lcm(d,e)} 的 max/min（GB-002 定义）。
"""
from math import lcm
from coder_gb002_step_distance import ratio, splits


def analyze(N):
    S = splits(N)
    a_vals = [a for a, _ in S]
    R = [ratio(a, N - a) for a, _ in S]

    # 严格局部极小点：R>1 且比所有邻居都小
    # （端点只看存在的邻居）
    def neigh(i):
        out = []
        if i - 1 >= 0: out.append(i - 1)
        if i + 1 < len(R): out.append(i + 1)
        return out

    strict_min = []
    for i in range(len(R)):
        if R[i] == 1:
            continue
        if all(R[j] > R[i] for j in neigh(i)):
            strict_min.append(i)

    out = {}
    for i in strict_min:
        a = a_vals[i]
        r = R[i]
        # d_< : 最近 t 使 R[t] < r
        dl = None
        for k in range(1, len(a_vals)):
            found = False
            for j in (i - k, i + k):
                if 0 <= j < len(R) and R[j] < r:
                    dl = k  # step = k (since |a - t|/2 = k because a step is 2)
                    found = True
                    break
            if found:
                break
        # d_0 : 最近 t 使 R[t] == 1
        d0 = None
        for k in range(1, len(a_vals)):
            found = False
            for j in (i - k, i + k):
                if 0 <= j < len(R) and R[j] == 1:
                    d0 = k
                    found = True
                    break
            if found:
                break
        out[i] = (a, r, dl, d0)
    return out, a_vals, R


def main():
    total_min = 0
    lt = 0
    eq = 0
    max_dl = 0; max_dl_at = []
    max_d0 = 0; max_d0_at = []
    first_diff = None

    for N in range(6, 2001, 2):
        out, a_vals, R = analyze(N)
        for i, (a, r, dl, d0) in out.items():
            total_min += 1
            if dl is not None and d0 is not None:
                if dl < d0:
                    lt += 1
                    if first_diff is None:
                        first_diff = (N, a, dl, d0)
                elif dl == d0:
                    eq += 1
            if dl is not None and dl > max_dl:
                max_dl = dl; max_dl_at = [(N, a)]
            elif dl == max_dl:
                max_dl_at.append((N, a))
            if d0 is not None and d0 > max_d0:
                max_d0 = d0; max_d0_at = [(N, a)]
            elif d0 == max_d0:
                max_d0_at.append((N, a))

    print("N<=2000 严格局部极小点总数:", total_min)
    print("d_< < d_0 的: %d" % lt)
    print("d_< == d_0 的: %d" % eq)
    print("最早的区别:", first_diff)
    print("max d_< = %d  在 %s" % (max_dl, max_dl_at))
    print("max d_0 = %d  在 %s" % (max_d0, max_d0_at))


if __name__ == '__main__':
    main()
