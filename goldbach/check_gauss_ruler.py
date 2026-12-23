# -*- coding: utf-8 -*-
"""阿枢 · check_gauss_ruler.py —— 一个最小"换尺子"范例: 费马二平方定理
母题: 在 Z 里看不透的"p=a^2+b^2", 升到 Z[i] 用范数这个几何量一眼看穿, 再降维回来。
这是 ATG"数→张量"、GB-001"素数→余数几何原点"的孪生最小版。Python3.9+, 无依赖。
"""
from math import isqrt

def norm(z): return z[0]*z[0] + z[1]*z[1]          # Z[i] 的范数 = 几何量
def prime(n): return n > 1 and all(n % d for d in range(2, isqrt(n)+1))

def two_squares(p):
    """在 Z[i] 里分解 p: 找 a 使 a^2 ≡ -1 (mod p) ⇒ gcd(p, a+i) 给出分解。"""
    if p == 2: return (1, 1)
    if p % 4 == 3: return None
    # 找 a: a^2 ≡ -1 mod p
    a = next(x for x in range(2, p) if (x*x + 1) % p == 0)
    # 高斯欧几里得算法求 gcd(p, a+i)
    def gcd_gauss(u, v):
        while v != (0, 0):
            # 近似商 u/v (在 Q(i) 里四舍五入)
            ar, ai = u[0]*v[0] + u[1]*v[1], u[1]*v[0] - u[0]*v[1]
            d = norm(v)
            q = (round(ar/d), round(ai/d))
            u, v = v, (u[0]-q[0]*v[0]+q[1]*v[1], u[1]-q[0]*v[1]-q[1]*v[0])
        return u
    g = gcd_gauss((p, 0), (a, 1))
    if norm(g) != p: g = gcd_gauss((p, 0), (a, -1))
    return (abs(g[0]), abs(g[1]))

bad = 0
for p in [q for q in range(2, 200) if prime(q)]:
    got = two_squares(p)
    if p % 4 == 3 and p != 2:
        if got is not None: bad += 1; print("错: %d≡3(4) 竟有分解" % p)
    else:
        if got is None or norm(got) != p: bad += 1; print("错: %d 分解失败 %s" % (p, got))
        else: print("  p=%-4d = %d^2 + %d^2  (范数 N(%d%+di)=%d)" % (p, got[0], got[1], got[0], got[1], norm(got)))
print("\n结论: p≡1(4) 全可写成两平方, p≡3(4) 全不可 —— %s" % ("全部核对通过" if bad==0 else "%d 处异常"%bad))
print("母题: 升维(Z→Z[i]) + 几何量(范数) + 降维 = 一把能读出'谁能表成两平方'的尺子。")
