"""ITG-019. Independent board-level simulation, Python 3.10+ standard library.
The recorded nine-sign words are the first nine lamp outcomes of ITG-017.
No query of the old scheme is made after a replacement is complete.
"""
from pathlib import Path
import json,random,sys

N=32768
SEED=20261223190000
# Reproduce the part of ITG-017 used by this experiment.
def training(t):
    rng=random.Random(2026122301700+t)
    u=rng.randrange(12)
    edge=u>=8
    same=u<4 or 8<=u<11
    letters=[]
    while len(letters)<9:
        which=rng.randrange(3)
        if which==2:
            if edge:
                if not same or rng.randrange(3)==0:edge=False
            elif rng.randrange(4)==0:edge=True
            continue
        plus=not(edge and same) or rng.randrange(3)==0
        if plus:same=not same
        if which==0:letters.append('+' if plus else '-')
    return ''.join(letters)

def replace(boards,schedule,dice):
    # Simultaneous updates within each batch. Removed boards cannot vote.
    i=0
    for b in schedule:
        score=sum(boards[:i])+sum(boards[i+b:])
        cutoff=5 if score>0 else 1 if score<0 else 3
        boards[i:i+b]=[1 if x<cutoff else -1 for x in dice[i:i+b]]
        i+=b
    assert i==9
    return 1 if sum(boards)>0 else -1

def main(words):
    assert len(words)==N
    cases=[[1]*9,[8,1],[1,8],[3,3,3],[4,5],[5,4],[9]]
    counts=[dict(s=s,stay=0,target=0,split=0,first=0) for s in cases]
    checkpoints=(1,2,5,10,20)
    life=[dict(m=m,plain=0,aligned=0) for m in checkpoints]
    mixed=[dict(p=p,stay=0) for p in [0,3,10,50,100]]
    ties=hit=0
    demos=[]
    for t,word in enumerate(words):
        assert word==training(t)
        rng=random.Random(SEED+t)
        aim=1 if rng.randrange(2) else -1
        z=[aim if q=='+' else -aim for q in word]
        h=1 if sum(z)>0 else -1
        hit+=int(aim==h)
        tied=sum(z[1:])==0
        ties+=int(tied)
        dice=[rng.randrange(6) for _ in range(9)]
        if t<104:demos.append(dict(aim=aim,z=z,h=h,dice=dice))
        for c in counts:
            hi=replace([1]*9,c['s'],dice)
            lo=replace([-1]*9,c['s'],dice)
            assert hi>=lo
            outcome=hi if h==1 else lo
            c['stay']+=int(outcome==h)
            c['target']+=int(outcome==aim)
            c['split']+=int(hi!=lo)
            c['first']+=int(tied and hi!=lo)
        common=rng.randrange(6)
        threshold=rng.randrange(100)
        for c in mixed:
            d=[common]*8+dice[8:] if threshold<c['p'] else dice
            c['stay']+=int(replace([h]*9,[8,1],d)==h)
        a=[h]*9;b=a.copy();j=0
        for m in range(1,21):
            if m>1:dice=[rng.randrange(6) for _ in range(9)]
            y=replace(a,[8,1],dice)
            w=replace(b,[8,1],dice)
            b=[w]*9
            if m==checkpoints[j]:
                life[j]['plain']+=int(y==h)
                life[j]['aligned']+=int(w==h)
                j+=1
        assert j==len(life)
    print(json.dumps(dict(N=N,seed=SEED,train_correct=hit,ties=ties,results=counts,
                          cycles=life,mixed=mixed,examples=demos),separators=(',',':')))
if __name__=="__main__":
    if not __debug__:raise RuntimeError("Enable assertions")
    source=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('training.txt')
    main(source.read_text().splitlines())
