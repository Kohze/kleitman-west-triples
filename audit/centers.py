"""R8. Test the sharp intermediate inequality in the forced-split lemma.
Build triples explicitly. All centers supported by the full rows are optional.
Count common pairs directly, without using the displayed score formula.
"""
from pathlib import Path
from itertools import combinations,combinations_with_replacement
from collections import Counter
import json
from math import comb
if not __debug__:raise SystemExit('Enable assertions')
def C(t):return t*(t-1)//2
def scan(B,d,limit=7):
    N=B+1
    pairs=list(combinations(range(N),2))
    E=list(range(N,N+d))
    L=[0]
    deg=Counter()
    for i,j in pairs:
        L.append(L[-1]+deg[i]+deg[j])
        deg[i]+=1
        deg[j]+=1
    checks=Counter()
    for seq in combinations_with_replacement(range(limit+1),d):
        a=seq[::-1]
        Q=sum(a)
        if not 1<=Q<=min(limit,B//2):continue
        row=[N*w-C(w+1) for w in a]
        T=sum(w>0 for w in a)
        h=Q-T
        centers=[(u,E[i],E[j]) for i,j in combinations(range(d),2) for u in range(a[j])]
        R=C(Q)-sum(map(C,a))-len(centers)
        assert R>=(T-1)*h
        for where,x in [(0,0)]+[(i,x) for i in range(d) if i==0 or a[i-1]>a[i] for x in range(1,B-a[i])]:
            family=[(u,v,E[i]) for i in range(d) for u,v in pairs[:row[i]+(x if where==i else 0)]]
            if len(family)>=len(pairs):continue
            cnt=Counter(y for w in family for y in combinations(w,2))
            base=sum(map(C,cnt.values()))
            orig=sum(0 in w for w in family)
            for mask in range(1<<len(centers)):
                z=mask.bit_count()
                y=len(family)+z
                if y>=len(pairs):continue
                changes=Counter()
                score=base-(B-1)*z
                s=orig
                for j,w in enumerate(centers):
                    if mask>>j&1:
                        s+=0 in w
                        for p in combinations(w,2):
                            score+=cnt[p]+changes[p]
                            changes[p]+=1
                checks['tested']+=1
                assert score-L[y]<=(z-R)*B,(B,d,a,where,x,mask,score,L[y],z,R)
                if z==R:checks['boundary']+=1
                if score>L[y]:
                    checks['forced']+=1
                    assert z>R and T>=h+2
                    assert s>=B*(h+1)+C(h+1)
                    assert y-s<=(B-1)*(h+1)+C(h+1)
                    assert 2*(y-s)<y
    return dict(B=B,d=d,**checks)
out=[scan(B,d) for B in (6,9,12,15,18,24) for d in range(2,min(4,B//3)+1)]
print(out)
Path(__file__).with_name('centers.json').write_text(json.dumps(out,indent=2))
