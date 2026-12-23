"""Score single-port differences without reading the assignment key, then unblind."""
from pathlib import Path
import json,csv,sys
from fractions import Fraction as Q
alphabet="0123456789ABCDEF"
steps=[100,1000,10000,100000]
def decide(h):
    totals=[sum(h[i:i+4]) for i in range(0,16,4)]
    changed=[h[i+1]+h[i+2] for i in range(0,16,4)]
    d=[Q(x,n) for x,n in zip(changed,totals)]
    return dict(rates=list(map(float,d)),changed=changed,totals=totals,
                pick=int(d[1]<d[2]),tie=d[1]==d[2])
def main(d):
    games=[]
    raw=''.join((d/'diary.txt').read_text().split())
    assert len(raw)==steps[-1] and set(raw)<=set(alphabet)
    with (d/'counts.csv').open() as f:
        for row in csv.DictReader(f):
            n=int(row['N'])
            h=[int(row['c'+x]) for x in alphabet]
            if n==100:
                games.append(dict(series=[]));prev=[0]*16
            assert n==steps[len(games[-1]['series'])]
            assert int(row['id'])==len(games) and sum(h)==n and all(a>=b for a,b in zip(h,prev))
            if len(games)==49:assert h==[raw[:n].count(a) for a in alphabet]
            games[-1]['series'].append(decide(h));prev=h
    with (d/'key.csv').open() as f:keys=list(csv.DictReader(f))
    assert len(games)==len(keys)==384 and len({r['seed'] for r in keys})==384
    for i,(game,key) in enumerate(zip(games,keys),1):
        assert int(key['id'])==i and len(game['series'])==4
        game.update(world=key['world'],trial=int(key['trial']),direct=int(key['direct']))
    groups={}
    for w in ['clean']+list(dict.fromkeys(t['world'] for t in games)):
        gs=[t for t in games if (t['world'] not in ['A2','A3weak'] if w=='clean' else t['world']==w)]
        assert len(gs)==(288 if w=='clean' else 48)
        groups[w]=[]
        for j,n in enumerate(steps):
            a=[(g['series'][j],g['direct']) for g in gs]
            def delta(op):
                return sum(u['rates'][1+(side^op)]-u['rates'][0] for u,side in a)/len(a)
            groups[w].append(dict(n=n,total=len(a),hits=sum(s['pick']==y for s,y in a),
                                   ties=sum(s['tie'] for s,y in a),local=delta(0),other=delta(1)))
    print(json.dumps(dict(steps=steps,groups=groups,games=games),separators=(',',':')))
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Run with assertions')
    main(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent)
