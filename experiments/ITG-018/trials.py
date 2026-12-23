"""ITG-018. Direct event simulation of the two lamps from ITG-017.
python3 -I trials.py > training.txt
python3 -I trials.py training.txt > results.json
"""
from pathlib import Path
from collections import Counter
import random,json,sys
SEED=2026122301700
N=32768
def draw(t):
    rng=random.Random(SEED+t)
    u=rng.randrange(12)
    edge,same=(u>=8),(u<4 or 8<=u<11)
    word=''
    while len(word)<27:
        k=rng.randrange(3)
        if k==2:
            if edge:
                if not same or rng.randrange(3)==0:edge=False
            elif rng.randrange(4)==0:edge=True
        else:
            ok=not edge or not same or rng.randrange(3)==0
            if ok:same=not same
            if k==0:word+='+' if ok else '-'
    return word
def vote(word):return 1 if word.count('+')>=5 else -1
def play(h,i,j):
    # Five policies. +1 is the default command for a rightward target.
    return [h,h if i==0 else 1,h if j==0 else 1,h if i==j==0 else 1,h if i==j else 1]
def score(lines):
    assert len(lines)==N
    tally=Counter()
    cases={}
    confusion=Counter()
    for t,row in enumerate(lines):
        assert row==draw(t)
        a,b,c=(vote(row[i:i+9]) for i in (0,9,18))
        h=-a
        act=list(zip(*(play(h,i,j) for i,j in [(0,0),(0,1),(1,0),(1,1)])))
        paired=list(zip(*(play(-h,i,j) for i,j in [(0,0),(0,1),(1,0),(1,1)])))
        assert len({tuple(x!=y for x,y in zip(a1,b1)) for a1,b1 in zip(act,paired)})==5
        tally['negative_h']+=int(h==-1)
        tally['five_visible']+=int(len(set(act))==5)
        tally['all_identical']+=int(len(set(act))==1)
        # c00=-, c01=+, c10=+ and c11=-. Also score the isolated-flip alternative.
        prediction=(-a)*b*c
        tally['product_hit']+=int(prediction==-1)
        tally['flipped_hit']+=int(prediction==1)
        confusion[''.join('+' if k>0 else '-' for k in (a,b,c))]+=1
        if t+1 in (1,37,104) or ('blind' not in cases and h==1) or ('miss' not in cases and h==-1 and prediction==1):
            key=str(t+1) if t+1 in (1,37,104) else ('blind' if h==1 else 'miss')
            cases[key]=dict(id=t+1,noise=row)
    assert tally['product_hit']+tally['flipped_hit']==N
    assert tally['five_visible']==tally['negative_h']==N-tally['all_identical']
    return dict(n=N,seed=SEED,totals=dict(tally),vote_triplets=dict(sorted(confusion.items())),examples=cases)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    if len(sys.argv)==1:
        for t in range(N):print(draw(t))
    else:print(json.dumps(score(Path(sys.argv[1]).read_text().splitlines()),indent=2))
