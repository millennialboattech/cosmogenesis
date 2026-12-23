"""ITG-017. Draw two-lamp histories directly from the rules, without matrices.
Python 3.10+ standard library. One line per seed. Each hex digit holds two steps.
"""
import random
SEED=2026122301700
N=32768
STEPS=38

def generate(seed):
    lamp=random.Random(seed)
    goal=random.Random(seed+10**9)
    # No edge / same, no edge / different, linked / same, linked / different.
    u=lamp.randrange(12)
    edge=u>=8
    same=(u<4 or 8<=u<11)
    bits=0
    for t in range(STEPS):
        while True:
            which=lamp.randrange(3)  # attempted lamp 0, lamp 1 or edge; each rate 1
            if which==2:
                if edge:
                    if not same or lamp.randrange(3)==0:edge=False
                elif lamp.randrange(4)==0:edge=True
                continue
            success=(not edge or not same or lamp.randrange(3)==0)
            if success:same=not same
            if which==0:break
        bits=bits*4+2*goal.getrandbits(1)+int(success)
    return format(bits,'019X')

if __name__=='__main__':
    for t in range(N):print(generate(SEED+t))
