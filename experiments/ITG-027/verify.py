"""Independent finite checks for ITG-027; Python 3.10+ without -O."""
import json,contextlib,runpy,io
from pathlib import Path
from itertools import product
from functools import lru_cache
from fractions import Fraction

if not __debug__: raise RuntimeError('Run without -O, since checks use assertions.')
root=Path(__file__).resolve().parent
raw=(root/'records.json').read_text()
with contextlib.redirect_stdout(io.StringIO()) as cap:
    impl=runpy.run_path(str(root/'coins.py'),run_name='__main__')
assert raw==cap.getvalue()
data=json.loads(raw)
base='100101010'
masks=[f'{b:03b}' for b in range(8)]

def move(x,R):
    if R=='S':return x[-1:]+x[:-1]
    out=list(x)
    for j in range(len(x)):
        if x[j-1]+x[j]=='10':
            out[j-1],out[j]='0','1'
    return ''.join(out)

def change(x,i,d=-1):
    a=list(x)
    j=(i+d)%len(a)
    a[i],a[j]=a[j],a[i]
    return ''.join(a)

def see(x,i):
    return ''.join(x[(i+t)%len(x)] for t in [-1,0,1])

@lru_cache(None)
def solo(b,R,d):
    s=base*d
    if b=='1':s=change(s,0)
    out=[]
    for k in range(100):
        out.append(see(s,0))
        s=move(s,R)
    return tuple(out)
@lru_cache(None)
def family(b):
    return {f'{9*d}{R}':solo(b,R,d)[:29] for d in range(1,6) for R in 'ST'}

def eliminate(b,v):
    # Latest first discrepancy across whole rival histories.
    hits={}
    for key,ref in family(b).items():
        hits[key]=next((i for i,(a,c) in enumerate(zip(ref,v)) if a!=c),29)
    k=max(hits.values())
    live=sorted(h for h in hits if hits[h]==k)
    if k==29:return (None,live,None,None)
    return (k,[],live,sorted({family(b)[h][k] for h in live}))

def independent(mask,R,when=None,side=-1):
    x=''.join('000101010' if b=='1' else base for b in mask)
    x=list(x)
    for i,b in enumerate(mask):
        if b=='1':x[9*i-1]='1'
    x=''.join(x)
    traces=[[],[],[]]
    panel=[]
    log=[]
    for t in range(29):
        assert x.count('1')==12
        panel.append(x)
        for i,z in enumerate(traces):z.append(see(x,9*i))
        if t==when:
            # Only an observer downstream of a 1, with own bit 0, saw 000 at k=8.
            for i,b in enumerate(mask):
                if b=='0' and mask[i-1]=='1':
                    assert traces[i][8]=='000'
                    log.append(dict(index=i,k=t,seen=traces[i][t]))
                    x=change(x,9*i,side)
        x=move(x,R)
    readings=[eliminate(b,v) for b,v in zip(mask,traces)]
    return panel,traces,log,readings

for b in '01':
    assert {k:list(v) for k,v in family(b).items()}==data['solitary'][b]
    for R in 'TS':
        for d in range(1,26):
            y=solo(b,R,d)
            assert y[:29]==solo(b,R,min(d,4))[:29]
            assert impl['local'](b,y[:29])['first'] is None
            mode,tick=impl['restart'](b,y[:29])
            if b=='1' and d>1:
                assert mode=='unknown' and tick is None
                continue
            s=base*d
            if b=='1':s=change(s,0)
            for t in range(tick):
                if t==36 and mode=='undo36':s=change(s,0)
                s=move(s,R)
            assert s==base*d
print('PASS | solo prefixes, no false positive, restart or abstain up to 225 lamps')

for R in 'TS':
    for plus in (False,True):
        key=R+('+' if plus else '-')
        rows=data['runs'][key]
        assert [r['mask'] for r in rows]==masks
        for row in rows:
            m=row['mask']
            when=(10 if R=='T' else 11) if plus else None
            states,traces,ans,reads=independent(m,R,when)
            assert (states,traces,ans)==(row['states'],row['views'],row['answers'])
            for j,(v,r) in enumerate(zip(reads,row['readings'])):
                k,left,pred,expected=v
                assert r['first']==row['first'][j]==k
                assert sorted(r['remaining'])==left
                assert (sorted(r['prior']) if r['prior'] is not None else None)==pred
                assert r['expected']==expected and r['seen']==(None if k is None else traces[j][k])
                if not plus:
                    assert [int(traces[j][9*z-1][0]=='0') for z in (1,2,3)]==[int(m[(j-z)%3]) for z in (1,2,3)]
            if plus:
                if m in ['000','111']:
                    assert row['next_tick']==(36 if m=='000' else 37 if R=='T' else 45)
                    assert row['next_state']==base*3
                else: assert row['mode']=='done'
        assert [sum(t is not None for t in row['first']) for row in rows]==(
            [0,3,3,3,3,3,3,0] if plus else [0,2,2,3,2,3,3,0])
        stats=data['statistics'][key]
        assert [stats[x] for x in ('any','specified','all')]==([6,6,6] if plus else [6,5,3])
    # All fixed single-swap times for the unique k=8 witness. Later moves cannot beat k=28.
    candidates=[]
    for when,side in product(range(8,29),(-1,1)):
        trial=[q[0] for m in masks[1:-1] for q in independent(m,R,when,side)[3]]
        if None not in trial:candidates.append((max(trial),when,side))
    first=min(candidates)[0]
    winners=[(k,d) for v,k,d in candidates if v==first]
    assert (first,winners)==((18,[(10,-1)]) if R=='T' else (28,[(11,-1),(12,1)]))
    print(f'PASS | {R}: all 16 runs, witness histories, 42 possible replies, earliest worst finish {first}: {winners}')
    # Uninterrupted execution. Check every possible homogeneous prefix up to length 5.
    for L in range(6):
        for prefix in product(('000','111'),repeat=L):
            x=base*3
            total_time=0
            for m in prefix:
                if m=='111':
                    for i in [0,9,18]:x=change(x,i)
                tick=(36 if m=='000' else (37 if R=='T' else 45))
                for t in range(tick):
                    if t==36 and R=='S' and m=='111':
                        for i in [0,9,18]:x=change(x,i)
                    x=move(x,R)
                total_time+=tick
            assert x==base*3
            for m in masks[1:-1]:
                chain=list(impl['series'](prefix+(m,),R))
                assert chain[-1]['start']==total_time and chain[-1]['mode']=='done'
                assert chain[-1]['end']==total_time+max(data['runs'][R+'+'][int(m,2)]['first'])
print('PASS | 756 continuation paths, no external reset')
for rec in data['fair_by_round']:
    r=rec['round']
    assert rec['total']==8**r and rec['all']==8**r-2**r and rec['unresolved']==2**r
    assert Fraction(rec['all'],rec['total'])==1-Fraction(1,4)**r
a,b=[data['runs'][k][4] for k in ('T-','T+')]
for t in range(11,18):
    assert [j for j,(x,y) in enumerate(zip(a['states'][t],b['states'][t])) if x!=y]==list(range(18-t,t))
assert a['views'][0][:17]==b['views'][0][:17] and (a['views'][0][17],b['views'][0][17])==('100','101')
print('PASS | 6 exact probabilities, T 100 backward front, k=17 counterfactual')

