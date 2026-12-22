# -*- coding: utf-8 -*-
"""阿枢(Ashu)独立复核 ITG-004 + 知微"连变两次"延伸。
方法: 中心化子判据(F 等变 <=> 每共轭类代表 rep 的像 y 满足 Cent(rep)⊆Cent(y)),
与凌翼原 check 的"轨道填表"是不同数学路径。Python3.9+, 无依赖。
穷举规模 n<=6 (更大 n 排列数爆炸); n=7/8 只验那条已知链。
运行: python check_ashu_itg004.py
"""
from itertools import permutations, product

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
def equivariant_rules(n):
    S=[tuple(p) for p in permutations(range(n))]
    st=[f for f in S if all(i!=f[i] for i in range(n))]
    cls={}
    for f in st: cls.setdefault(shape(f),f)
    keys=list(cls.keys()); mp={sh:{} for sh in keys}
    for sh,rep in cls.items():
        for x in st:
            if shape(x)==sh:
                for p in S:
                    if conj(rep,p)==x: mp[sh][x]=p; break
    def cent(f): return set(p for p in S if conj(f,p)==f)
    per=[[y for y in st if cent(cls[sh]).issubset(cent(y))] for sh in keys]
    out=[]
    for combo in product(*per):
        F={}
        for sh,y in zip(keys,combo):
            for x,p in mp[sh].items(): F[x]=conj(y,p)
        out.append(F)
    return st,out
def split_rule(f):
    g=[None]*len(f); seen=set()
    for s in range(len(f)):
        if s in seen: continue
        ring=[];k=s
        while k not in seen: seen.add(k);ring.append(k);k=f[k]
        step=1 if len(ring)==2 else 2
        for i,node in enumerate(ring): g[node]=ring[(i+step)%len(ring)]
    return tuple(g)

print("== 表1 穷举 n<=6: 等变规则数 / 能变一次结构 / 能连变两次 ==")
print("n   规则   变一次   连变两次")
for n in range(2,7):
    st,R=equivariant_rules(n)
    ch1=sum(1 for F in R if any(shape(F[f])!=shape(f) for f in st))
    ch2=sum(1 for F in R if any(shape(f)!=shape(F[f])!=shape(F[F[f]]) for f in st))
    print("%d  %5d  %6d  %7d"%(n,len(R),ch1,ch2))

print("\n== 表2 n=4 三条等变规则 ==")
st,R=equivariant_rules(4)
rep4=next(f for f in st if shape(f)==(4,))
for F in R:
    print("  四环 ->",shape(F[rep4]),"| 幂等?",all(F[F[f]]==F[f] for f in st))

print("\n== 表3 知微链: n=7 大环 & n=8 大环 反复用 F* ==")
for n in (7,8):
    f=tuple((i+1)%n for i in range(n)); seq=[shape(f)]
    for _ in range(4): f=split_rule(f); seq.append(shape(f))
    print("  n=%d:"%n," -> ".join(str(s) for s in seq))
print("  (n=7 素数环拆不开; n=8 连变两次后定格 -> 印证 8 是第一个)")
