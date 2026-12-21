"""Regenerate the path tables with Python 3.9+, a C++17 compiler and optional OpenMP.
Pass --serial if OpenMP is unavailable. Raw tables are kept in the selected output directory.
"""
from pathlib import Path
import argparse,os,subprocess,tempfile
root=Path(__file__).resolve().parent
sizes={'A':(4,8,12,16),'B':(4,8,12,16,20,24,28,32,40,48),'V':(4,8,12,16,20,24,28,32,40,48)}
N=12000
def setup(mode,n):
    return [mode,n,N,212120000+('ABV'.index(mode)*100+n)*20000,100000,50000 if mode in ('B','V') and n<=32 else 100]
# A holdout set for the fixed 100-unit yes/no rule. Independent seed intervals.
def holdout(mode):
    return [mode,32,24000,312000000+(mode=='V')*100000,100000,100]
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('out',type=Path)
    p.add_argument('--serial',action='store_true')
    args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as d:
        exe=Path(d)/'trial'
        subprocess.run([os.environ.get('CXX','g++'),'-O3','-std=c++17']+([] if args.serial else ['-fopenmp'])+[root/'paths.cpp','-o',exe],check=True)
        for m in ('B','V','A'):
            for n in sizes[m]:
                cfg=setup(m,n)
                print(*cfg,flush=True)
                with (args.out/f'{m}{n}.csv').open('wb') as out:
                    subprocess.run([exe,*map(str,cfg)],stdout=out,check=True)

        for m in ('B','V'):
            cfg=holdout(m)
            print('holdout',*cfg,flush=True)
            with (args.out/f'test{m}32.csv').open('wb') as out:
                subprocess.run([exe,*map(str,cfg)],stdout=out,check=True)
