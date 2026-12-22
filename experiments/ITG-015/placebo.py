"""Conditional permutation control. Python 3.10+ standard library.
Uniform random placement of the original action count on the original
paired outcomes, separately for each game and prefix. The two sides stay paired.
"""
import csv,sys,random
from pathlib import Path
alphabet="0123456789ABCDEFGHIJKLMNOPQRSTUV"
src=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name("counts.csv")
with src.open() as f:
    r=csv.DictReader(f)
    w=csv.DictWriter(sys.stdout,fieldnames=r.fieldnames,lineterminator="\n")
    w.writeheader()
    for row in r:
        c=[int(row["c"+x]) for x in alphabet]
        n=int(row["N"]);a=sum(c[16:])
        rng=random.Random(152212000000+1000000*int(row["base_seed"])+n)
        # Choose a uniform subset of positions even when the command counts differ.
        flags=bytearray([1])*a+bytearray(n-a)
        rng.shuffle(flags)
        new=[0]*32;start=0
        for j in range(16):
            count=c[j]+c[j+16]
            yes=flags.count(1,start,start+count)
            new[j]=count-yes;new[j+16]=yes
            start+=count
        assert sum(new)==n and sum(new[16:])==a
        for i,x in enumerate(alphabet):row['c'+x]=new[i]
        w.writerow(row)
