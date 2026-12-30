"""ITG-023 supplement. Recompute the complete finite experiment, standard Python 3.10+."""
from collections import defaultdict, Counter
from itertools import product
import json

STARTS = {
    'continued': ('010101001','010001000'),
    'witness': ('001010101','101000000'),
    'original': ('101110000','100010000')
}
TESTS={'four':lambda h:h>=4, 'five':lambda h:h>=5,
       'three':lambda h:h>=3, 'two':lambda h:h==2}
MODES={'plain':(False,False),'sign':(False,True),
       'gate':(True,False),'chair':(True,True)}
words = [''.join(x) for x in product('01',repeat=9)]

def step(s, t, gate):
    if t>8:
        return s[-1]+s[:-1]
    new=list(s)
    for i in range(9-int(gate)):
        j=(i+1)%9
        if s[i]+s[j]=='10':
            new[i],new[j]='0','1'
    return ''.join(new)

def obs(s, i, t, sign):
    edge=(8+max(0,t-11))%9
    contact='-' if not sign else 'R' if i==edge else 'L' if (i-1)%9==edge else '-'
    return s[i-1]+s[i]+s[(i+1)%9]+contact

def trajectories(gate):
    last=words[:]
    yield last
    for t in range(1,20):
        last=[step(s,t,gate) for s in last]
        assert all(x.count('1')==s.count('1') for x,s in zip(words,last))
        if gate and t==8:
            assert all(s==''.join(sorted(s)) for s in last)
        yield last

def summarize(gate,sign):
    observations=[]
    traces={s:[] for pair in STARTS.values() for s in pair}
    read={q:[0]*512 for q in TESTS}
    late={q:[0]*512 for q in TESTS}
    for t,frame in enumerate(trajectories(gate)):
        possible=defaultdict(set)
        neighborhoods=[[obs(s,i,t,sign) for i in range(9)] for s in frame]
        for w,kinds in zip(words,neighborhoods):
            for view in kinds:
                possible[view].add(w.count('1'))
        observations.append({k:sorted(v) for k,v in possible.items()})
        for s,trace in traces.items():
            trace.append(frame[int(s,2)])
        for q,pred in TESTS.items():
            lookup={k: {pred(h) for h in hs} for k,hs in possible.items()}
            for k,kinds in enumerate(neighborhoods):
                truth=pred(words[k].count('1'))
                for i,kind in enumerate(kinds):
                    if len(lookup[kind])==1:
                        assert lookup[kind]=={truth}
                        read[q][k] |= 1<<i
                        if t>=11: late[q][k]|=1<<i
    return dict(scores=score(late),early_scores=score(read),observations=observations,traces=traces,responders=late,early=read)

def score(responses):
    scores={}
    for q,sets in responses.items():
        scores[q]=dict(by_speakers=dict(Counter(x.bit_count() for x in sets)),
                       full=sets.count(511),
                       samples={name:[sets[int(s,2)].bit_count() for s in pair]
                                for name,pair in STARTS.items()})
    return scores

def eca(s,rule):
    return ''.join(str((rule>>int(s[i-1]+s[i]+s[(i+1)%9],2))&1) for i in range(9))

def wider():
    # After step 11 the unmarked world just rotates. Every seat visits every window.
    states = list(trajectories(False))[11]
    assert all(sum(s[i-1]+s[i]=='00' for i in range(9)) == max(0,9-2*s.count('1')) for s in states)
    results={}
    for k in (3,5,7,9):
        def view(s,i):
            return ''.join(s[j%9] for j in range(i-k//2,i+k//2+1))
        book=defaultdict(set)
        for s in states:
            for i in range(9):
                book[view(s,i)].add(s.count('1'))
        def know(s,i):
            return len({h>=4 for h in book[view(s,i)]})==1
        first=[sum(1<<i for i in range(9) if know(s,i)) for s in states]
        full=sum(m!=0 for m in first)
        results[k]=dict(possible={w:sorted(v) for w,v in book.items()},first=first,full=full)
    assert [results[k]['full'] for k in results]==[383,386,512,512]
    assert results[7]['first'][int(STARTS['continued'][0],2)]==1<<4
    assert results[7]['possible']['1010010']==[3,4]
    return results


def prove():
    keep=[r for r in range(256) if all(eca(s,r).count('1')==s.count('1') for s in words)]
    assert keep==[170,184,204,226,240]
    pair=STARTS['witness']
    def views(s):
        return {obs(s,i,0,False) for i in range(9)}
    assert views(pair[0])<=views(pair[1])
    for s in pair:
        orbit={s[i:]+s[:i] for i in range(9)}
        assert all(eca(w,r) in orbit for w in orbit for r in keep)
    for start,after in zip(STARTS['original'],STARTS['continued']):
        for _ in range(10):
            start=eca(start,184)
        assert start==after
    return keep

if __name__=='__main__':
    d={mode:summarize(*switches) for mode,switches in MODES.items()}
    assert all(row['full']==512 for row in d['chair']['scores'].values())
    assert d['plain']['responders']==d['sign']['responders']
    assert d['plain']['scores']['four']['samples']['continued']==[0,9]
    assert d['plain']['early_scores']['four']['samples']['original']==[2,9]
    assert d['plain']['scores']['five']['full']==512
    assert d['plain']['observations'][11]['100-']==[1,2,3,4]
    assert d['chair']['observations'][11]['011R']==[4]
    assert d['chair']['observations'][11]['000R']==[0,1,2]
    print(json.dumps(dict(conservative=prove(),modes=d,widths=wider()),sort_keys=True,indent=1))
