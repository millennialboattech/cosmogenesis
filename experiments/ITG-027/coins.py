"""ITG-027 | Python 3.10+ | JSON on stdout. No RNG used in the proofs."""
from functools import lru_cache
from itertools import product
import json

BASE = '100101010'   # ITG-026, after waiting one tick, before swapping
H = 28
MASKS = [''.join(x) for x in product('01', repeat=3)]
LAWS = 'TS'
SEATS = (0, 9, 18)

def step(s, law):
    if law == 'S':
        return s[-1:] + s[:-1]
    assert law == 'T'
    # Read each site's old color and the two old neighbors.
    return ''.join(s[i-1] if x == '0' else s[(i+1)%len(s)] for i,x in enumerate(s))

def swap(s, sites, side=-1):
    out = list(s)
    for i in sites:
        j=(i+side)%len(s)
        out[i],out[j]=s[j],s[i]
    return ''.join(out)

def view(s, i=0):
    return s[i-1]+s[i]+s[(i+1)%len(s)]

def solo(bit, law, d, end=H):
    s=BASE*d
    if bit=='1':
        s=swap(s,[0])
    for _ in range(end+1):
        yield view(s)
        s=step(s,law)

@lru_cache(None)
def references(bit):
    return {f'{9*d}{law}':tuple(solo(bit,law,d))
            for d in range(1,6) for law in LAWS}

def local(bit, seq):
    """Given only own coin and local observations, eliminate solitary worlds.
    The first empty cell is absorbing. We never use a reply to certify its sender.
    """
    refs=references(bit)
    live=list(refs)
    for k,x in enumerate(seq):
        before=live
        live=[h for h in before if refs[h][k]==x]
        if not live:
            return dict(first=k,seen=x,prior=before,
                        expected=sorted({refs[h][k] for h in before}),remaining=[])
    return dict(first=None,seen=None,prior=None,expected=None,remaining=live)

def reply_now(bit, seq):
    """Local decision. Never use the law, ring length or another seat's coin."""
    k=len(seq)-1
    return (bit=='0' and 9<=k<=11 and seq[8]=='000'
            and seq[-1].startswith('01')
            and not any(w.startswith('01') for w in seq[9:-1]))

def restart(bit, seq):
    """Per-seat policy for the repeated reply protocol. Time is round-relative."""
    if local(bit,seq)['first'] is not None:
        return ('done',None)
    if bit=='0':
        return ('wait',36)
    if seq[8][0]=='1':
        return ('unknown',None)   # no justified local reset
    if seq[1]=='010':
        return ('drift',37)
    assert seq[1]=='110'
    return ('undo36',45)

def run(mask,law,reply,initial=None):
    assert len(mask)==3 and law in LAWS
    s=BASE*3 if initial is None else initial
    assert s==BASE*3
    s=swap(s,[i for i,b in zip(SEATS,mask) if b=='1'])
    seq=[[] for _ in mask]
    states=[]
    answers=[]
    for k in range(H+1):
        states.append(s)                 # k=0 after opening, k>0 before replies
        actors=[]
        for i,(seat,b) in enumerate(zip(SEATS,mask)):
            seq[i].append(view(s,seat))
            if reply and reply_now(b,seq[i]):
                assert local(b,seq[i])['first']==8
                actors.append(seat)
                answers.append(dict(index=i,k=k,seen=seq[i][-1]))
        s=step(swap(s,actors),law)
    readings=[local(b,x) for b,x in zip(mask,seq)]
    out=dict(mask=mask,law=law,reply=reply,answers=answers,states=states,
             views=seq,readings=readings,first=[v['first'] for v in readings])
    if reply:
        decisions=[restart(b,x) for b,x in zip(mask,seq)]
        assert len(set(decisions))==1  # checked after independent decisions
        mode,tick=decisions[0]
        out['mode']=mode
        out['next_tick']=tick
        if tick is not None:
            for t in range(H+1,tick):
                if mode=='undo36' and t==36:
                    s=swap(s,SEATS)
                s=step(s,law)
            assert s==BASE*3
            out['next_state']=s
    return out

def series(masks,law):
    """Continuation uses the actual last state. No external assignment between rounds."""
    s=BASE*3
    clock=0
    for mask in masks:
        row=run(mask,law,True,s)
        tick=row['next_tick']
        yield dict(mask=mask,start=clock,mode=row['mode'],
            end=clock+(tick if tick is not None else max(row['first'])))
        if tick is None:
            return
        clock+=tick
        s=row['next_state']

def summary(rows):
    counts=[sum(x is not None for x in r['first']) for r in rows]
    return dict(trials=len(rows),any=sum(n>0 for n in counts),
                specified=sum(r['first'][0] is not None for r in rows),
                all=sum(n==3 for n in counts),distribution=[counts.count(j) for j in range(4)])

def main():
    res=dict(start=BASE,window_end=H,solitary={b:references(b) for b in '01'},runs={},
             statistics={},examples={},fair_by_round=[])
    for law in LAWS:
        for reply in (False,True):
            key=law+('+' if reply else '-')
            rows=[run(mask,law,reply) for mask in MASKS]
            res['runs'][key]=rows
            res['statistics'][key]=summary(rows)
        res['examples'][law]=list(series(['000','111','100'],law))
    for r in range(1,7):
        # Enumerate the no-success prefixes, each consisting of 000 or 111.
        fail=sum(1 for _ in product(['000','111'],repeat=r))
        res['fair_by_round'].append(dict(round=r,total=8**r,all=8**r-fail,unresolved=fail))
    return res
if __name__=='__main__':
    print(json.dumps(main(),indent=2))

