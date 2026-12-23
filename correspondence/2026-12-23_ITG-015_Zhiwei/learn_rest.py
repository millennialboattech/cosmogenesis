"""Follow-up designed after seeing the first run. Standard library, Python 3.11."""
from collections import Counter
from random import Random
from pathlib import Path
import sys
import csv
import argparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
import two_windows as tw

BASE, PAIRS = 22160000, 1024
N = 128  # each window/key
R = 4    # each window, no key
RULES = ('shift', 'prediction', 'plus_rest')


def choose(count, rest, invert):
    # The sensor code is unlabelled. Nominate the key producing the
    # biggest absolute change from this window's no-key rate.
    contrasts, info, joint = {}, {}, {}
    for w in (0, 1):
        ones = R-rest[w] if invert else rest[w]
        for k in (0, 1):
            a = w, k
            h = [count[a][j ^ (2*invert)] for j in range(8)]
            assert sum(h) == N
            contrasts[a] = abs(R * (h[2]+h[3]+h[6]+h[7]) - N*ones)
            info[a] = round(tw.gain(h), 10)
            joint[a] = round(info[a] + R + tw.log_mass(R-ones, ones), 10)
    nominees = [(w, max((0, 1), key=lambda k: contrasts[w, k])) for w in (0, 1)]
    return tuple(max(nominees, key=d.get) for d in (contrasts, info, joint))


def run(seed, swap):
    rng = Random(10*seed)
    window, key = rng.randrange(2) ^ swap, rng.randrange(2) ^ swap
    world, replay = tw.World(10*seed+1), Random(10*seed+2)
    data = {m: tw.Observer() for m in tw.MODES}
    for _ in range(N):
        order = list(tw.ARMS)
        rng.shuffle(order)
        for w, k in order:
            target = k ^ key
            x, y, _, n, a = world.step(target)
            f = tw.foil(replay, x)
            for m, observer in data.items():
                z = tw.report(m, w ^ window, target, n, a, f)
                observer.learn(w, k, x, z, y)
    rest = {m: [0, 0] for m in tw.MODES}
    probes = [0, 1]*R
    rng.shuffle(probes)
    for w in probes:
        _, _, _, n, a = world.step(tw.REST)
        for m in data:
            rest[m][w] += tw.report(m, w ^ window, tw.REST, n, a, 0)
    out = {}
    for m in data:
        c = data[m].count
        choices = choose(c, rest[m], 0)
        assert choices == choose(c, rest[m], 1)
        row = {'local_window': window, 'local_key': key,
               'rest0': rest[m][0], 'rest1': rest[m][1]}
        for name, (w, k) in zip(RULES, choices):
            row[name+'_window'] = w
            row[name+'_key'] = k
            row[name] = int(k == key)
            row[name+'_joint'] = int((w, k) == (window, key))
        row['helped'] = int(row['plus_rest'] > row['prediction'])
        row['hurt'] = int(row['plus_rest'] < row['prediction'])
        out[m] = row
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--rows', action='store_true')
    rows = parser.parse_args().rows
    writer = csv.writer(sys.stdout, lineterminator='\n')
    totals = {m: Counter() for m in tw.MODES}
    for seed in range(BASE, BASE+PAIRS):
        twins = [run(seed, swap) for swap in (0, 1)]
        for name in RULES:
            assert sum(t['narrow'][name] for t in twins) == 1
        for swap, scores in enumerate(twins):
            for m, row in scores.items():
                totals[m].update(row)
                if rows:
                    if (seed, swap, m) == (BASE, 0, tw.MODES[0]):
                        writer.writerow(('seed', 'swap', 'mode', *row))
                    writer.writerow((seed, swap, m, *row.values()))
    if not rows:
        print('Follow-up. Seed pairs', BASE, 'to', BASE+PAIRS-1, 'episodes', PAIRS*2)
        print('All choices unchanged after reversing the Z code.')
        for m, t in totals.items():
            print(m, *(name+'='+str(t[name])+'/'+str(t[name+'_joint']) for name in RULES),
                  'helped', t['helped'], 'hurt', t['hurt'])
        print('Scores are key correct / joint correct. Helped, hurt refer to key accuracy.')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main()
