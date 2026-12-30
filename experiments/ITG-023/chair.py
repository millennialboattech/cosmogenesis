"""ITG-023. Exhaustive checks. Python 3.10+ standard library."""
from collections import Counter
from itertools import product
import json


def step(s,cut=False):
    # Move disjoint 10 pairs. With a cut, the last edge stays closed.
    t=list(s)
    for i in range(len(s)-int(cut)):
        j=(i+1)%len(s)
        if s[i]+s[j]=='10':
            t[i],t[j]='0','1'
    return ''.join(t)


def shift(s):
    return s[-1]+s[:-1]


def local(s,i):
    return s[i-1]+s[i]+s[(i+1)%len(s)]


def eca(s,r):
    return ''.join(str((r>>int(local(s,i),2))&1) for i in range(len(s)))


def count(s):
    return s.count('1')


def tick(s,t):
    # - = abstain. The clock is external; neither past speech nor a running
    # aggregate can feed back to the next lamp update.
    if t<len(s)//2-1:
        return '-'*len(s)
    return ''.join(c if c in (s[i-1],s[(i+1)%len(s)]) else '-' for i,c in enumerate(s))


def plain(s):
    n=len(s)
    for t in range(n+n//2-2):
        yield s,tick(s,t)
        s=step(s)


def query(s,q=None):
    # Deliver (speaker, value, lamp configuration). q=None reads the exact count.
    n=len(s)
    for _ in range(n-1):
        s=step(s,True)
    assert s==''.join(sorted(s))
    marker=n-1
    if q is not None:
        assert 1<=q<=n
        for _ in range(q-1):
            s=shift(s)
        for leaf in range(n):
            if leaf:
                marker=(marker+1)%n
                s=shift(s)
            yield marker,int(s[marker]),s
    else:
        # Phase j advances the sorted word by j relative to the marker.
        # Each phase scans all n listeners, moving the marker together with the word.
        for j in range(n):
            if j:
                s=shift(s)
            for leaf in range(n):
                if leaf:
                    marker=(marker+1)%n
                    s=shift(s)
                pair=s[marker]+s[(marker+1)%n]
                if j==0 and pair in ('00','11'):
                    yield marker,int(pair[0])*n,s
                elif j>0 and pair=='01':
                    yield marker,j,s


def local_bounds(n):
    # For h < n/2 construct a word of h isolated ones.
    # Every conservative elementary update can only translate such a word.
    m=n//2
    low=['10'*h+'0'*(n-2*h) for h in range(m+1)]
    # Use the same 2-one witness at every size; it contains all five low triples.
    def near(s): return sorted({local(s,i) for i in range(n)})
    w=low[2]
    W=set(near(w))
    assert all(set(near(s))<=W for s in low)
    methods=[]
    for mask in range(1<<(n+1)):
        val=lambda h:(mask>>h)&1
        if all(val(h)==val(2) and val(n-h)==val(n-2) for h in range(m+1)):
            methods.append(''.join(str(val(i)) for i in range(n+1)))
    return dict(witness=w,neighborhoods=sorted(W),maximal_candidates=sorted(methods))


def test(n):
    X=[''.join(p) for p in product('01',repeat=n)]
    m=n//2
    deadlines=Counter()
    full_checks=0
    for s in X:
        h=count(s)
        spoken=set()
        for t,(x,v) in enumerate(plain(s)):
            assert count(x)==h
            for i,c in enumerate(v):
                if c!='-':
                    assert int(c)==int(h>m)
                    spoken.add(i)
            if len(spoken)==n:
                deadlines[t]+=1
                break
        assert len(spoken)==n
        for q in [None]+list(range(1,n+1)):
            out=list(query(s,q))
            assert sorted(i for i,_,_ in out)==list(range(n))
            assert all(count(x)==h and value==(h if q is None else int(h>=q)) for i,value,x in out)
            if q is None:
                # f(h) is obtained by the same public table lookup at every station.
                # Distinct returned values, not position order, determine this check.
                for value in {a for _,a,_ in out}:
                    assert all(((f>>h)&1)==((f>>value)&1) for f in range(1<<(n+1)))
                    full_checks+=1<<(n+1)
    assert max(deadlines)==m+n-3
    conservative=[r for r in range(256) if all(count(eca(s,r))==count(s) for s in X)]
    assert conservative==[170,184,204,226,240]
    return dict(n=n,inputs=len(X),rules=conservative,plain=local_bounds(n),
                first_full_coverage=dict(sorted(deadlines.items())),last_tick=max(deadlines),
                marked_threshold_runs=n*len(X),marked_boolean_checks=full_checks)


def journey(s):
    frames=list(plain(s))
    after=frames[-1][0]
    threshold=list(query(after,4))
    return dict(initial=s,majority_frames=frames,after=after,second=threshold,
                final=threshold[-1][2])


if __name__=='__main__':
    print(json.dumps(dict(rings=[test(n) for n in [7,9,11]],A=journey('101110000'),
                          B=journey('100010000')),indent=2,sort_keys=True))
