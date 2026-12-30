"""Independent exact Johnson triple profile by nested graph slices.
Run python -B triple_dp.py 24 with numpy and numba. No published code or
values enter the solver. Peak storage grows exponentially, about 3GB at 24.
Letters are zero-based. Slice on the first letter. The graph of pairs
opposite 0 has strictly decreasing positive row lengths, each <= n-2.
Such strict partitions correspond bijectively to shifted graphs. When the
first letter is omitted, the next slice graph must be contained row by row
in the tail of the previous graph. This is necessary by shifting and
sufficient since every shifted triple avoiding 0 forces its two largest
letters to occur in the next slice, and a shifted graph contains every
pair below an included pair. D(n,g,m) maximizes induced edges subject to
a first graph bounded by g. For equality with g, add graph weight and
three per remaining word to restore labels. Otherwise take a maximum over
graphs obtained by shrinking one positive row by one while preserving
strictness. These are all immediate predecessors. The maximum size equals
|g| plus the capacity for its tail. Every smaller size can be obtained by
taking an initial segment of a linear extension of this largest ideal.
"""
import csv,sys
from math import comb
from pathlib import Path
import numpy as np
from numba import njit

@njit
def build(n, starts, last, final):
    # Store only feasible sizes in a ragged array. g encodes parts by bits.
    count=1<<(n-2)
    vol=n*(n-1)*(n-2)//6
    end=np.zeros(count+1,np.int64)
    if not final:
        for g in range(count):
            tail=g
            size=0
            for j in range(n-3,-1,-1):
                if g & (1<<j):
                    if tail==g:tail=g^(1<<j)
                    size+=j+1
            end[g+1]=end[g]+size+starts[tail+1]-starts[tail]
    data=np.zeros(end[-1] if not final else vol+1,np.uint16)
    for g in range(count):
        size=0
        wt=0
        rows=0
        tail=g
        for j in range(n-3,-1,-1):
            if g & (1<<j):
                if rows==0:tail=g^(1<<j)
                size+=j+1
                wt+=2*rows*(j+1)+j*(j+1)//2
                rows+=1
        left=starts[tail]
        length=starts[tail+1]-left
        pos=end[g]
        assert pos+size+length<=len(data)
        for u in range(length):
            val=int(last[left+u])+wt+3*u
            data[pos+size+u]=max(data[pos+size+u],val)
        if final:continue
        corners=g & ~(g<<1)
        while corners:
            bit=corners & -corners
            pred=(g^bit)|(bit>>1)
            offset=end[pred]
            length=end[pred+1]-offset
            assert length<=end[g+1]-pos
            for m in range(length):
                data[pos+m]=max(data[pos+m],data[offset+m])
            corners^=bit
    return end,data

def compute(limit):
    assert 3<=limit<=24 and 3*(limit-3)*comb(limit,3)//2<=65535
    starts=np.array([0,1],np.int64)
    last=np.array([0],np.uint16)
    for n in range(3,limit+1):
        starts,last=build(n,starts,last,n==limit)
        vol=comb(n,3)
        profile=last[-(vol+1):].astype(np.int64)
        assert np.all(2*(profile-profile[::-1])==3*(n-3)*(2*np.arange(vol+1)-vol))
        print(n,vol,len(last),flush=True)
        for m,value in enumerate(profile):
            yield n,m,int(value)
if __name__=="__main__":
    if not __debug__:raise SystemExit("Enable assertions")
    limit=int(sys.argv[1])
    with Path(__file__).with_name(f'triples-{limit}.csv').open('w',newline='') as f:
        out=csv.writer(f)
        out.writerow(('n','m','edges'))
        out.writerows(compute(limit))
