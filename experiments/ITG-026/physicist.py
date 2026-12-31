"""ITG-026. Python 3.10+. stdout is deterministic UTF-8 JSON.
Only the experiment runner knows the physical world. The planner is a
function of the past local observations and the two declared budgets.
"""
import json
from itertools import combinations
from functools import lru_cache

@lru_cache(None)
def table(rule):
    return ''.join(str((rule >> j) & 1) for j in range(8))

def step(s, rule):
    bits = table(rule)
    t = s[-1] + s + s[0]
    return ''.join(bits[int(t[i:i+3], 2)] for i in range(len(s)))

def view(s):
    return s[-1] + s[:2]

def shift(s, d):
    d %= len(s)
    return s[-d:] + s[:-d]

def inputs(rule):
    return sum(any((rule >> i ^ rule >> (i ^ mask)) & 1
                   for i in range(8)) for mask in (1,2,4))

@lru_cache(None)
def conserving():
    # Necessary tests. The five survivors have explicit count-preserving
    # descriptions for all lengths; see the mathematical note.
    words = [f'{i:0{n}b}' for n in range(3,9) for i in range(1 << n)]
    return tuple(r for r in range(256) if all(
        step(w, r).count('1') == w.count('1') for w in words))

def learn(past, cap):
    """Prior: the unperturbed phase is a rigid shift by -1, 0 or 1.
    This exercise concerns changing center histories, covering every site.
    """
    if len(past)<cap or len({w[1] for w in past})<2:
        raise ValueError('Need a moving record covering the size bound.')
    period = next(p for p in range(1,cap+1) if past[p:] == past[:-p])
    candidates = {}
    for n in range(3, cap+1):
        for d in (-1,1): # d=0 is impossible for a changing center
            slots = [None]*n
            conflict = False
            for t, w in enumerate(past):
                for j, bit in enumerate(w,-1):
                    i = (j-d*t)%n
                    if slots[i] not in (None,bit):
                        conflict = True
                        break
                    slots[i] = bit
                if conflict: break
            if conflict: continue
            start = ''.join(slots)
            for rule in conserving():
                if step(start,rule)==shift(start,d):
                    candidates[n,rule]=shift(start,d*len(past))
    assert candidates
    return period, dict(sorted(candidates.items(),
        key=lambda item:(item[0][0],inputs(item[0][1]),item[0][1])))

def actions(p):
    return [(0,0)] + [(w,d) for w in range(p) for d in (-1,1)]

def action_id(a):
    w,d=a
    return str(w)+('L' if d<0 else 'R') if d else 'idle'

def name(h):
    n,r=h
    return str(n)+{184:'T',240:'S'}.get(r,'#'+str(r))

def swap(s,d,spacing):
    assert len(s)%spacing==0 and spacing>=3
    out=list(s)
    for i in range(0,len(s),spacing):
        out[i],out[i+d]=s[i+d],s[i]
    return ''.join(out)

def trajectory(s,rule,a,H,spacing):
    w,d=a
    for _ in range(w):
        s=step(s,rule)
    s=swap(s,d,spacing)
    for _ in range(H+1-w):
        yield s
        s=step(s,rule)

def score(a, forecasts):
    w,d=a
    splits = []
    for u,v in combinations(forecasts.values(),2):
        first = next((k for k,(x,y) in enumerate(zip(u,v)) if x!=y),None)
        if first is not None:
            splits.append(w+first)
    return dict(action=action_id(a),wait=w,side=d,
        classes=len(set(map(tuple,forecasts.values()))),pairs=len(splits),
        worst=max(splits,default=None),total=sum(splits))

def rank(row):
    return (-row['pairs'],row['worst'] or 0,row['total'],row['wait'],row['side'])

def plan(past,cap,H):
    p,candidates=learn(past,cap)
    forecasts={}
    for a in actions(p):
        forecasts[a]={name((n,r)):list(map(view,trajectory(s,r,a,H,n)))
                      for (n,r),s in candidates.items()}
    scores=sorted([score(a,fs) for a,fs in forecasts.items()],key=rank)
    return p,candidates,scores,forecasts

def ledger(forecasts,actual):
    live=list(forecasts)
    for k,v in enumerate(actual):
        best=live[0]
        predicted=forecasts[best][k]
        prev=live
        live=[h for h in live if forecasts[h][k]==v]
        assert live
        yield dict(k=k,before=best,predicted=predicted,observed=v,
                   surprised=predicted!=v,eliminated=[h for h in prev if h not in live],
                   live=live,after=live[0])

def history(s,r,length):
    past=[]
    for _ in range(length):
        past.append(view(s))
        s=step(s,r)
    return past,s

def exercise(cap=45,H=45):
    past,_=history('001010101'*3,184,90)
    p,cands,scores,forecasts=plan(past,cap,H)
    a=scores[0]['wait'],scores[0]['side']
    fs=forecasts[a]
    worlds=[]
    for (n,r),s in cands.items():
        # Generate the real observations separately from the agent.
        data,current=history('001010101'*(n//9),r,90)
        assert data==past and s==current
        for gap in range(p,n+1,p):
            if n%gap: continue
            path=list(trajectory(current,r,a,H,gap))
            actual=list(map(view,path))
            log=list(ledger(fs,actual))
            assert actual==fs[name((gap,r))]
            assert log[-1]['live']==[name((gap,r))]
            worlds.append(dict(n=n,rule=r,gap=gap,actors=n//gap,
                one_actor_answer=log[-1]['after'],
                first_unique=next(e['k'] for e in log if len(e['live'])==1),
                possible_sizes=[m for m,rr in cands if rr==r and m%gap==0],
                events=[e for e in log if e['eliminated'] or not e['k']]))
    return dict(cap=cap,horizon=H,passive=past,period=p,
                rules=conserving(),candidates={name(h):s for h,s in cands.items()},
                scores=scores,forecasts={action_id(b):f for b,f in forecasts.items()},
                worlds=worlds)

if __name__=='__main__':
    print(json.dumps(exercise(),indent=2))

