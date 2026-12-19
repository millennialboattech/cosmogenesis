"""ITG-008 follow-up: one lamp changes its fixed plan, other lamps hold still.
Python 3.9+, standard library. Keep assertions on. No sampling.
"""
from decimal import Decimal as D, localcontext

K = 21
B = D(6)


def p(x):
    return 1 - (-x).exp()


def cosh(x):
    return (x.exp() + (-x).exp()) / 2


def beta(q, rounds):
    return abs(2*q-1) * (1-D(1)/rounds if rounds else D(1))


def cap(b):
    if b <= D(".5"):
        return None
    a = (4*b/(1+2*b)).ln()
    return max(1, int((B/a).to_integral_value(rounding="ROUND_CEILING"))-1)


def payoff(x, u, b, mode):
    v = p(x)
    m = {"out": v, "in": u, "both": v*u}[mode]
    return v*u*(1+b*m)/2


def change(x, t, b, mode):
    u = p(x)
    def one(y):
        return payoff(y, u, b, mode)
    direct = one(x+t) + one(x-t) - 2*one(x)
    z, h = 1-u, cosh(t)
    mult = {"out": b, "in": D(0), "both": b*u}[mode]
    a = 1+b*u if mode == "in" else D(1)
    factored = u*z*(h-1)*(2*mult*(z*(h+1)-1)-a)
    assert abs(direct-factored) < D("1e-55")
    return direct


def best_response_grid(b, u):
    # Independent dynamic program over 126 units, no assumption of equal shares.
    # The grid contains both 6/21 and 6/18. Zero allocations are allowed.
    n = 126
    values = [payoff(B*i/n, u, b, "out") for i in range(n+1)]
    scores = values[:]
    for _ in range(1, K):
        scores = [max(scores[c-j]+values[j] for j in range(c+1))
                  for c in range(n+1)]
    return scores[n]


def best(b, u):
    values = [(d*payoff(B/d, u, b, "out"), d) for d in range(1, K+1)]
    v, d = max(values)
    return d, v-values[-1][0]


def investigate():
    x = B/K
    u, z, t = p(x), (-x).exp(), D(".02")
    assert t == x*7/100
    for T in (0, 1, 2, 3, 4, 8):
        for q in (D(i)/100 for i in range(101)):
            b = beta(q, T)
            assert b == beta(1-q, T)
            for mode in ("out", "in", "both"):
                change(x, t, b, mode)
    print("101 q values x 6 horizons x 3 models: 1818 direct vs factored checks")
    print("N=22, B=6, q=1, long run, move 7% of one share (0.02)")
    for mode, m in (("out", u), ("in", u), ("both", u*u)):
        base = K*payoff(x, u, D(1), mode)
        delta = change(x, t, D(1), mode)
        print(f"{mode:4} m={m:.10f} U={base:.10f} delta={delta:+.10E}")
    print("q=0.99, long run, active feedback")
    b99 = beta(D(".99"), 0)
    assert cap(b99) == 21
    for pct in (48, 49):
        d = change(x, x*pct/100, b99, "out")
        assert (d > 0) == (pct == 49)
        print(f"shift={pct}% delta={d:+.10E}")
    H = (1+1/(2*b99))/z-1
    critical_pct = (H + (H*H-1).sqrt()).ln()*100/x
    print(f"break-even shift = {critical_pct:.10f}%")
    assert 48 < critical_pct < 49
    # Find the first competitor as b increases from 0 to 1.
    cuts = []
    for d in range(1, K):
        v = p(B/d)
        assert d*v < K*u
        slope = d*v*v-K*u*u
        if slope > 0:
            cuts.append(((K*u-d*v)/slope, d))
    first, rival = min(cuts)
    assert rival == 20
    print("First competitor as b rises continuously: d =", rival)
    partial = 1/(2*z*(cosh(t)+1)-2)
    local = 1/(4*z-2)
    print("Crossings at q=1: name | b | T at equality")
    for label, b in [("degree", D(".5")), ("best", first),
                     ("move", partial), ("local", local)]:
        print(f"{label:6} {b:.12f} {1/(1-b):.12f}")
    checks = []
    for T in range(1, 172):
        b = beta(D(1), T)
        limit = cap(b)
        d, gain = best(b, u)
        delta = change(x, t, b, "out")
        assert (limit is not None) == (T >= 3)
        assert (gain > 0) == (T >= 5)
        assert (delta > 0) == (T >= 163)
        assert (limit is not None and K > limit) == (T >= 171)
        if T <= 5:
            assert abs(best_response_grid(b, u) - K*payoff(x,u,b,"out") - gain) < D("1e-55")
        if T in (2,3,4,5,8,162,163,170,171):
            checks.append((T,limit,d,gain,delta))
    assert best(beta(D(1),5), u)[0] == 18
    assert best(D(1), u)[0] == 13
    print("T cap best_d best_gain delta_0.02 (out)")
    for T,limit,d,gain,delta in checks:
        print(f"{T:3} {str(limit):>4} {d:2} {gain:+.12f} {delta:+.10E}")
    print("Independent 126-unit optimization matches for T=1..5.")
    print("All finite checks passed.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions.")
    with localcontext() as ctx:
        ctx.prec = 70
        investigate()
