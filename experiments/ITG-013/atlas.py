"""ITG-013. Exact unlabeled graph calculation. Python 3.10+ standard library.
Build all classes by adjoining a vertex to representatives of size n-1.
Refinement plus exhaustive tie branching, except for interchangeable twins.
"""
from itertools import combinations,permutations
from math import factorial,comb
from collections import Counter
import json,sys
from fractions import Fraction as Q

def canonical(adj):
    n=len(adj)
    # Stable partition by counts of neighbors in each old cell.
    def walk(cells):
        while True:
            buckets=[]
            for cell in cells:
                if cell.bit_count()==1:
                    buckets.append(cell);continue
                parts={}
                m=cell
                while m:
                    bit=m&-m
                    a=adj[bit.bit_length()-1]
                    k=tuple((a&z).bit_count() for z in cells)
                    parts[k]=parts.get(k,0)|bit
                    m-=bit
                buckets.extend(parts[k] for k in sorted(parts))
            if len(cells)==len(buckets):break
            cells=buckets
        best=None
        i=min((i for i,x in enumerate(cells) if x.bit_count()>1),
              key=lambda i:cells[i].bit_count(),default=-1)
        if i<0:
            # Encode the full relabeled adjacency rows. It is not a hash.
            return tuple(sum(1<<j for j,y in enumerate(cells) if y&adj[x.bit_length()-1]) for x in cells)
        m=cells[i];tried=[]
        while m:
            x=m&-m;m-=x
            a=adj[x.bit_length()-1]
            if any(not ((a^adj[y.bit_length()-1])&~(x|y)) for y in tried):continue
            tried.append(x)
            key=walk(cells[:i]+[x,cells[i]^x]+cells[i+1:])
            if best is None or key<best:best=key
        return best
    # First refinement by degree.
    parts=[0]*n
    for j,a in enumerate(adj):parts[a.bit_count()]|=1<<j
    return walk([x for x in parts if x])

def atlas(n):
    keys=[()]
    for k in range(n):
        new=set()
        for g in keys:
            for z in range(1<<k):
                a=[r|((1<<k) if z>>i&1 else 0) for i,r in enumerate(g)]
                new.add(canonical(a+[z]))
        keys=sorted(new)
    return keys

def transition(keys):
    # Canonicalize both additions and removals for a
    # cross-check on class sizes by detailed balance.
    ix={g:i for i,g in enumerate(keys)}
    n=len(keys[0])
    rows=[]
    for g in keys:
        a=list(g);up=[];down=[]
        for i,j in combinations(range(n),2):
            a[i]^=1<<j;a[j]^=1<<i
            (down if g[i]>>j&1 else up).append(ix[canonical(a)])
            a[i]^=1<<j;a[j]^=1<<i
        rows.append((up,down))
    # Compute number of labeled graphs per orbit from the addition DAG.
    order=sorted(range(len(keys)),key=lambda i:len(rows[i][1]))
    mass=[0]*len(keys);mass[order[0]]=1
    for i in order:
        k=len(rows[i][1]);assert mass[i]>0 and factorial(n)%mass[i]==0
        for j,a in Counter(rows[i][0]).items():
            b=rows[j][1].count(i)
            assert b and mass[i]*a%b==0
            size=mass[i]*a//b
            assert mass[j] in (0,size)
            mass[j]=size
    assert sum(mass)==2**comb(n,2)
    for k in range(comb(n,2)+1):
        assert sum(mass[i] for i in order if len(rows[i][1])==k)==comb(comb(n,2),k)
    return rows

def ring_ix(keys,lengths):
    n=sum(lengths)
    a=[0]*n
    p=0
    for m in lengths:
        for i in range(m):
            j=p+(i+1)%m
            a[p+i]|=1<<j;a[j]|=1<<(p+i)
        p+=m
    return keys.index(canonical(a))

def poisson_bounds(seq,scale,t):
    # P^j 1 already multiplied by scale^j; rate = 20.
    # Divide unnormalized exp series by its sum with a geometric tail bound.
    z=Q(20)*t
    N=len(seq)-1;assert z<N+2
    mass=Q(0);u=Q(0);term=Q(1)
    for j,w in enumerate(seq):
        assert 0<=w<=scale**j
        u+=term*Q(w,scale**j); mass+=term
        term*=z/(j+1)
    tail=term/(1-z/(N+2))
    lo=u/(mass+tail);hi=(u+tail)/mass
    assert 0<=hi-lo<Q(1,10**20)
    return lo,hi

def analyze(keys,rows,mode,n):
    # Nonnegative matrix P=I+(L-H)/20. All powers are multiplied by scale^k.
    den=4*(n-1)*3**(n-1)
    scale=20*den;b=den//(4*(n-1));delta=den//(3 if mode=='A' else 3*(n-1))
    diag=[scale-len(up)*b-len(down)*delta-sum(den//3**a.bit_count() for a in g)
          for g,(up,down) in zip(keys,rows)]
    assert min(diag)>=0
    v=[1]*len(keys);sig=[0]*len(v)
    nums=[1]*len(keys)
    norm=1
    targets=[]
    if n==8:
        targets=[ring_ix(keys,s) for s in [(8,),(4,4),(3,5)]]
        seq=[[1] for _ in targets]
    stats=[]
    for r in range(1,131):
        v=[d*u+b*sum(map(v.__getitem__,up))+delta*sum(map(v.__getitem__,down))
           for u,d,(up,down) in zip(v,diag,rows)]
        # B_r = den^r r! times the unnormalized partial sum at t=1.
        nums=[z*(den*r)+value for z,value in zip(nums,v)]
        norm=norm*r+20**r
        if not stats or stats[-1]<len(v):
            ids={}
            sig=[ids.setdefault((x,y),len(ids)) for x,y in zip(sig,v)]
            stats.append(len(ids))
        if n==8:
            for a,i in zip(seq,targets):a.append(v[i])

    print('n',n,mode,'classes',len(v),'distinct by order 0..',len(stats),[1]+stats,flush=True)
    # Estimate conditional on Poisson count <=130. Exact absolute error
    # bounded by geometric tail / partial mass, independently of the graph.
    M=norm*den**130
    err=Q(20**131*132,131*112*norm)
    assert err<Q(1,10**55)
    ids=sorted(range(len(nums)),key=nums.__getitem__)
    i,j=min(zip(ids,ids[1:]),key=lambda p:nums[p[1]]-nums[p[0]])
    min_gap=Q(nums[j]-nums[i],M)
    assert min_gap>2*err
    if n==8:
        assert min_gap>Q(1,10**10 if mode=='A' else 10**14)+2*err
    print('at t=1 min gap',n,mode,f'{float(min_gap):.15g}','between',i,'and',j)
    print('graphs with smallest gap',keys[i],keys[j])
    def certified(z,r):
        # Every decimal shown as data is individually rounded from the rational value.
        a,b=divmod(z*10**r,M)
        assert abs(2*b-M)*err.denominator>2*M*err.numerator*10**r
        return str(a+(2*b>M)).zfill(r+1)
    ds=[len(set(certified(z,d) for z in nums)) for d in range(1,19)]
    print('distinct for decimal places 1..18',ds)
    assert ds[-1]==len(nums) and stats[-1]==len(nums)
    # The public table uses 18 truncated decimal places, so exact
    # nearest rounding at every 1..14 places is a single integer operation.
    result=[]
    for z in nums:
        x,y=divmod(z*10**18,M)
        assert min(y,M-y)*err.denominator>M*err.numerator*10**18
        result.append(str(x).zfill(19))
    assert all(len({(int(v)+10**(18-r)//2)//10**(18-r) for v in result})==ds[r-1] for r in range(1,15))
    if n!=8:return result
    for a,k in [(1,8),(2,6)]:
        assert seq[0][:k]==seq[a][:k] and seq[0][k]!=seq[a][k]
        print('first difference, rings case',a,'order',k,
              Q(seq[a][k]-seq[0][k],factorial(k)*den**k),flush=True)
    for t in [Q(1,4),Q(1,2),Q(1),Q(2)]:
        z=[poisson_bounds(a,scale,t) for a in seq]
        l=z[1][0]-z[0][1];u=z[1][1]-z[0][0]
        print('t',t,'C8 C4+C4 C3+C5 and delta(44-8)',*(f'{float(a):.15g}' for a,h in z),
              f'{float((l+u)/2):.12g}','width < 2e-20',flush=True)
    return result

def burnside(n):
    # Independent orbit count: count binary colorings of the unordered pair orbits.
    pairs=list(combinations(range(n),2))
    index={p:i for i,p in enumerate(pairs)}
    total=0
    for p in permutations(range(n)):
        perm=[index[tuple(sorted((p[i],p[j])))] for i,j in pairs]
        seen=set();cycles=0
        for i in range(len(pairs)):
            if i not in seen:
                cycles+=1
                while i not in seen:seen.add(i);i=perm[i]
        total+=2**cycles
    assert total%factorial(n)==0
    return total//factorial(n)

def main():
    for n in range(2,9):
        a=atlas(n)
        assert len(a)==burnside(n)
        print('graph count, Burnside checked',n,len(a),flush=True)
        rows=transition(a)
        left,right=[analyze(a,rows,m,n) for m in 'AB']
        if n==8 and len(sys.argv)>1:
            def code(g):
                return sum(((g[i]>>j)&1)<<k for k,(i,j) in enumerate(combinations(range(n),2)))
            data=[[code(g),p,q] for g,p,q in zip(a,left,right)]
            with open(sys.argv[1],'w',encoding='utf8') as f:
                json.dump(data,f,separators=(',',':'))
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    main()
