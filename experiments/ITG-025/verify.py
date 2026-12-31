"""ITG-025. Independent verification, Python 3.10+ standard library.
No imports from either generating program. Do not run with -O."""
from collections import defaultdict,Counter
from pathlib import Path
import json

read=lambda name:json.loads(Path(__file__).with_name(name).read_text())
d=read('results.json')
cert=read('certificate.json')
M=511
def right(w):return (w>>1)|((w&1)<<8)
def left(w):return ((w<<1)&M)|(w>>8)
def step(w):return ((~w & right(w))|(w & left(w)))&M
def view(w,i):
    j=8-i
    return tuple((x>>j)&1 for x in [right(w),w,left(w)])
def make(w,i):
    h=[]
    for _ in range(27):
        a,b,c=view(w,i)
        h.append(4*a+2*b+c)
        w=step(w)
    return tuple(h)
def bonds(w):return (M^(w^left(w))).bit_count()
def q(w):return abs(9-2*w.bit_count())
stable={w for w in range(512) if bonds(w)==q(w)}
assert len(stable)==d['stable_count']==152
assert {step(step(step(w))) for w in range(512)}==stable
db={w:make(w,8) for w in sorted(stable)}
possible=[defaultdict(set) for _ in range(7)]
for w,h in db.items():
    assert h[:18]==h[9:]
    for k,p in enumerate(possible,1):p[h[:k]].add(q(w))
for k,p in enumerate(possible,1):
    a=d['statistics'][k-1]
    bad={u for u,v in p.items() if 1 in v and len(v)>1}
    assert len(p)==a['histories'] and len(bad)==a['ambiguous_histories']
    assert sum(h[:k] in bad for h in db.values())==a['ambiguous_stable']
    assert sum(db[step(step(step(w)))][:k] in bad for w in range(512))==a['ambiguous_original']
    assert bool(bad)==(k<7)
prefixes=set()
for a,b in d['prefixes']:
    x,y=int(a,2),int(b,2)
    assert db[x][2:7]==db[y][2:7] and (q(x)==1)!=(q(y)==1)
    assert db[x][:2]!=db[y][:2]
    prefixes.add(frozenset([db[x][:2],db[y][:2]]))
assert len(prefixes)==3 and len(set.union(*(set(s)for s in prefixes)))==3

def run(h,target):
    # Seven-frame counter. Compute the unsaturated total too.
    c=0
    for v in h[:6]:
        c=min(2,c+int(v in (0,4,6,7)))
    v=h[6]
    c+=int((v>>2)==((v>>1)&1))+int(((v>>1)&1)==(v&1))
    assert (c<=1)==(target==1)
    e=sum(v in (0,4,6,7) for v in h[:7])+int(v in (0,1,3,7))
    assert (e|1)==target
    b=0
    for j,row in enumerate(d['rules']):
        assert len(row)==8 and len(row[h[j]])==2
        b=int(row[h[j]][b])
        assert b in (0,1)
    assert b==(target==1)
    # Untimed observer via a direct transition matrix. W,0,1,2,3,N,Y.
    st=0
    trans=['55555','05555','02346','05555','11111','01234','22222','55555']
    for j,v in enumerate(h,1):
        st=int(trans[v][st])
        if st>=5:
            assert (st==6)==(target==1)
            return j
    raise AssertionError('no response')
assert len(d['rules'])==12
for w in range(512):
    u=step(step(step(w)))
    for i in range(9):run(make(u,i),q(u))
assert dict(Counter(run(h,q(w)) for w,h in db.items()))=={int(k):v for k,v in d['autonomous_times'].items()}
print('PASS: 512 starts x 9 seats, all three policies, timing bounds, three incompatible prefixes.')

# Independently replay the lower-bound argument as sets of terms. A statement
# is an XOR equal to zero. The unique sentinel stands for the constant 1.
def replay():
    worlds=list(map(lambda s:int(s,2),cert['worlds']))
    assert all(x in stable for x in worlds) and len(set(worlds))==len(worlds)
    h=[db[w] for w in worlds]
    unit={'one'}
    def bit(i,t):
        assert 0<=i<len(h) and 0<=t<=11
        return {h[i][:t]} if t else set()
    def pair(i,j,t):return bit(i,t)^bit(j,t)
    ledger=[]
    def combine(ids):
        result=set()
        for k in ids:
            assert 0<=k<len(ledger)
            result^=ledger[k]
        return result
    for ix,rec in enumerate(cert['steps']):
        tag,*args=rec
        if tag=='goal':
            i,=args
            line=bit(i,11)^(unit if q(worlds[i])==1 else set())
        elif tag=='contradiction':
            assert ix==len(cert['steps'])-1 and combine(args[0])==unit
            print('PASS: 11 frames impossible for one bit.',len(ledger),'checked equalities, then 0 = 1.')
            return
        else:
            t,a,b,*tail=args
            dx=pair(a,b,t);dy=pair(a,b,t+1)
            assert h[a][t]==h[b][t]
            if tag=='same':
                assert combine(tail[0])==dx
                line=dy
            else:
                i,j,*refs=tail
                assert h[i][t]==h[j][t]==h[a][t]
                if tag=='permutation':
                    assert combine(refs[0])==dy^unit
                    line=pair(i,j,t)^pair(i,j,t+1)
                else:
                    assert tag=='constant'
                    assert combine(refs[0])==dx^unit and combine(refs[1])==dy
                    line=pair(i,j,t+1)
        ledger.append(line)
    raise AssertionError('certificate incomplete')
replay()

# Test 65,536 time-independent bit transitions at once by bit-slicing.
# This is a final decision at a common frame, not an asynchronous stopping test.
ALL=(1<<65536)-1
def col(k):
    m=1<<k
    return (ALL//((1<<(2*m))-1))*(((1<<m)-1)<<m)
C=[col(i) for i in range(16)]
mem={w:0 for w in db}
for t in range(27):
    groups=defaultdict(list)
    for w in db:groups[db[w][t]].append(w)
    valid=ALL
    for g in groups.values():
        if len({q(w)==1 for w in g})<2:continue
        first=g[0]
        for w in g[1:]:
            diff=mem[first]^mem[w]
            valid &= diff if (q(w)==1)!=(q(first)==1) else ALL^diff
    assert valid==0
    for w in db:
        i=2*db[w][t]
        mem[w]=C[i]^((C[i]^C[i+1])&mem[w])
print('PASS: no fixed one-bit update succeeds at a common readout time (65,536 tables x 27 phases).')
