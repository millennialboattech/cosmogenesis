"""Score ITG-015 data. Python 3.10+ standard library. Counts only, no clock."""
from fractions import Fraction as Q
import csv,json,sys
from pathlib import Path
alphabet="0123456789ABCDEFGHIJKLMNOPQRSTUV"
steps=[100,1000,10000,100000]
def metrics(counts,side):
    # Mean of bit 0, bit 1 and their xor for skip/enable. No access to assignment.
    pairs=[[0]*4 for _ in range(2)]
    for code,count in enumerate(counts):
        pairs[code//16][(code>>(0 if side else 2))&3]+=count
    def means(p):
        n=sum(p)
        assert n>0
        return [Q(p[2]+p[3],n),Q(p[1]+p[3],n),Q(p[1]+p[2],n)]
    off,on=map(means,pairs)
    return [v-u for u,v in zip(off,on)],pairs

def counter(h):
    # Only the signed sum over consecutive blocks is needed for this observer.
    return sum(n*(1 if c>=16 else -1)*(int(((c//4)%4) in (1,2))-int(c%4 in (1,2)))
               for c,n in enumerate(h))
def read_law(px):
    if px>=Q(90,109):return '2'
    if px>=Q(20,27):return 'A'
    return 'B'

def main(folder):
    with (folder/"counts.csv").open() as f:rows=list(csv.DictReader(f))
    with (folder/"permuted.csv").open() as f:shuffled=list(csv.DictReader(f))
    assert len(rows)==len(shuffled)
    raw=''.join((folder/'diary.txt').read_text().split())
    assert len(rows)==216*4 and len(raw)==steps[-1] and set(raw)<=set(alphabet)
    trials=[];prev=None;seeds=set()
    for row,sham in zip(rows,shuffled):
        n,side,trial,seed=map(int,(row['N'],row['side'],row['trial'],row['base_seed']))
        world=row['world']
        if n==100:
            assert seed not in seeds
            seeds.add(seed)
            prev=[0]*32
            trials.append(dict(world=world,trial=trial,side=side,series=[]))
        game=trials[-1]
        assert game['world']==world and game['trial']==trial and game['side']==side and n==steps[len(game['series'])]
        h=[int(row["c"+c]) for c in alphabet]
        assert sum(h)==n and all(x>=y for x,y in zip(h,prev))
        if len(trials)==1:assert h==[raw[:n].count(c) for c in alphabet]
        prev=h
        hc=[int(sham['c'+c]) for c in alphabet]
        assert all(row[k]==sham[k] for k in ('N','side','base_seed','world','trial'))
        assert sum(h[16:])==sum(hc[16:])
        assert all(h[i]+h[i+16]==hc[i]+hc[i+16] for i in range(16))
        sl,spl=metrics(hc,0);sr,spr=metrics(hc,1)
        placebo=int(sl[2]<sr[2])
        l,pl=metrics(h,0);r,pr=metrics(h,1)
        # Fixed tie rule: choose left. Endpoint-only columns are diagnostics.
        guess=int(l[2]<r[2])
        game['series'].append(dict(counter=counter(h),random_counter=counter(hc),
                                   read_law=read_law(Q(sum(pl[a][2]+pl[a][3] for a in (0,1)),n)),
                                   values=[list(map(float,l)),list(map(float,r))],perm=placebo,sham=[spl,spr],
                                   pick=guess,tie=l[2]==r[2],pairs=[pl,pr]))
    groups={}
    for name in ['all']+list(dict.fromkeys(g['world'] for g in trials)):
        games=[g for g in trials if name=='all' or g['world']==name]
        stats=[]
        for j,n in enumerate(steps):
            data=[(g['side'],g['series'][j]) for g in games]
            def avg(side):
                return [sum(u['values'][s^side][i] for s,u in data)/len(data) for i in range(3)]
            stats.append(dict(N=n,total=len(data),
                              counter_ok=sum(int(d['counter']<0)==s for s,d in data),
                              counter_ties=sum(d['counter']==0 for s,d in data),
                              random_ok=sum(int(d['random_counter']<0)==s for s,d in data),
                              law_ok=sum(g['series'][j]['read_law']==('2' if g['world']=='A2' else g['world'][0]) for g in games),
                              correct=sum(d['pick']==s for s,d in data),
                             ties=sum(d['tie'] for s,d in data),permuted=sum(d['perm']==s for s,d in data),own=avg(0),other=avg(1)))
        groups[name]=stats
    assert len(seeds)==216 and all(len(g['series'])==4 for g in trials)
    print(json.dumps(dict(steps=steps,groups=groups,example=trials[0],trials=trials),separators=(',',':'),allow_nan=False))
if __name__=='__main__':
    if not __debug__:raise RuntimeError("Enable assertions")
    main(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent)
