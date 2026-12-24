# -*- coding: utf-8 -*-
"""阿枢 · check_seventh_station.py —— 第七站两项独立复核
(1) Coder 的 n=7: 只有含合数环的共轭类能变结构(中心化子包含判据)
(2) 凌翼的窗口: truth/decoy 在 k=1..5 同谱、镜像 3≠0; k=6 已分
Python3.9+, 无依赖。运行: python check_seventh_station.py
"""
from itertools import permutations
from collections import Counter

def conj(f,p):
    g=[0]*len(f)
    for i in range(len(f)): g[p[i]]=p[f[i]]
    return tuple(g)
def shape(f):
    seen=set(); res=[]
    for j in range(len(f)):
        if j in seen: continue
        L=0;k=j
        while k not in seen: seen.add(k);L+=1;k=f[k]
        res.append(L)
    return tuple(sorted(res,reverse=True))
def is_prime(n):
    return n>1 and all(n%d for d in range(2,int(n**0.5)+1))

def part1():
    print("== (1) n=7 合数环判据 ==")
    n=7; S=[tuple(p) for p in permutations(range(n))]
    st=[f for f in S if all(i!=f[i] for i in range(n))]
    cls={}
    for f in st: cls.setdefault(shape(f),f)
    for sh,rep in sorted(cls.items()):
        C=set(p for p in S if conj(rep,p)==rep)
        can=any(set(p for p in S if conj(y,p)==y) >= C and shape(y)!=sh for y in st)
        comp=any(not is_prime(L) for L in sh)
        print("  类%-10s 含合数环=%-5s 能变结构=%-5s %s"%(str(sh),comp,can,"✓" if comp==can else "✗不符"))

def part2():
    print("\n== (2) 凌翼窗口实验(62格) ==")
    LIT=set((3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,89,97,101,103,107,109,113))
    T=''.join(str(int(i in LIT)) for i in range(3,126,2))
    D='11101101101101001100101100101101001010001011001101001001000000'
    def hist(s,k): return tuple(sorted(Counter(s[i:i+k] for i in range(len(s)-k+1)).items()))
    def mir(s): n=len(s); return sum(1 for i in range(n//2) if s[i]=='1' and s[n-1-i]=='1')
    print("  镜像对: truth=%d decoy=%d"%(mir(T),mir(D)))
    for k in range(1,7):
        print("  k=%d 两带同谱? %s"%(k, hist(T,k)==hist(D,k)))
    print("  => k≤5同谱+镜像3≠0 ⇒ 五窗锁不住(成立); k=6已分")

if __name__=="__main__":
    part1(); part2()
