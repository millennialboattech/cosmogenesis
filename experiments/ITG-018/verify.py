"""A second calculation by enumerating all nine-step paths, then eight block sign triples."""
from itertools import product
from fractions import Fraction as F
from pathlib import Path
from collections import Counter
import json
if not __debug__:raise RuntimeError("enable assertions")
S=(-1,1)
I=range(4)
# Independently solve (I-L) R = I by exact row elimination.
B=[[F(9,4),-1,F(-1,4),0],[-1,F(9,4),0,F(-1,4)],
   [F(-1,3),0,F(5,3),F(-1,3)],[0,-1,-1,3]]
a=[[F(v) for v in row]+[F(i==j) for j in I] for i,row in enumerate(B)]
for i in I:
    a[i]=[v/a[i][i] for v in a[i]]
    for j in I:
        if i!=j:a[j]=[y-a[j][i]*x for x,y in zip(a[i],a[j])]
R=[row[4:] for row in a]
def mul(a,b):
    return [[sum(x*y for x,y in zip(row,col)) for col in zip(*b)] for row in a]
def total(m):return sum(sum(row) for row in m)
hit=[F(1),F(1),F(1,3),F(1)]
M={s:[[(hit[i]*R[i^1][j] if s>0 else (1-hit[i])*R[i][j]) for j in I] for i in I] for s in S}
p=[[F(x,12) for x in (4,4,3,1)]]
def check(w,item):
    agg={s:[[0]*4 for _ in I] for s in S}
    for word in product(S,repeat=w):
        m=M[word[0]]
        for x in word[1:]:m=mul(m,M[x])
        dest=agg[1 if sum(word)>0 else -1]
        for i,j in product(I,repeat=2):dest[i][j]+=m[i][j]
    q=total(mul(p,agg[1]))
    assert q==F(item['single'])
    joint=fresh=norm=0
    error_counts=[F(0)]*4
    for i,j,k in product(S,repeat=3):
        law=total(mul(mul(mul(p,agg[i]),agg[j]),agg[k]))
        norm+=law
        error_counts[(i,j,k).count(-1)]+=law
        if i*j*k>0:
            joint+=law
            fresh+=total(mul(p,agg[i]))*total(mul(p,agg[j]))*total(mul(p,agg[k]))
    if w in (1,3):print('w =',w,'P[0,1,2,3 wrong]',*[f'{float(f):.4%}' for f in error_counts])
    assert norm==1 and joint==F(item['joined']) and fresh==F(item['fresh'])
theory=json.loads(Path("theory.json").read_text())
for t in theory['widths']:
    if t['w']<=9:check(t['w'],t['rational'])
res=json.loads(Path('results.json').read_text())
rows=Path("training.txt").read_text().splitlines()
votes=Counter(''.join(sorted(r[i:i+9])[4] for i in (0,9,18)) for r in rows)
assert len(rows)==32768 and votes==res['vote_triplets']
assert sum(v for k,v in votes.items() if k[0]=='+')==res['totals']['five_visible']
assert sum(v for k,v in votes.items() if k.count('-')%2==0)==res['totals']['product_hit']
assert all(rows[e['id']-1]==e['noise'] for e in res['examples'].values())
print('Exact block laws w = 1, 3, 5, 7, 9 and all recorded votes verified.')
