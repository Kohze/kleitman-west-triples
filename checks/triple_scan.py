"""Check candidates against earlier exact data and against the signed order recursion."""
from triples import *
from triple_bounds import segment
from pathlib import Path
import csv
import json
from collections import Counter

if not __debug__:
    raise SystemExit('Run with assertions enabled')
base=Path(__file__).resolve().parents[1]
folder=base/'evidence'


def verify_family(n,m):
    X=witness(n,m)
    lines=Counter(F-{i} for F in X for i in F)
    assert len(X)==m and all(len(F)==3 and F<=set(range(n)) for F in X)
    return sum(C(x) for x in lines.values())


def precomputed():
    count=0
    with (folder/'maxima_through_13.csv').open() as f:
        rows=csv.reader(f)
        next(rows)
        for row in rows:
            n,r,m,v=map(int,row)
            if r==3:
                assert optimum(n,m)[0]==v==verify_family(n,m)
                count+=1
    assert count==994
    return count


def scan(limit):
    comparisons=0
    failures=0
    first=None
    below=None
    for n in range(4,limit+1):
        gap=0
        for m in range(1,comb(n,3)//2+1):
            comparisons+=1
            v=optimum(n,m)[0]
            w=segment(n,3,m)
            if v>w:
                failures+=1
                gap+=1
                if first is None:
                    assert v==verify_family(n,m)
                    assert w==signed(n,m)
                    first=[n,m,v,w]
            if v<w and below is None:
                below=[n,m,v,w]
        if gap or n%10==0:
            print(n,gap,first,below,flush=True)
    return dict(limit=limit,tested=comparisons,wins=failures,first=first,below=below)


def array_check():
    tests=0
    for b in range(1,9):
        def visit(previous,i,size,score):
            nonlocal tests
            q,f=divmod(size,b)
            assert score<=q*C(b)+b*C(q)+C(f)+q*f
            tests+=1
            if i<b:
                for j in range(1,previous+1):
                    visit(j,i+1,size+j,score+C(j)+i*j)
        visit(b,0,0,0)
    return tests


if __name__=='__main__':
    data=dict(table=precomputed(),arrays=array_check(),scan=scan(50))
    print(data)
    path=folder/'triple_scan.json'
    if path.exists():
        assert json.loads(path.read_bytes())==data
    else:
        path.write_text(json.dumps(data,indent=2)+'\n',encoding='ascii')
