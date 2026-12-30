from pathlib import Path
import sys,json
A=Path(__file__).parent
from math import comb
from functools import lru_cache
import csv
sys.path.insert(0,str(A/'baseline'))
from triples import optimum,witness
from itertools import combinations
from collections import Counter
assert __debug__
@lru_cache(None)
def signed(n,r,m):
    if not m or not r or n==r:return 0
    def branch(a):
        s=r-a
        u=min(m,comb(n-1,s))
        return signed(n-1,s,u)+(m-u)*(r if a else n-r)+signed(n-1,r-1+a,m-u)
    return max(branch(0),branch(1))
source={(int(n),int(m)):int(e) for n,r,m,e in list(csv.reader((A/'baseline/maxima_through_13.csv').open()))[1:] if int(r)==3}
dp={(int(n),int(m)):int(e) for n,m,e in list(csv.reader((A/'triples-24.csv').open()))[1:]}
assert all(dp[x]==v for x,v in source.items())
mismatch=[]
failure=[]
for n in range(3,25):
    V=comb(n,3)
    for m in range(V+1):
        a,b,c=dp[n,m],optimum(n,m)[0],signed(n,3,m)
        assert a>=b and a>=c
        X=witness(n,m)
        assert len(X)==m and all(len(x)==3 and x<=set(range(n)) for x in X)
        counts=Counter(p for x in X for p in combinations(sorted(x),2))
        assert sum(d*(d-1)//2 for d in counts.values())==b
        if a!=b:mismatch.append((n,m,a,b))
        if a>c and m*2<=V:failure.append((n,m,a,c))
print(len(dp),'scores',len(source),'R4 cross-checks',len(mismatch),'recurrence differences',len(failure),'signed failures up to half')
print(mismatch[:5],failure[:5])
assert not mismatch and len(failure)==12
assert failure[0]==(20,410,7313,7312)
(A/'comparison.json').write_text(json.dumps(dict(profile=len(dp),overlap=len(source),recurrence_differences=mismatch,signed_failures_through_half=failure),indent=2)+'\n')
