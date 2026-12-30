"""Independent verification on ordered nine-bit words. No import of chairs.py."""
from collections import Counter
from pathlib import Path
import json

d = json.loads(Path(__file__).with_name('results.json').read_text())
all_words=tuple(range(512))
ones=lambda w:w.bit_count()
def rot(w): return (w>>1) | ((w&1)<<8)
def back(w): return ((w<<1)&511) | (w>>8)
def traffic(w): return ((~w & rot(w)) | (w & back(w))) & 511
def bits(w):return f'{w:09b}'
def through(w,steps):
    for _ in range(steps): w=rot(w)
    return w

def triple(w,i):
    return sum(((w>>(8-j%9)) & 1)<<p for j,p in ((i-1,2),(i,1),(i+1,0)))

# Map any rule by its bit pattern on each of the 512 numbered words.
lookup=[tuple(triple(w,i) for i in range(9)) for w in all_words]
masks=[[sum(1<<(8-j) for j,v in enumerate(lookup[w]) if r>>v&1)
        for w in all_words] for r in range(256)]
keep=[r for r,m in enumerate(masks) if all(ones(w)==ones(m[w]) for w in all_words)]
assert keep==d['conservative']
for w in all_words:
    row=d['cases'][bits(w)]
    v=w
    for t in range(13):
        assert bits(v)==row['frames'][t]
        same=511^(v^back(v))
        assert row['tags'][t]==[i for i in range(9) if same>>(8-i)&1]
        if t>=3:
            assert same==through(sum(1<<(8-i) for i in row['survivors']),
                                (t if ones(w)<=4 else -t)%9)
        v=traffic(v)
    # Independent test of the "at least five" readout, no memory.
    received=[set() for _ in range(9)]
    for t in range(3,11):
        for i in row['tags'][t]:
            for p in (i,(i+1)%9):
                received[p].add(int(row['frames'][t][p]))
    assert all(r=={int(ones(w)>=5)} for r in received)

# Use the full histogram of numbered outputs, without identifying any rotations.
rows=d['states']
hist={}
for k,r in rows.items():
    x=all_words
    for rule in r['path']:
        x=tuple(sorted(masks[rule][w] for w in x))
    hist[k]=x
assert len(set(hist.values()))==12
for k,x in hist.items():
    r=rows[k]
    for a in keep:
        assert tuple(sorted(masks[a][w] for w in x))==hist[r['exits'][str(a)]]
    assert dict(Counter(min(bits(through(w,i)) for i in range(9)) for w in x))==r['orbits']
    scores=[sum(ones(m[w])==1 for w in x) for m in masks]
    assert scores==r['all_scores']
    # Right endpoint outputs shifted back by one seat. Exact comparison of
    # the complete output vectors for all 256 x 256 pairs of local predicates.
    a=[tuple(m[w] for w in x) for m in masks]
    b=[tuple(back(m[w]) for w in x) for m in masks]
    legal=[f for f in range(256) if any(a[f]==bg for bg in b)]
    assert legal==r['joint_rules']
    assert r['joint']==max(scores[f] for f in legal)
    assert r['one']==max(scores)
    assert r['one_winners']==[f for f in range(256) if scores[f]==max(scores)]
    assert r['joint_winners']==[f for f in legal if scores[f]==r['joint']]
print('PASS: all 512 numbered starts, 13 frames, 12 closed distributions, 5 updates,')
print('      all local predicates and endpoint agreement, majority readout and origins.')
