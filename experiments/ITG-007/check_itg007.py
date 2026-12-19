"""ITG-007. Python >=3.9, standard library. Run without -O.
Contact probabilities are evaluated analytically. No samples of Poisson counts.
A numerical fixed point is not asserted to be a local maximum.
"""
from collections import Counter, deque
from decimal import Decimal, localcontext
from math import exp, factorial, fsum, isclose
from random import Random

N = 8
B = 6.0


def prob(r, x):
    return max(0.0, 1-exp(-x)*fsum(x**a/factorial(a) for a in range(r)))


def marginal(r, x):
    return exp(-x)*x**(r-1)/factorial(r-1)


def project(v):
    """Euclidean projection on {sum x=B, x>=0}; no edge-count parameter."""
    desc = sorted(v, reverse=True)
    for k in range(1, len(v)+1):
        level = (fsum(desc[:k])-B)/k
        if k == len(v) or desc[k] <= level:
            break
    out = [max(x-level, 0.0) for x in v]
    assert isclose(fsum(out), B, abs_tol=1e-11, rel_tol=0)
    return out


def advance(X, r):
    """Simultaneous unilateral gradients, projected separately in each row."""
    Y = [[0.0]*N for _ in range(N)]
    for i in range(N):
        others = [j for j in range(N) if j != i]
        v = [X[i][j] + marginal(r, X[i][j])*prob(r, X[j][i]) for j in others]
        for j, x in zip(others, project(v)):
            Y[i][j] = x
    return Y


def adjacency(X):
    # Exact sign of projected floating-point allocations; never apply a cutoff.
    return [{j for j in range(N) if X[i][j]>0 and X[j][i]>0}
            for i in range(N)]


def connected_diameter(neighbors):
    diameter = 0
    for start in range(N):
        dist = {start: 0}
        todo = deque([start])
        while todo:
            x = todo.popleft()
            for y in neighbors[x]:
                if y not in dist:
                    dist[y] = dist[x]+1
                    todo.append(y)
        if len(dist)!=N:
            return None
        diameter = max(diameter,max(dist.values()))
    return diameter


def seed_pattern(d, eps=0.001):
    # d=5: the two edges of an 8-cycle are slightly weaker. d=2: stronger.
    # d=6: one opposite partner is slightly weaker. d=7: exact symmetry.
    strong = {2:{1,7},5:{2,3,4,5,6},6:{1,2,3,5,6,7},7:set(range(1,N))}[d]
    a, b = B/7 + eps*(7-d)/d, B/7 - eps
    return [[0.0 if i==j else (a if (j-i)%N in strong else b)
             for j in range(N)] for i in range(N)]


def maxdiff(x,y):
    return max(abs(a-b) for u,v in zip(x,y) for a,b in zip(u,v))


def trials():
    # Same graph, budget and step size throughout. No external ranking in advance.
    for r,d in [(1,5),(2,5),(2,7),(2,6),(3,2)]:
        x = seed_pattern(d)
        first = None
        for t in range(401):
            a = adjacency(x)
            assert all(len(v)==len(a[0]) for v in a)
            if first is None and len(a[0])<7:
                first = t
            if t<400:
                x = advance(x,r)
        assert (len(a[0]),first)=={(1,5):(7,None),(2,5):(5,51),
                  (2,7):(7,None),(2,6):(6,51),(3,2):(2,171)}[r,d]
        print(f'r={r}, favored={d}: first loss={first}, degree={len(a[0])}, '
              f'D={connected_diameter(a)}, positive value={max(x[0]):.9f}')
        if r==2 and d==5:
            assert all(abs(v-1.2)<1e-10 for row in x for v in row if v>0)
        if r==2 and d==7:
            assert maxdiff(x,seed_pattern(7))<1e-12
        if r==2 and d==6:
            assert maxdiff(x,advance(x,r))<1e-12


def connection_test():
    # Same budget, same two favored neighbors per node. Compare C8 with C4 + C4.
    for size in (8,4):
        x = [[0.0 if i==j else
              (B/7+0.0025 if i//size==j//size and (i-j)%size in (1,size-1)
               else B/7-0.001)
              for j in range(N)] for i in range(N)]
        assert all(len(v)==7 for v in adjacency(x))
        for _ in range(400):
            x = advance(x,3)
        a = adjacency(x)
        assert all(len(row)==2 for row in a)
        assert all(abs(x[i][j]-3)<1e-12 for i in range(N) for j in a[i])
        d = connected_diameter(a)
        assert d == (4 if size==8 else None)
        print(f'r=3, favored cycle length={size}, final degree=2, D={d}')


def random_trials():
    # 40 predetermined asymmetric perturbations, no chosen cycle in the seed.
    for r in (1,2,3):
        ds, diams = Counter(), Counter()
        near, sufficient, unresolved = 0,0,0
        for seed in range(40):
            rng=Random(seed)
            x = []
            for i in range(N):
                row = project([B/7+rng.uniform(-0.001,0.001) for j in range(N-1)])
                row.insert(i,0.0)
                x.append(row)
            for step in range(2000):
                y = advance(x,r)
                gap = maxdiff(x,y)
                x = y
                if gap < 1e-12:
                    break
            error = maxdiff(x,advance(x,r))
            near += int(error<1e-10)
            a = adjacency(x)
            ds[max(map(len,a))] += 1
            diams[str(connected_diameter(a))] += 1
            # Descriptive check of location relative to curvature inflection.
            if any(not neighbors for neighbors in a):
                unresolved += 1
            elif all(x[i][j] > r-1 for i in range(N) for j in a[i]):
                sufficient += 1
        print(f'r={r}, random seeds 0..39: max-degree histogram={dict(sorted(ds.items()))}, '
              f'diameter histogram (None=disconnected)={dict(sorted(diams.items()))}')
        print(f'  next-step gap < 1e-10: {near}/40, all active weights above inflection '
              f'and no isolates: {sufficient}/40, runs with isolates: {unresolved}/40')


def boundary():
    # At x=r-1 the quadratic term vanishes. Verify positive fourth-order gain.
    with localcontext() as ctx:
        ctx.prec = 64
        for r in (2,3,4):
            a = Decimal(r-1)
            def f(x):
                term = total = Decimal(1)
                for j in range(1,r):
                    term = term*x/j
                    total += term
                return 1-(-x).exp()*total
            eps=Decimal('0.001')
            diff=f(a+eps)+f(a-eps)-2*f(a)
            predicted=(-a).exp()*a**(r-1)/factorial(r-1)*eps**4/(6*a*a)
            assert diff>0 and abs(diff/predicted-1)<Decimal('0.00001')
            print(f'r={r} paired difference at x={a}, eps=0.001, '
                  f'before partner factor: {diff:.9E}')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Use assertions. Run without -O.')
    trials()
    boundary()
    connection_test()
    random_trials()
    print('Finite checks passed.')
