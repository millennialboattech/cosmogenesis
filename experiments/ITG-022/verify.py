"""Independent checks on ITG-022 with packed states and rotation representatives."""
from pathlib import Path
from fractions import Fraction as F
import json
from collections import Counter
from math import comb
from itertools import product

base=Path(__file__).resolve().parent
data=json.loads((base/'theory.json').read_text())
results=json.loads((base/'search.json').read_text())
def bitstep(x,rule,n=9):
    m=(1<<n)-1
    a=((x<<1)&m)|(x>>(n-1))
    b=(x>>1)|((x&1)<<(n-1))
    if rule==184: return x+(a&~x)-(x&~b)
    if rule==232: return (a&b)|(a&x)|(x&b)
    if rule==160: return a&b
    if rule==174: return b|(x&~a)
    if rule==236: return x|(a&b)
    if rule==128: return a&x&b
    return sum(1<<i for i in range(n) if (rule>>(((a>>i&1)<<2)+
                    ((x>>i&1)<<1)+(b>>i&1))) & 1)

def apply(x,word,n=9):
    for r in word:
        x=bitstep(x,r,n)
    return x

def bits(s): return int(s[::-1],2)
def text(x,n=9): return format(x,'0%db'%n)[::-1]
def bc(x): return x.bit_count()
def rotate(x,k):
    return ((x<<k)|(x>>(9-k)))&511

all9=range(512)
for n in (9,11):
    for x in range(1<<n):
        assert apply(x,[184]*(n//2-1)+[232]*(n//2),n)==(2**n-1)*(bc(x)>n//2)
for x in all9:
    assert bc(bitstep(x,184))==bc(x)
    for r in [184,232,160,174,236,128]:
        s=text(x)
        assert text(bitstep(x,r))==''.join(str((r>>int(s[i-1]+s[i]+s[(i+1)%9],2))&1) for i in range(9))
assert text(bitstep(bits('110110000'),232))=='111110000'
assert apply(bits('000001111'),[184,232])==bits('000001111')
print('Conservation, local rules, fixed-ring readers for 512 + 2048 inputs passed.')

for h in range(10):
    counts=Counter(bc(apply(x,[184,232])) for x in all9 if bc(x)==h)
    assert data['TV'][h]==[counts[j] for j in range(10)]
for start in range(5):
    unfinished=[F(0)]+[F(1)]*4
    for t in range(33):
        assert unfinished[start]==F(data['unfinished'][start][t])
        unfinished=[sum(F(p)*n/comb(9,h) for p,n in zip(unfinished,row))
                    for h,row in enumerate(data['TV'][:5])]
E=list(map(F,data['expected_blocks']))
assert E==[0,1,F(3,2),F(107,44),F(195,44)]
for h in range(1,5):
    assert E[h]==1+sum(E[j]*n/comb(9,h) for j,n in enumerate(data['TV'][h][:5]))
print('TV hitting probabilities and means passed.')

A,B=map(bits,('101110000','100010000'))
for k,x in zip('AB',(A,B)):
    q=data['question104'][k]
    first=apply(x,[184]*3+[232]*4)
    assert q['initial']==text(x) and q['at_least_five']==text(first)=='0'*9
    for after,name in [(x,'at_least_four'),(first,'after_first_read')]:
        assert q[name]==text(apply(after+(3<<9),[184]*4+[232]*5,11),11)
plan=data['plan']
def check_plan(blocks):
    S=[set(range(5)),set(range(5,10))]
    for i,block in enumerate(blocks):
        S=[{bc(apply(x,block)) for x in all9 if bc(x) in part} for part in S]
        assert not (S[0]&S[1])
        if blocks==plan: assert [sorted(v) for v in S]==data['boundaries'][i+1]
    assert S==[{0},{9}]
check_plan(plan)
check_plan(results[2]['witness'])
for x in all9:
    y=x
    for i,(block,e) in enumerate(zip(plan,data['example'])):
        assert sorted(e['order'])==list(range(1,10))
        y=bits(''.join(text(y)[k-1] for k in e['order']))
        if x==A: assert text(y)==e['start']
        y=apply(y,block)
        if x==A: assert text(y)==e['after'] and bc(y)==[2,4,7,5,0][i]
    assert y==511*(bc(x)>=5)
print('Boundary sets, all inputs on the fixed tape, both probes and example passed.')

# All 256 rules, closure up to 2. Rotations commute with every rule,
# so one representative per necklace suffices (no reflection quotient).
X=[x for x in all9 if x==min(rotate(x,k) for k in range(9))]
assert len(X)==60
G=[[bitstep(x,r) for x in all9] for r in range(256)]
maps=set()
safe=[]
for length in (1,2):
    for rules in product(range(256),repeat=length):
        row=[0]*10
        for x in X:
            y=x
            for r in rules: y=G[r][y]
            row[bc(x)] |= 1<<bc(y)
        maps.add(tuple(row))
        if length==1 and all(not a&b for a in row[:5] for b in row[5:]):
            safe.append(rules[0])
            assert row==[1<<i for i in data['one_step'][str(rules[0])]]
    def reach(a,row):
        out=0
        for i in range(10):
            if a>>i&1: out|=row[i]
        return out
    closed={(31,992)}
    todo=list(closed)
    while todo:
        a,b=todo.pop()
        for row in maps:
            p,q=reach(a,row),reach(b,row)
            if not p&q and (p,q) not in closed:
                closed.add((p,q))
                todo.append((p,q))
    got=results[length-1]
    assert set(map(tuple,got['closed_pairs']))==closed and (1,512) not in closed
    assert got['minimum']==None and len(maps)==got['relations']
    print('L <=',length,'relations:',len(maps),'disjoint support pairs:',len(closed))
assert safe==[15,29,51,71,85,170,184,204,226,240]
assert results[2]['minimum']==sum(map(len,plan))==13
print('All checks passed. Run search.cpp to reproduce the 64-rule optimization.')
