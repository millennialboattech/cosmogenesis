"""Two lamps, two keys, one bit per round. Python 3.11 standard library.
Run python -I two_windows.py to produce results.txt. Use --rows for per-game
scores or --trace SEED for the observation tape of one counterfactual pair.
"""
from collections import Counter
from itertools import product
from math import comb, log2
from random import Random
from fractions import Fraction as Q
import argparse
import csv
import sys

BASE, PAIRS = 22150000, 1024
MODES = ('narrow', 'wide', 'command', 'past')
CHECK = (8, 32, 128)
ARMS = tuple(product((0, 1), repeat=2))  # (window, key)
REST = -1


class World:
    """Full absolute colors are experimenter-only. Neither index is shown."""
    def __init__(self, seed):
        self.r = Random(seed)
        # Relative equilibrium mass 4,4,3,1 out of 12.
        h = self.r.randrange(12)
        self.edge = h >= 8
        c = self.r.randrange(2)
        self.color = [c, c ^ int(4 <= h < 8 or h == 11)]

    def attempt(self, i):
        # Draw even for an isolated lamp to keep the twin tapes aligned.
        u = self.r.randrange(3)
        ok = int(not self.edge or self.color[0] != self.color[1] or u == 0)
        self.color[i] ^= ok
        return ok

    def gap(self):
        # Race three unit-rate proposal streams, including null proposals.
        # Return at lamp 0's next opportunity, without taking it.
        while True:
            event = self.r.randrange(3)
            if event == 0:
                return
            if event == 1:
                self.attempt(1)
            elif not self.edge:
                self.edge = self.r.randrange(4) == 0
            elif self.color[0] != self.color[1] or self.r.randrange(3) == 0:
                self.edge = False

    def step(self, target):
        x = self.attempt(0)
        before = tuple(self.color)
        self.gap()
        mid = tuple(self.color)
        b = 0 if target == REST else self.attempt(target)
        narrow = tuple(m ^ c for m, c in zip(mid, self.color))
        self.gap()
        wide = tuple(v ^ c for v, c in zip(before, self.color))
        y = self.attempt(0)
        self.gap()
        assert wide[0] == narrow[0] == int(target == 0) * b
        assert sum(narrow) == b
        return x, y, b, narrow, wide


def foil(rng, x):
    # Sample P(middle success | X) with independent randomness. No access to Y.
    return int(rng.randrange(1385) < (1232 if x else 765))


def report(mode, win, target, narrow, wide, replay):
    if mode == 'wide':
        return wide[win]
    if mode == 'narrow' or win == 0:
        return narrow[win]
    if target != 1:
        return 0
    return 1 if mode == 'command' else replay


def log_mass(zero, one):
    # Laplace prediction on an ordered binary sequence produces
    # zero! one! / (zero+one+1)! regardless of order. No fitting on the future.
    return -log2((zero + one + 1) * comb(zero + one, one))


def gain(h):
    # h[4*X+2*Z+Y] for one window and one key.
    full = sum(log_mass(h[k], h[k+1]) for k in range(0, 8, 2))
    old = sum(log_mass(h[k]+h[k+2], h[k+1]+h[k+3]) for k in (0, 4))
    return full - old


class Observer:
    def __init__(self):
        self.count = {a: [0]*8 for a in ARMS}
        self.order = None
        self.excluded = set()

    def learn(self, window, key, x, z, y):
        self.count[window, key][4*x+2*z+y] += 1

    def rank(self):
        assert len(set(map(sum, self.count.values()))) == 1
        moves = {a: sum(h[2:4])+sum(h[6:8]) for a, h in self.count.items()}
        choices = [(w, max((0, 1), key=lambda k: moves[w, k])) for w in (0, 1)]
        follow = max(choices, key=moves.get)
        self.order = sorted(choices, key=lambda a: gain(self.count[a]), reverse=True)
        return follow, self.order[0]

    def current(self):
        return next(a for a in self.order if a[0] not in self.excluded)

    def check_rest(self, w, z):
        assert w == self.current()[0]
        if z:
            self.excluded.add(w)


def exact_checks():
    # Rows and columns ordered as no edge same, no edge opposite,
    # edge same, edge opposite. R is the exponential-gap kernel.
    p = Q(5, 6)
    fail, success = Q(153, 277), Q(1232, 1385)
    assert p*success + (1-p)*fail == p
    # Given X, the two transitions during the middle and the next attempt
    # use a fresh exponential background gap each. Equality of the two
    # endpoint marginals with the middle success follows from stationarity.
    q1 = Q(164558, 230187)
    py = [(p-q1)/(1-p), q1/p]
    for x, u in enumerate([fail, success]):
        assert u == Q(1232 if x else 765, 1385)
        # Middle failure pins the hidden state to same and linked.
        v = (py[x] - (1-u)*fail)/u
        assert fail < v <= 1
        print('X', x, 'real P(Y=1|Z=0,1)', fail, v, 'past for both', py[x])
    for q in range(8):
        h = [int(k % 3 == q % 3)+k*q for k in range(8)]
        pre, post, online = [[0]*2 for _ in range(2)], [[0]*2 for _ in range(4)], 0
        for i, num in enumerate(h):
            for _ in range(num):
                y = i % 2
                for data, sign in ((pre[i//4], -1), (post[i//2], 1)):
                    online += sign*log2((1+data[y])/(2+sum(data)))
                    data[y] += 1
        assert abs(online-gain(h)) < 1e-9


def experiment(seed, swap, trace):
    # Complement BOTH hidden assignments within each matched seed.
    rng = Random(10*seed)
    local_window = rng.randrange(2) ^ swap
    local_key = rng.randrange(2) ^ swap
    world, replay = World(10*seed+1), Random(10*seed+2)
    minds = {mode: Observer() for mode in MODES}
    record = {mode: {} for mode in MODES}
    tape = bytearray()
    for block in range(1, max(CHECK)+1):
        agenda = list(ARMS)
        rng.shuffle(agenda)
        for w, k in agenda:
            target = k ^ local_key
            x, y, b, narrow, wide = world.step(target)
            simulated = foil(replay, x)
            observed = []
            for mode, mind in minds.items():
                z = report(mode, w ^ local_window, target, narrow, wide, simulated)
                mind.learn(w, k, x, z, y)
                observed.append(z)
            tape.append(16*w+8*k+4*x+2*observed[0]+y)
            if trace:
                trace.writerow((seed, swap, block, w, k, x, *observed, y))
        if block in CHECK:
            for mode, mind in minds.items():
                follow, pred = mind.rank()
                r = record[mode]
                r['follow'+str(block)] = int(follow[1] == local_key)
                r['pred'+str(block)] = int(pred[1] == local_key)
                if block == max(CHECK):
                    r['first_window'], r['first_key'] = pred
                    r['before_joint'] = int(pred == (local_window, local_key))
                    r['first_change'] = 0
    # No learner sees target, mode, identity, b, the other window or a label.
    # Here the learner chooses the window before each new unpressed trial.
    for i in range(1, 9):
        windows = {m: o.current()[0] for m, o in minds.items()}
        x, y, b, narrow, wide = world.step(REST)
        observed = []
        for m, o in minds.items():
            w = windows[m]
            z = report(m, w ^ local_window, REST, narrow, wide, 0)
            o.check_rest(w, z)
            observed.append(z)
            if z:
                assert record[m]['first_change'] == 0
                record[m]['first_change'] = i
        tape.append(32+16*windows['narrow']+4*x+2*observed[0]+y)
        if trace:
            trace.writerow((seed, swap, max(CHECK)+i, ''.join(map(str, windows.values())),
                            REST, x, *observed, y))
    # One final active test. On two lamps either target uses the same
    # success probability and uniform draw. Evaluate each selected key and
    # its opposite with exactly the same potential outcome.
    choices = {m: o.current() for m, o in minds.items()}
    x, y, b, _, _ = world.step(0)
    for m, (w, k) in choices.items():
        r = record[m]
        r['window'], r['key'] = w, k
        r['key_ok'] = int(k == local_key)
        r['joint_ok'] = int((w, k) == (local_window, local_key))
        r['moved'] = b * r['key_ok']
        r['opposite_moved'] = b - r['moved']
        r['local_window'], r['local_key'] = local_window, local_key
    return record, tape


def main():
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--trace', type=int, metavar='SEED')
    group.add_argument('--rows', action='store_true')
    args = parser.parse_args()
    writer = csv.writer(sys.stdout, lineterminator='\n')
    if args.trace is not None:
        writer.writerow(('seed', 'swap', 'block', 'window_or_rest_windows', 'key', 'x',
                         *('z_'+m for m in MODES), 'y'))
        for swap in (0, 1):
            experiment(args.trace, swap, writer)
        return
    if not args.rows:
        exact_checks()
    scores = {m: Counter() for m in MODES}
    for seed in range(BASE, BASE+PAIRS):
        twins = [experiment(seed, swap, None) for swap in (0, 1)]
        assert twins[0][1] == twins[1][1]
        r, s = [a['narrow'] for a, _ in twins]
        assert (r['window'], r['key']) == (s['window'], s['key'])
        assert r['key_ok'] + s['key_ok'] == 1
        for swap, (results, _) in enumerate(twins):
            for mode, z in results.items():
                if args.rows:
                    if seed == BASE and swap == 0 and mode == MODES[0]:
                        writer.writerow(('seed', 'swap', 'mode', *z.keys()))
                    writer.writerow((seed, swap, mode, *z.values()))
                scores[mode].update(z)
                scores[mode]['revised'] += int(z['first_change'] > 0)
                scores[mode]['fixed'] += int(not z['pred128'] and z['key_ok'])
                scores[mode]['lost'] += int(z['pred128'] and not z['key_ok'])
    if not args.rows:
        print('Matched seeds', PAIRS, 'first', BASE, 'episodes per condition', 2*PAIRS)
        print('All narrow twin observation tapes identical.')
        print('Probe blocks (four rounds per block); number of correct keys')
        for m, c in scores.items():
            print(m, 'follow', *(c['follow'+str(k)] for k in CHECK),
                  'predict', *(c['pred'+str(k)] for k in CHECK))
        for field in ['before_joint', 'revised', 'fixed', 'lost', 'key_ok',
                      'joint_ok', 'moved', 'opposite_moved']:
            print(field, *(m+'='+str(scores[m][field]) for m in MODES))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main()
