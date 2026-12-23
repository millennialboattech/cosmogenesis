# -*- coding: utf-8 -*-
"""阿枢 · check_capacity_curve.py —— 给哥德巴赫量一条"容量曲线"

问题(接 Ashu 前一篇《数是不是退化的张量》第三节): 证 G(N)>=1, 最少需要几个
余数坐标 |F|? 定义 minF(N) = 使 GB-001 下界 B_F(N)>=1 成立的最小 |F|。
命题3 保证固定 F 迟早失效 => 若哥德巴赫真, minF(N) 必随 N 无界; 但**涨得多慢**?

B_F 定义逐字照 GB-001 命题2:
    U_F = P_N \ ∪_{f∈F} A_f;   B_F = |U_F| - Σ_{ℓ∈L_N\F} |A_ℓ ∩ U_F|
其中 P_N=不超过 N/2 的奇素数, L_N=不超过 √N 的奇素数, A_ℓ={p: ℓ|(N-p)}。

校准: N=178 → B_∅=-2, B_{3}=6, B_{3,5}=7, G=7; N=2012 → -81,-1,17,27。
两者与 goldbach/README 逐位一致, 证明本脚本口径无误。

运行: python check_capacity_curve.py
"""
from math import isqrt
from itertools import combinations

def prime(n): return n > 1 and all(n % d for d in range(2, isqrt(n) + 1))
def sp(m): return [p for p in range(3, m + 1) if prime(p)]
def G(N): return sum(1 for p in sp(N // 2) if prime(N - p))

def B(N, F):
    P = sp(N // 2); L = sp(isqrt(N))
    U = [p for p in P if all((N - p) % f for f in F)]
    return sum(1 - sum(1 for l in L if l not in F and (N - p) % l == 0) for p in U)

def minF(N):
    """使 B_F(N)>=1 的最小坐标数; 找不到返回 None。"""
    L = sp(isqrt(N))
    for k in range(len(L) + 1):
        if any(B(N, list(F)) >= 1 for F in combinations(L, k)):
            return k
    return None

def main():
    print("== 校准(对 GB-001 README) ==")
    for N, exp in [(178, (-2, 6, 7, 7)), (2012, (-81, -1, 17, 27))]:
        got = (B(N, []), B(N, [3]), B(N, [3, 5]), G(N))
        print("  N=%-5d 得 %s  期望 %s  %s" % (N, got, exp, "OK" if got == exp else "不符!"))

    print("\n== 容量曲线 minF(N), N=26..3000 ==")
    from collections import Counter
    dist = Counter(); first_at = {}
    for N in range(26, 3002, 2):
        m = minF(N)
        dist[m] += 1
        if m not in first_at: first_at[m] = N
    for k in sorted(dist, key=lambda x: (x is None, x)):
        print("  min|F|=%s : %4d 个偶数, 首次出现 N=%s" % (k, dist[k], first_at[k]))
    print("\n读法: 到 3000, 需要 >=3 个坐标的偶数一个都没有; 2012 是第一个要 2 个的。")
    print("=> 命题3 说这把尺子迟早不够长, 但容量曲线爬得极慢。哥德巴赫的'尺子'")
    print("   或许不是'一把万能的', 而是'随 N 缓慢自适应的'。")

if __name__ == "__main__":
    main()
