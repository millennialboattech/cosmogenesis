"""Independent replay. Run with python3 -I verify.py in any directory."""
from pathlib import Path
from itertools import product, combinations
from collections import Counter
import json
import runpy
import contextlib,io
here=Path(__file__).resolve().parent
capture=io.StringIO()
with contextlib.redirect_stdout(capture):
    prog=runpy.run_path(str(here/'physicist.py'),run_name='__main__')
assert capture.getvalue()==(here/'records.json').read_text(encoding='utf8')
j=json.loads(capture.getvalue())
def evolve(s,r):
    if r=='S':return s[-1:]+s[:-1]
    assert r=='T'
    x=list(s)
    for i in range(len(s)):
        if (s[i-1],s[i])==('1','0'):
            x[i-1],x[i]='0','1'
    return ''.join(x)
def eye(s):return s[-1]+s[0]+s[1]
def shoot(n,r,space,w,d,H):
    s='001010101'*(n//9)
    views=[]
    for i in range(90+w):
        views.append(eye(s))
        s=evolve(s,r)
    assert views[:90]==j['passive']
    a=list(s)
    for i in range(0,n,space):
        a[i],a[i+d]=a[i+d],a[i]
    s=''.join(a)
    out=[]
    for k in range(H-w+1):
        out.append(eye(s))
        s=evolve(s,r)
        assert s.count('1')==4*n//9
    return tuple(out)
# Independent rule screen using all length-8 words only.
def check_rule(code):
    for v in product([0,1],repeat=8):
        if sum(v)!=sum((code>>(4*v[i-1]+2*v[i]+v[(i+1)%8]))&1 for i in range(8)):
            return False
    return True
assert [r for r in range(256) if check_rule(r)]==j['rules']==[170,184,204,226,240]
assert j['passive']==('100 010 101 010 101 010 101 010 001 '.split())*10
assert j['period']==9
assert list(j['candidates'])==[str(n)+r for n in range(9,46,9) for r in 'ST']
assert all(s=='001010101'*(int(h[:-1])//9) for h,s in j['candidates'].items())

def evaluate(h,w):
    # Number of unresolved pairs at each instant, via prefix multiplicities.
    times=[]
    last=len(h)*(len(h)-1)//2
    for k in range(len(h[0])):
        sizes=Counter(v[:k+1] for v in h)
        now=sum(m*(m-1)//2 for m in sizes.values())
        times += [w+k]*(last-now)
        last=now
    return (len(sizes),len(times),max(times,default=None),sum(times))
assert len(j['scores'])==19
assert set(j['forecasts'])=={'idle'}|{str(w)+d for w in range(9) for d in 'LR'}
gaps=[(n,r,b) for n in range(9,46,9) for r in 'ST' for b in range(9,n+1,9) if n%b==0]
expanded=[]
for a in j['scores']:
    w,d=a['wait'],a['side']
    key='idle' if not d else str(w)+('L' if d==-1 else 'R')
    assert a['action']==key
    fs=j['forecasts'][key]
    assert list(fs)==list(j['candidates'])
    for h,y in fs.items():
        n=int(h[:-1])
        assert list(shoot(n,h[-1],n,w,d,45))==y
    assert evaluate([tuple(x) for x in fs.values()],w)==tuple(a[k] for k in ('classes','pairs','worst','total'))
    all_views=[shoot(n,r,b,w,d,45) for n,r,b in gaps]
    for (n,r,b),y in zip(gaps,all_views):
        assert tuple(fs[str(b)+r])==y
    _,p,l,t=evaluate(all_views,w)
    expanded.append((-p,l or 0,t,key))
assert min(expanded)==(-168,36,1046,'1L')
assert min((-a['pairs'],a['worst'] or 0,a['total'],a['action']) for a in j['scores'])==(-45,36,410,'1L')
assert j['scores'][0]['action']=='1L'
print('PASS: 256 rules, passive trace, 19 actions × 10 solo and × 20 regularly spaced worlds')
fs=j['forecasts']['1L']
assert len(j['worlds'])==len(gaps)==20
for e,(n,r,b) in zip(j['worlds'],gaps):
    assert (e['n'],e['gap'],e['actors'],e['rule'])==(n,b,n//b,184 if r=='T' else 240)
    obs=shoot(n,r,b,1,-1,45)
    events=[]
    live=list(fs)
    unique=None
    for k,o in enumerate(obs):
        old=live
        live=[h for h,y in fs.items() if tuple(y[:k+1])==obs[:k+1]]
        pred=fs[old[0]][k]
        if old!=live or k==0:
            events.append(dict(k=k,before=old[0],predicted=pred,observed=o,
                surprised=pred!=o,eliminated=[h for h in old if h not in live],live=live,after=live[0]))
        if len(live)==1 and unique is None:unique=k
    assert events==e['events'] and e['first_unique']==unique==min(35,b-1)
    assert e['one_actor_answer']==str(b)+r
    assert e['possible_sizes']==[m for m,c,g in gaps if (c,g)==(r,b)]
print('PASS: all eliminations and predicted/observed triples, including the 3-actor counterexample')
for r in 'ST':
    hist={n:shoot(n,r,n,1,-1,225) for n in range(9,217,9)}
    for n,m in combinations(hist,2):
        assert next(i for i,(a,b) in enumerate(zip(hist[n],hist[m])) if a!=b)==n-1
print('PASS: first disagreement n-1 for every pair up to 216 lights, both rules')
for cap in (27,36,45,63,90):
    p,c,rows,f=prog['plan'](j['passive'],cap,cap)
    assert p==9 and len(c)==2*(cap//9)
    assert rows[0]['action']=='1L'
    assert rows[0]['pairs']==len(c)*(len(c)-1)//2
    print(f'cap = H = {cap:2d} | {len(c):2d} candidates | winner 1L | {rows[0]["pairs"]} pairs')

