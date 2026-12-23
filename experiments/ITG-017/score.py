"""ITG-017. Play two matched apparatuses, a no-device baseline, then a crossed test.
The controller receives goals, its own commands and reported success only.
"""
from pathlib import Path
from math import sqrt
import sys,json
N=32768
W=9
def decode(h):
    assert len(h)==19 and set(h)<=set("0123456789ABCDEF")
    seq=[(int(d,16)>>j)&3 for d in h for j in (2,0)]
    return [(1 if u&2 else -1,1 if u&1 else -1) for u in seq]

def run(seq,mode):
    memory=[];trail=[]
    for t,(goal,e) in enumerate(seq):
        fitted=9<=t<=18
        cross=t>=29
        # No knowledge of phases or wires is supplied to this policy.
        correction=1 if len(memory)<W or sum(memory)>0 else -1
        cmd=goal*correction
        outward=-1 if mode=='pen' and (fitted or cross) else 1
        returning=-1 if mode=='mirror' and fitted else 1
        tip=outward*cmd
        report=goal*returning*tip*e
        z=cmd*goal*report
        memory=(memory+[z])[-W:]
        trail.append((goal,cmd,report,z,tip))
    return trail

def blind(records):
    # No latent signs or generator bits are used in this decision.
    return 'pen' if sum(z for g,u,s,z in records)<0 else 'mirror'

def main(path):
    rows=path.read_text().splitlines()
    assert len(rows)==N
    sample=[];eq=0;cross={k:0 for k in (1,3,5,9)}
    stats=[dict(pen=0,mirror=0,diary=0,baseline=0,reverse=0) for _ in range(29)]
    loss=loss2=0
    for i,h in enumerate(rows):
        seq=decode(h)
        a=run(seq,'pen');b=run(seq,'mirror');base=run(seq,'none')
        assert all(x[:4]==y[:4] for x,y in zip(a[:29],b[:29]))
        assert all(a[t][4]==-b[t][4] for t in range(9,19))
        assert all(a[t]==b[t] for t in range(19,29))
        for t in range(29):
            g,u,s,z,y=a[t]
            r=stats[t]
            r['pen']+=int(y==g);r['mirror']+=int(b[t][4]==g)
            r['diary']+=int(s==1);r['baseline']+=int(base[t][4]==g)
            r['reverse']+=int(g!=u)
        v=sum(int(base[t][0]==base[t][4])-int(a[t][0]==a[t][4]) for t in range(19,28))
        loss+=v;loss2+=v*v
        for key,rec in [('pen',a),('mirror',b)]:
            visible=[x[:4] for x in rec]
            eq+=int(blind(visible[10:19])==key)
            for m in cross:cross[m]+=int(blind(visible[29:29+m])==key)
        if i<16:sample.append(h)
    assert eq==N and all(x%2==0 for x in cross.values())
    print(json.dumps(dict(pairs=N,matched=29*N,measurements=stats,diagonal=eq,cross=cross,
        area=loss/N,area_se=sqrt((loss2-loss**2/N)/(N-1)/N),examples=sample),indent=1))
if __name__=='__main__':
    if not __debug__:raise RuntimeError("Do not disable assertions")
    main(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('pulses.txt'))
