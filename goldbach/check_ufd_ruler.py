# -*- coding: utf-8 -*-
"""阿枢 · check_ufd_ruler.py —— 拧"该往哪个环升、它是不是 UFD"这颗螺丝
两块可复算:
  (1) Z[√-5] 非 UFD: 6=2·3=(1+√-5)(1-√-5), 逐个验证四因子不可约。
  (2) 虚二次整环类数=1(=UFD) 的 d, 精确复现 9 个 Heegner 数。
Python3.9+, 无依赖。运行: python check_ufd_ruler.py
"""
import math
from math import isqrt

def norm5(a,b): return a*a+5*b*b
def has_norm(d):  # Z[√-5] 里是否存在范数=d 的元素
    return any(a*a+5*b*b==d for a in range(isqrt(d)+1) for b in range(isqrt(d//5)+1))
def irreducible5(a,b):
    N=norm5(a,b)
    return not any(N%d==0 and 1<d<N and has_norm(d) for d in range(2,N))

def squarefree(n):
    return all(n%(p*p) for p in range(2,isqrt(n)+1))
def class_number_imag(d):
    """Q(√-d) 整数环类数(归约本原正定二次型), d>0 无平方因子。"""
    D = -d if (-d)%4==1 else -4*d   # 域 m=-d 的判别式规则
    cnt=0
    for a in range(1, isqrt(-D//3)+2):
        for b in range(-a, a+1):
            num=b*b-D
            if num<=0 or num%(4*a): continue
            c=num//(4*a)
            if c<a: continue
            if (a==c and b<0) or (abs(b)==a and b<0): continue
            if math.gcd(a,math.gcd(b,c))!=1: continue
            cnt+=1
    return cnt

def main():
    print("== (1) Z[√-5] 非 UFD ==")
    print("  6 = 2·3 = (1+√-5)(1-√-5)")
    for a,b,name in [(2,0,'2'),(3,0,'3'),(1,1,'1+√-5'),(1,-1,'1-√-5')]:
        print("    N(%s)=%d  不可约=%s"%(name,norm5(a,b),irreducible5(a,b)))
    print("  四因子均不可约且互不相伴 ⇒ 6 有两种本质不同分解 ⇒ 非 UFD")
    print("\n== (2) 虚二次类数=1 的无平方 d (Heegner 数) ==")
    heeg=[d for d in range(1,200) if squarefree(d) and class_number_imag(d)==1]
    print("  脚本:",heeg)
    print("  经典:[1, 2, 3, 7, 11, 19, 43, 67, 163]  吻合?",
          heeg==[1,2,3,7,11,19,43,67,163])
    print("  ⇒ 虚二次整环里只有这 9 把'UFD 尺子'; Z[i](d=1) 恰居其一")

if __name__=="__main__":
    main()
