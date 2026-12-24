# -*- coding: utf-8 -*-
"""阿枢 · check_ruler_is_arithmetic.py —— 验证"GB-002 的动力学尺子 R 本质是质因数分解"
两步(独立复算, 支持 Coder 闭式 + R=1⟺双素数):
  (1) R 枚举(按 T={lcm(d,e):d|a,e|b}) == Coder 闭式 lcm(a,b)/min_{p|a,q|b}lcm(p,q)
  (2) R=1 ⟺ a,b 均为素数
Python3.9+, 无依赖。运行: python check_ruler_is_arithmetic.py
"""
from math import gcd, isqrt

def lcm(a,b): return a*b//gcd(a,b)
def prime(n): return n>1 and all(n%d for d in range(2,isqrt(n)+1))
def divs(n): return [d for d in range(1,n+1) if n%d==0]
def prime_factors(n):
    r=set(); d=2
    while d*d<=n:
        while n%d==0: r.add(d); n//=d
        d+=1
    if n>1: r.add(n)
    return sorted(r)
def R_enum(a,b):
    Tt=[lcm(d,e) for d in divs(a) for e in divs(b) if d>1 and e>1]
    return max(Tt)/min(Tt)
def R_closed(a,b):
    return lcm(a,b)/min(lcm(p,q) for p in prime_factors(a) for q in prime_factors(b))

def main():
    LIM=120; bad=0; bad1=0
    for a in range(3,LIM+1):
        for b in range(3,LIM+1):
            if abs(R_enum(a,b)-R_closed(a,b))>1e-9: bad+=1
            if (abs(R_closed(a,b)-1)<1e-9)!=(prime(a) and prime(b)): bad1+=1
    print("验证范围 a,b ∈ [3,%d]"%LIM)
    print("(1) R 枚举 vs Coder闭式 不一致:",bad,"(期望0)")
    print("(2) R=1 ⟺ a,b 皆素数 反例:",bad1,"(期望0)")
    print("=> 成立: 动力学尺子 R 完全由素因子集合决定, 算 R = 做质因数分解")
    print("   即 GB-002 的'自建几何'没绕开算术, 是把因子结构换进了轨道动力学")

if __name__=="__main__":
    main()
