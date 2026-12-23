"""Independent finite checks, using full configurations rather than a count recursion."""
from itertools import product
from pathlib import Path
from fractions import Fraction as Q
import json,sys
def need(c):
    if not c:raise RuntimeError("verification: unexpected value")
def weight(target,sched,start=0,h=1):
    # Initial orientation h everywhere. Any boards already replaced are fixed.
    row=[h]*9
    i=start
    count=1
    for b in sched:
        vote=sum(row[:i]+row[i+b:])
        k=5 if vote>0 else 1 if vote<0 else 3
        for j in range(i,i+b):
            row[j]=target[j]
            count*=k if row[j]>0 else 6-k
        i+=b
    need(i==9)
    return count
def main(d):
    data=json.loads((d/'theory.json').read_text())
    sim=json.loads((d/'results.json').read_text())
    need(len(data['all'])==len(set(tuple(row['s']) for row in data['all']))==256)
    states=list(product([-1,1],repeat=9))
    for row in data['all']:
        plus=minus=0
        for x in states:
            mass=weight(x,row['s'])
            if sum(x)>0:plus+=mass
            else:minus+=mass
        need(plus+minus==6**9)
        need(Q(plus,6**9)==Q(row['exact']))
    need([x['s'] for x in data['all'] if x['value']==max(i['value'] for i in data['all'])]==[[8,1]])
    for j,row in enumerate(data['practice']):
        prob=0
        for rest in product([-1,1],repeat=9-j):
            x=(1,)*j+rest
            if sum(x)>0:prob+=weight(x,[1]*(9-j),j)
        need(Q(prob,6**(9-j))==Q(row['exact']))
        need(int(sum([-1]*j+[1]*(9-j))>0)==row['archive'])
    # One-round distribution depends on the remaining ninth board only.
    # Calculate the joint law (ninth board, current vote) for both signs.
    hist={}
    for h in [-1,1]:
        part={(u,v):Q() for u,v in product([-1,1],repeat=2)}
        for x in states:
            part[x[-1],1 if sum(x)>0 else -1]+=Q(weight(x,[8,1],h=h),6**9)
        need(sum(part.values())==1)
        hist[h]=part
    # True inheritance versus independent reset: same unconditional endpoint law.
    for x in states:
        real=(weight(x,[8,1],h=1)+weight(x,[8,1],h=-1))
        votes=x[:8].count(1)
        # An independent fair cue, eight noisy reports, and a last board.
        last=(votes-4)*x[8]
        copy=(5**votes+5**(8-votes))*(5 if last>0 else 1 if last<0 else 3)
        need(real==copy)
    p=q=Q(1)
    checkpoints={x['m']:x for x in data['cycles']}
    for m in range(1,65):
        def prob(state,coord):
            return sum(w*v for k,w in [(1,state),(-1,1-state)]
                       for t,v in hist[k].items() if t[coord]==1)
        y=prob(p,1)
        p,q=prob(p,0),prob(q,1)
        if m in checkpoints:
            row=checkpoints[m]
            need(float(y)==row['agreement'] and float(q)==row['aligned'])
    words=(d/'training.txt').read_text().splitlines()
    need(sum(sum(1 if c=='+' else -1 for c in w[1:])==0 for w in words)==sim['ties'])
    need(sum(w.count('+')>=5 for w in words)==sim['train_correct'])
    need(len(words)==sim['N']==32768)
    for z,t in zip(sim['results'],data['details']):
        need(z['s']==t['s'])
        for x,y in [('stay','value'),('target','target'),('split','contrast'),('first','first')]:
            need(abs(z[x]/sim['N']-t[y])<.02)
    need(sim['results'][-1]['first']==sim['results'][-1]['split']==0)
    print('PASS: 256 schedules x 512 endpoints, 10 practice times, two 64-round recursions and training counts.')
if __name__=='__main__':main(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent)
