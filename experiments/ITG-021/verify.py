"""Independent occupancy enumeration, special-case recursion and empirical checks.
Does not import the main solver. Run with assertions enabled.
"""
import csv,json
from pathlib import Path
from fractions import Fraction as F
from collections import Counter
from math import comb
from itertools import product
P=Path(__file__).resolve().parent
worlds=json.loads((P/'theory.json').read_text())['worlds']
lim=json.loads((P/'limits.json').read_text())
J=range(10)
def near(x,y,err=1e-13):
    assert abs(x-y) < err, (x,y)
def enumerate_choices():
    # 512 proposal vectors x 512 full spare-coin vectors. Track occupancy only.
    words=list(product((-1,1),repeat=9))
    K=Counter()
    complete=[0]*10
    rows=[[0]*10 for _ in J]
    for c in words:
        base=[(i+b)%9 for i,b in enumerate(c)]
        req=[base.count(x) for x in base]
        k=c.count(1)
        for spare in words:
            d=[(spare[i] if req[i]==2 else c[i]) for i in range(9)]
            src=[(i+b)%9 for i,b in enumerate(d)]
            loss=9-len(set(src))
            K[loss]+=1
            complete[k]+=loss==0
            rows[k][d.count(1)]+=1
    assert complete==complete[::-1]
    assert complete[1]==9*128
    assert sum(complete)==5572
    assert all(complete[m] == 512*lim['counts'][m]//(4**m) for m in range(5))
    assert sum(k*v for k,v in K.items()) == 479232
    return K,complete,rows

def blind(K):
    # With independently randomized ports, only the current number h of marks
    # matters. Distribute h marks between duplicated, single and lost sources.
    T=[[0]*10 for _ in J]
    D=512**2*252
    for k,w in K.items():
        for i,j,r in product(range(k+1),range(10-2*k),range(k+1)):
            h=i+j+r
            T[h][2*i+j]+=w*comb(k,i)*comb(9-2*k,j)*comb(k,r)*(252//comb(9,h))
    for h in J:
        assert sum(T[h])==D and sum(j*T[h][j] for j in J)==h*D
    den=1
    win=[int(h>=5) for h in J]
    survive=[int(h>0) for h in J]
    for row in worlds[-1]['rows']:
        a=f=c=0
        for h in J:
            z=comb(9,h)*4**h
            a+=z*win[h]
            f+=z*(win[h] if h>=5 else den-win[h])
            c+=z*(2*den-survive[h]-survive[9-h])
        assert row['accuracy']==a/(den*5**9)
        assert row['fidelity']==f/(den*5**9)
        assert row['unanimity']==c/(den*5**9)
        assert row['sources']==9*survive[1]/den
        assert row['split104']==(win[4]-win[2])/den
        assert row['lone']==win[1]/den
        win,survive=([sum(v[i]*T[h][i] for i in J) for h in J] for v in (win,survive))
        den*=D
def counts_table(complete,T):
    for w in worlds:
        e=F(w['a'],w['b'])
        q=sum(complete[i]*e**i*(1-e)**(9-i)/512 for i in J)
        assert q==F(w['stay_matched'])
        V=F(18)
        for r in w['rows']:
            g=r['g']
            if g>128: continue
            if g:
                V=F(15,16)*((1-2*e)**2*V+72*e*(1-e))
                assert r['intact']==float(F(1393,65536)*q**(g-1))
            assert float(V)==r['spread']
        assert w['rows'][1]==worlds[0]['rows'][1]
        assert all(u['sources']>=v['sources'] for u,v in zip(w['rows'],w['rows'][1:]))
    # Recompute alignment from a count-only chain, including the tail.
    dist=[comb(9,j) for j in J]
    for g in range(1,321):
        dist=[sum(dist[k]*T[k][j]*(252//comb(9,k)) for k in J) for j in J]
        if g<=128:assert (dist[0]+dist[9])/sum(dist)==worlds[0]['rows'][g]['matched']
    bound=worlds[0]['final_mismatch']
    assert sum(dist[1:9])/sum(dist)==bound
    for name,entry in lim['limits'].items():
        assert float(F(entry['fraction']))==entry['value']
        if name=='matched':
            assert worlds[0]['rows'][-1][name]==1-bound and entry['value']==1
        else:
            near(worlds[0]['rows'][-1][name],entry['value'],(8 if name=='sources' else 1)*bound+1e-15)
    for exponent,curve in enumerate(lim['schedules']):
        p=1.
        for i in range(1,513):
            e=0.01/i**exponent
            p*=sum(complete[j]*e**j*(1-e)**(9-j)/512 for j in J)
            near(p,curve[i],1e-12)
def sample():
    data=list(csv.DictReader((P/'simulation.csv').open()))
    assert len(data)==49
    errors=Counter()
    for line in data:
        t,n=int(line['g']),int(line['trials'])
        e=int(line['permille'])
        truth=next(w for w in worlds if w['a']*1000==e*w['b'])['rows'][t]
        for k in list(line)[4:]:
            diff=abs(int(line[k])/n-truth[k])
            errors[k]=max(errors[k],diff)
            assert diff<dict(sources=0.08,spread=0.20).get(k,0.015)
    print('Max absolute simulation differences across 49 rows:',{k:round(v,6) for k,v in errors.items()})
if __name__=='__main__':
    K,complete,T=enumerate_choices()
    blind(K)
    counts_table(complete,T)
    sample()
    print('OK: 262144 plans, count recursion, independent-port vote chain, limits, 3 schedules.')
