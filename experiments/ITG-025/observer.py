"""ITG-025. Reference experiment. Python 3.10+, standard library only."""
from collections import Counter, defaultdict
from itertools import product
import json

# Columns are local triples 000,...,111. Digits are new states on old bit 0,1.
# Fixed witness synthesized with a finite constraint search, checked without a solver.
TABLE = """00 10 10 00 10 10 00 10
01 00 11 01 01 10 11 00
10 10 01 01 01 10 01 01
10 01 01 01 00 10 01 01
10 10 10 01 10 10 10 00
00 10 10 01 01 01 10 00
00 10 01 10 10 01 01 00
00 10 10 01 10 10 01 11
00 01 01 10 10 10 01 00
00 10 01 10 01 10 10 00
00 10 01 01 10 01 01 00
00 01 10 10 01 01 01 00"""
RULES = [row.split() for row in TABLE.splitlines()]


def words(n):
    return map(''.join,product('01',repeat=n))


def step(s):
    a = list(s)
    for i in range(len(s)):
        if s[i-1]+s[i]=='10':
            a[i-1],a[i]='0','1'
    return ''.join(a)


def stable(s):
    return '11' not in s+s or '00' not in s+s


def q(s):
    return abs(len(s)-2*s.count('1'))


def hist(s,m=16,i=8):
    seq=[]
    for _ in range(m):
        seq.append(s[i-1]+s[i]+s[(i+1)%len(s)])
        s=step(s)
    return tuple(seq)


def out(v):
    return int(v[1:]=='00' or v[:2]=='11')


def inc(v):
    return int(v[:2]=='00' or v[1:]=='11')


def scan(h):
    states=[0]
    for v in h[:-1]:
        states.append(min(2,states[-1]+out(v)))
    total=states[-1]+out(h[-1])+inc(h[-1])
    return states, int(total<=1)


def one(h):
    b=0
    states=[b]
    for rule,v in zip(RULES,h):
        b=int(rule[int(v,2)][b])
        states.append(b)
    return states


def local(h):
    # Five waiting states. Stop once, no external phase input.
    state='wait'
    trail=[state]
    for j,v in enumerate(h,1):
        if v in ('000','111'):
            return j,0,trail
        if v in ('100','110'):
            state=int(v=='110')
        elif state!='wait':
            if v in ('001','011'):
                return j,0,trail
            if v=='010':
                state+=1
                if state==4:
                    return j,1,trail
        trail.append(state)
    raise AssertionError('no answer')


def main():
    inputs=list(words(9))
    db={w:hist(w) for w in inputs if stable(w)}
    assert len(db)==152
    seen=Counter()
    for s in inputs:
        for _ in range(3):s=step(s)
        seen[s]+=1
    assert set(db)==set(seen)
    possible=[]
    for k in range(1,8):
        p=defaultdict(set)
        for w,h in db.items():
            p[h[:k]].add(q(w))
        possible.append(p)
    audit=Counter()
    for s,h in db.items():
        assert scan(h[:7])[1]==one(h)[-1]==local(h)[1]==int(q(s)==1)
        distinct=sum(out(v) for v in h[:7])+inc(h[6])
        assert distinct+(1-distinct%2)==q(s)
        audit[local(h)[0]]+=1
    details=[]
    for k,p in enumerate(possible,1):
        ambiguous={u for u,v in p.items() if 1 in v and len(v)>1}
        details.append(dict(frames=k,histories=len(p),ambiguous_histories=len(ambiguous),
                         ambiguous_stable=sum(h[:k] in ambiguous for h in db.values()),
                         ambiguous_original=sum(seen[s] for s,h in db.items() if h[:k] in ambiguous)))
    samples={}
    for s in ['010101010','000101010','000100010','010101011','101010101']:
        h=db[s]
        samples[s]=dict(views=h,q=q(s),possible=[sorted(p[h[:k]]) for k,p in enumerate(possible,1)],
                        three=scan(h[:7]),bit=one(h),autonomous=local(h))
    assert samples['010101010']['views'][:6]==samples['000101010']['views'][:6]
    assert samples['010101010']['views'][6]!=samples['000101010']['views'][6]
    witnesses=[('000101010','100101010'),('010101010','101010111'),('101010110','101010111')]
    for a,b in witnesses:
        assert db[a][2:7]==db[b][2:7] and (q(a)==1)!=(q(b)==1)
    checks={}
    for n in (5,7,9,11,13):
        valid=0
        for s in words(n):
            if not stable(s):continue
            h=hist(s,n-2,n-1)
            assert scan(h)[1]==int(q(s)==1)
            v=sum(out(w) for w in h)+inc(h[-1])
            assert v+1-v%2==q(s)
            valid+=1
        a='01'*(n//2)+'0'
        b='00'+a[2:]
        assert hist(a,n-3,n-1)==hist(b,n-3,n-1) and q(a)==1 and q(b)==3
        checks[n]=valid
    print(json.dumps(dict(stable_count=len(db),statistics=details,samples=samples,
                          rules=RULES,autonomous_times=dict(audit),sizes=checks,
                          prefixes=witnesses),ensure_ascii=False,indent=1,sort_keys=True))


if __name__=='__main__':main()
