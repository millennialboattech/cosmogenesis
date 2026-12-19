"""ITG-008. Python 3.9+, standard library. No sampling, use assertions."""
from decimal import Decimal as D, localcontext
from fractions import Fraction as Q
from itertools import product

MODES = ("out", "in", "both")


def tagged(mode, a, b):
    if mode == "out":
        return a
    if mode == "in":
        return b
    return a and b


def prob(x, bit):
    return x if bit else 1-x


def enumerate_rounds(p, u, q, mode):
    # A and B are previous-window contact indicators. C,D are current ones.
    # Theta and next_theta are fair/stationary with stay probability q.
    # Use a fair coin for the first guess and, if needed, for the second.
    cold, warm, total = Q(0), Q(0), Q(0)
    for a, b, c, d, theta, next_theta in product((0, 1), repeat=6):
        w = (prob(p,a)*prob(u,b)*prob(p,c)*prob(u,d)
             * Q(1,2)*prob(q,theta == next_theta))
        total += w
        if a and b:
            cold += w/2
        if c and d:
            if tagged(mode,a,b):
                guess = theta if q >= Q(1,2) else 1-theta
                warm += w*(guess == next_theta)
            else:
                warm += w/2
    assert total == 1
    return cold, warm


def check_expectations():
    grid = [Q(k, 4) for k in range(5)]
    qs = [Q(k, 8) for k in range(9)]
    trials = 0
    for p,u,q,mode in product(grid,grid,qs,MODES):
        cold, warm = enumerate_rounds(p,u,q,mode)
        m = {'out':p,'in':u,'both':p*u}[mode]
        assert cold == p*u/2
        gain = abs(2*q-1)*m
        assert warm == p*u*(1+gain)/2
        for T in (1,2,3,4,10,100):
            assert (cold+(T-1)*warm)/T == p*u*(1+gain*Q(T-1,T))/2
        trials += 1
    print(f"Exact two-window laws: {trials}. Finite-horizon averages: {trials*6}.")


def hit(x):
    return 1-(-x).exp()


def payoff(x, y, b, mode):
    p, u = hit(x), hit(y)
    m = p if mode=="out" else u if mode=="in" else p*u
    return u*p*(1+b*m)/2


def change(x, y, b, mode, eps):
    return (payoff(x+eps,y,b,mode)+payoff(x-eps,y,b,mode)
            - 2*payoff(x,y,b,mode))


def inflection(b):
    assert b > D(".5")
    return (4*b/(1+2*b)).ln()


def check_geometry():
    # For each fair two-state transition law, work on the four elementary
    # outcomes. P and R are rank-one weighted L2 projectors onto the signs.
    for i in range(101):
        q = Q(i,100)
        states = list(product((0,1),repeat=2))
        masses = [(q if x==y else 1-q)/2 for x,y in states]
        # ||P-R||_F^2 in a mass-weighted orthonormal coordinate representation.
        d2 = sum(masses[j]*masses[k] *
                 ((-1)**(x+u)-(-1)**(y+v))**2
                 for j,(x,y) in enumerate(states)
                 for k,(u,v) in enumerate(states))
        assert d2 == 2-2*(2*q-1)**2
        assert (d2<Q(3,2)) == (max(q,1-q)>Q(3,4))
    print("Projection identities: 101 exact transition laws.")


def check_cutoffs():
    B = D(6)
    for q in map(D, ('0', '0.1', '0.25', '0.50', '0.75','0.80','0.85','0.90','0.95','1')):
        b = abs(2*q-1)
        if b<=D('.5'):
            print(f"q={q}: no uniform degree bound from outgoing feedback")
        else:
            root = inflection(b)
            k = int((B/root).to_integral_value(rounding='ROUND_CEILING'))-1
            assert k*root < B <= (k+1)*root
            print(f"q={q}: x*={root:.10f}, sharp max degree={k}")
    for T,want in ((1,None),(2,None),(3,44),(4,32),(8,24),(32,21)):
        b = 1-D(1)/T
        k = None if b <= D('.5') else int((B/inflection(b)).to_integral_value(rounding='ROUND_CEILING'))-1
        assert k == want
        print(f"cold start q=1, T={T}, max degree={k if k else 'unbounded'}")


def check_probes():
    # Compare an actual budget-preserving edit to two equally treated partners.
    eps=D('.02')
    for k in (7,20,21,40,63):
        x = D(6)/k
        base = [payoff(x,x,D(1),m) for m in MODES]
        assert base[0]==base[1]
        edits = [change(x,x,D(1),m,eps) for m in MODES]
        assert edits[1] < 0 and edits[2] < 0
        assert (edits[0]>0) == (k>20)
        print(f"N={k+1}, p={hit(x):.10f}, out=in base U={k*base[0]:.10f}")
        print("  delta at eps=0.02: " + ", ".join(
            f"{m}={v:+.9E}" for m,v in zip(MODES,edits)))
    for b in map(D,('.5001','.6','.8','1')):
        x = inflection(b)
        t = D('0.00001')
        diff = change(x,D(1),b,'out',t)
        theory = hit(D(1))/2 * b * (-2*x).exp()*t**4
        assert diff > 0 and abs(diff/theory - 1) < D('1e-9')
    print("Four fourth-order boundary checks passed.")


def check_mixed():
    # Pairwise second-order necessary condition at equal marginal return.
    # k=2, weights c_i are positive and chosen proportional to 1/F'(x_i).
    checks=0
    for b in map(D,('.51','.6','.8','1')):
        z=2*b/(1+2*b)
        root=inflection(b)
        pts=[D(j)/100 for j in range(1,101)]
        ratio={x:z/(x.exp()-z)-1 for x in pts}
        for x,y in product(pts,repeat=2):
            if x+y < 2*root:
                assert ratio[x]+ratio[y] > 0
            checks+=1
    print(f"Unequal-investment curvature grid: {checks} pairs.")


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError("Do not disable assertions.")
    check_expectations()
    check_geometry()
    with localcontext() as ctx:
        ctx.prec=65
        check_cutoffs()
        check_probes()
        check_mixed()
    print("All finite checks passed.")
