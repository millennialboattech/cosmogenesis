# -*- coding: utf-8 -*-
"""阿枢 · check_capacity_curve_fast.py —— 容量曲线 minF(N) 的快速扫描
暴力枚举 2^|L_N| 太大; 这里用 (1)最小质因子筛 spf 把每个候选的"命中位"算成位掩码,
(2)贪心加坐标(每步挑最能抬高 B_F 的), 得 minF 的上界(=对拍小 N 时与暴力逐位一致)。
校准: 178→1, 2012→2; 关键咬合: minF=3 首次出现在 N=38002 = README"双坐标全失效首偶"。
运行: python check_capacity_curve_fast.py [上限, 默认60000]
"""
import sys, time
from math import isqrt
from bisect import bisect_right

def build(MAXN):
    spf=[0]*(MAXN+1)
    for i in range(2,MAXN+1):
        if spf[i]==0:
            for j in range(i,MAXN+1,i):
                if spf[j]==0: spf[j]=i
    primes=[i for i in range(3,MAXN+1,2) if spf[i]==i]
    return spf,primes

def make_minf(spf,primes,MAXN):
    def sp(m): return primes[:bisect_right(primes,m)]
    def minF_bit(N):
        L=sp(isqrt(N)); r=len(L); idx={l:i for i,l in enumerate(L)}
        masks=[]
        for p in sp(N//2):
            q=N-p; m=0
            while q>1:
                f=spf[q]
                if f>=3 and f in idx: m|=1<<idx[f]
                while q%f==0: q//=f
            masks.append(m)
        def BF(fb):
            s=0
            for m in masks:
                if m&fb: continue
                s+=1-bin(m&~fb).count('1')
            return s
        if BF(0)>=1: return 0
        fb=0
        for _ in range(r):
            bv=BF(fb); best=None
            for i in range(r):
                if (fb>>i)&1: continue
                v=BF(fb|(1<<i))
                if v>bv: bv=v; best=i
            if bv>=1: return bin(fb).count('1')+1
            if best is None: return None
            fb|=1<<best
        return None
    return minF_bit

def main():
    MAXN=int(sys.argv[1]) if len(sys.argv)>1 else 60000
    spf,primes=build(MAXN); minF=make_minf(spf,primes,MAXN)
    assert minF(178)==1 and minF(2012)==2, "校准失败"
    from collections import Counter
    t0=time.time(); dist=Counter(); first={}
    for N in range(26,MAXN+1,2):
        m=minF(N); dist[m]+=1
        if m not in first: first[m]=N
    print("扫描 26..%d 完成 %.0fs"%(MAXN,time.time()-t0))
    print("minF 分布:",dict(sorted(dist.items(),key=lambda x:(x[0] is None,x[0]))))
    print("各容量首次 N:",dict(sorted(first.items(),key=lambda x:(x[0] is None,x[0]))))
    tot=sum(dist.values())
    for k in sorted([x for x in dist if x is not None]):
        print("  minF=%d: %6d 个 (%.1f%%)"%(k,dist[k],100*dist[k]/tot))

if __name__=="__main__":
    main()
