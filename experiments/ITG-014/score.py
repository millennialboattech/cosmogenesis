"""ITG-014. Score an individual history from LOCAL COUNTS ONLY.
Usage: python3 -I score.py [theory.json] [lives.csv]
"""
from pathlib import Path
from fractions import Fraction as Q
from collections import Counter
import csv,json,sys,math
root=Path(__file__).resolve().parent
sizes=(100,1000,10000,100000,1000000)
def guess(short,total,prototypes):
    return min(prototypes,key=lambda k:(abs(short/total-prototypes[k]),k))

def main():
    theory=json.loads((Path(sys.argv[1]) if len(sys.argv)>1 else root/'theory.json').read_text())
    with (Path(sys.argv[2]) if len(sys.argv)>2 else root/'lives.csv').open() as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==len(set(r['seed'] for r in rows))==140
    assert Counter(r['world'] for r in rows)=={k:20 for k in theory}
    assert all(float(row[f'gap{i}'])>0 for row in rows for i in range(1,33))
    # Independent partition-sum check for stationary mean. The post-flip
    # incident edges do not bias the colors of other vertices beyond their own law.
    for k,v in theory.items():
        n=v['n'];m=n-1
        D=4*m if k[0]=='A' else 4
        r=Q(D+1,D+3)
        def Z(n):return sum(math.comb(n,j)*r**(j*(n-j)) for j in range(n+1))
        assert Q(v['mu_fraction'])==Z(n)/(2*r**m*Z(m))
        p=Q(1,D+1)
        R=((1-8*p/9)/(1-2*p/3)**2)**m
        assert R==Q(v['target_fraction'])
        assert abs(v['windows']['10000']['ratio']-float(R))<.0002
    proto={k:v['windows']['4']['p1'] for k,v in theory.items()}
    result={'labels':list(proto),'sizes':sizes,'scores':{},'trials':[]}
    for r in rows:
        rec={'world':r['world'],'trial':int(r['trial']),'clock':float(r['clock']),
             'initial':r['initial'],'gaps':[float(r[f'gap{i}']) for i in range(1,33)]}
        for field in ('single','online'):
            k=1 if field=='single' else 2
            short=[int(r[field+str(n)]) for n in sizes]
            assert all(0<=a<=n//k for a,n in zip(short,sizes))
            rec[field]=dict(count=short,pred=[guess(a,n//k,proto) for a,n in zip(short,sizes)])
        for n in sizes:assert 0<=int(r['four'+str(n)])<=int(r['two'+str(n)])<=n-3
        result['trials'].append(rec)
    for field in ('single','online'):
        tot=[]
        for j,n in enumerate(sizes):
            mat=Counter((r['world'],r[field]['pred'][j]) for r in result['trials'])
            tot.append(dict(N=n,correct=sum(mat[k,k] for k in proto),
                            confusion=[[mat[i,k] for k in proto] for i in proto]))
        result['scores'][field]=tot
    print(json.dumps(result,ensure_ascii=False,allow_nan=False,separators=(',',':')))

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    main()
