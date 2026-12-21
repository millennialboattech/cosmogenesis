"""Summaries for ITG-012. Standard library only. Python 3.9+.
Usage: python3 -B summarize.py [raw-directory] > new.json
"""
import csv,sys,json
from pathlib import Path
from statistics import mean,stdev,median
from math import sqrt,log,comb
from bisect import bisect_right
from run import sizes,setup,holdout

raw=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent/'raw'
grid=[0]+[round(10**(-2+j/20),9) for j in range(81)]
def load(mode,n,test=False):
    cfg=holdout(mode) if test else setup(mode,n)
    path=raw/(('test' if test else '')+f'{mode}{n}.csv')
    with path.open() as file:
        rows=csv.reader(file)
        assert next(rows)==['hit','stay','edges','min_degree','hazard']
        data=[tuple(map(float,r)) for r in rows]
    assert len(data)==cfg[2]
    assert all(0<=t<=cfg[4] and (0<s<=cfg[5] or s==-1) and
               0<=e<=comb(n,2) and 0<=d<=2*e/n and 0<h<=n
               for t,s,e,d,h in data)
    return data
def sample(a):
    return [mean(a),stdev(a)/sqrt(len(a))]
def stats(data,n,full=False):
    t,s,e,d,h=zip(*data)
    z=sorted(x if x>=0 else float("inf") for x in s)
    med=median(z) if median(z)<float("inf") else None
    cnt=len(data)
    k=cnt//10
    v=dict(count=cnt,censored=s.count(-1),hit=sample(t),hit50=median(t),
           degree=sample([x*2/n for x in e]),hazard=sample(h),minimum=mean(d),
           stay50=med,stay=sample(z) if z[-1]<float('inf') else None,
           over={str(a):cnt-bisect_right(z,a) for a in (1,10,100)},
           hitRange=[min(t),max(t)])
    if full:v['curve']=[cnt-bisect_right(z,a) for a in grid]
    if v['stay']:v['shareTop10']=sum(z[-k:])/sum(z)
    return v
def main():
    out={'grid':grid,'records':{},'quartiles':[]}
    for mode,ns in sizes.items():
        for n in ns:
            data=load(mode,n)
            v=stats(data,n,True)
            D=4 if mode!='A' else 4*(n-1)
            p,q=3/(D+3),1/(D+1)
            v['visitDegree']=(n-1)*(p-2*(p-q)/n)
            v['visitMean']=((D+3)/(D+1))**(n-1)/n
            v['timeFraction']=2/sum(comb(n,k)*((D+1)/(D+3))**(k*(n-k)) for k in range(n+1))
            if mode=='V':
                assert abs(v['degree'][0]-v['visitDegree'])<6*v['degree'][1]
                if v['stay']:assert abs(v['stay'][0]-v['visitMean'])<6*v['stay'][1]
            if n==4 and mode!='V':
                ex=([1.5951840402,.1837195910,.3155672007] if mode=='A'
                    else [1.5853147564,.2654000869,.3615363309])
                for key,y in zip(('hit','degree','stay'),ex):
                    assert abs(v[key][0]-y)<6*v[key][1]
            out['records'][mode+str(n)]=v
            if mode=='B' and n==32:
                data.sort()
                k=len(data)//4
                out['quartiles']=[stats(data[j*k:j*k+k],n) for j in range(4)]
    correct=0
    tests={}
    for mode in 'BV':
        data=load(mode,32,True)
        k=sum(s==-1 for t,s,e,d,h in data)
        tests[mode]=[len(data),k]
        correct+=(k if mode=='V' else len(data)-k)
    N=sum(a[0] for a in tests.values())
    out['holdout']=dict(counts=tests,correct=correct,n=N,accuracy=correct/N,
        hoeffding95=sqrt(log(40)/(2*N)))
    print(json.dumps(out,indent=1,allow_nan=False))

if __name__=='__main__':
    if not __debug__:raise RuntimeError("Enable assertions.")
    main()
