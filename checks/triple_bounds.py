"""Integer proof replay for triples. Python standard library only."""
import gzip
import json
from functools import cache
from itertools import combinations
from math import comb
from pathlib import Path
if not __debug__:
    raise SystemExit("Run with assertions enabled.")


@cache
def segment(n,r,m):
    if not m or r==0 or r==n:
        return 0
    # Prefer bit a. If its branch is full, a later vertex has one
    # neighbor in that branch per occurrence of a in its other bits.
    best=0
    for a in (0,1):
        cap=comb(n-1,r-a)
        if m<=cap:
            value=segment(n-1,r-a,m)
        else:
            d=(r-a)*(n-1-r+a)
            value=cap*d//2+(m-cap)*(r if a else n-r)+segment(n-1,r-1+a,m-cap)
        best=max(best,value)
    return best


@cache
def order(n,r):
    # Independent order by comparisons of all pairs of one-based tuples.
    words=list(combinations(range(1,n+1),r))
    ids=set(range(len(words)))
    lower=[set() for _ in words]
    upper=[set() for _ in words]
    for i,x in enumerate(words):
        for j in range(i+1):
            if all(a<=b for a,b in zip(words[j],x)):
                lower[i].add(j)
                upper[j].add(i)
    w=[sum(x)-r*(r+1)//2 for x in words]
    return words,ids,lower,upper,w


def replay(n,r,m,signed,goal,events,*,ties=True):
    assert segment(n,r,m)==signed
    words,ids,lower,upper,w=order(n,r)
    stream=iter(events)
    winners=[]
    nodes=cuts=transfers=0

    def visit(free,selected):
        nonlocal nodes,cuts,transfers
        nodes+=1
        need=m-len(selected)
        omit=len(free)-need
        assert min(need,omit)>=0
        if min(need,omit)==0:
            take=selected|free if need else selected
            assert len(take)==m and all(lower[i]<=take for i in take)
            value=sum(w[i] for i in take)
            assert value<=goal
            if value==goal:
                winners.append({words[i] for i in take})
            return
        banned={i for i in free if len(lower[i]&free)>need}
        forced={i for i in free if len(upper[i]&free)>omit}
        if forced&banned or len(forced)>need or len(banned)>omit:
            return
        if forced or banned:
            visit(free-forced-banned,selected|forced)
            return
        e=next(stream)
        if type(e) is int:
            assert e in free
            visit(free-lower[e],selected|(lower[e]&free))
            visit(free-upper[e],selected)
            return
        d,c,moves=e
        assert type(d) is int and d>0 and type(c) is int
        coeff={i:d*w[i]-c for i in free}
        for i,j,t in moves:
            assert all(type(a) is int for a in (i,j,t))
            assert t>=0 and i in free and j in free and j in lower[i]
            coeff[i]-=t
            coeff[j]+=t
        total=d*sum(w[i] for i in selected)+c*need+sum(max(0,v) for v in coeff.values())
        assert total<d*(goal if ties else goal+1)
        cuts+=1
        transfers+=len(moves)

    visit(ids,set())
    assert list(stream)==[]
    if not ties:
        assert goal>=signed
        return nodes,cuts,transfers
    assert len(winners)==1
    family=winners[0]
    return frozenset(frozenset(x) for x in family),nodes,cuts,transfers


def model(i):
    old=frozenset(frozenset(x) for x in combinations(range(1,20),3) if x[0]<=3)
    return old|{frozenset((1,i,20))}


def identify(F):
    # The point of degree one and the three large-degree points are intrinsic.
    degrees={i:sum(i in x for x in F) for i in range(1,21)}
    rare={i for i,d in degrees.items() if d==1}
    core={i for i,d in degrees.items() if d>=150}
    assert len(rare)==1 and len(core)==3
    w,=rare
    extra,=[x for x in F if w in x]
    base=frozenset(frozenset(x) for x in combinations(set(range(1,21))-rare,3)
                   if core.intersection(x))
    assert F==base|{extra}
    size=len(extra&core)
    assert size in (1,2)
    return size


def predecessors(F):
    cases=changes=0
    for i,j in combinations(range(1,21),2):
        A={x-{i} for x in F if i in x and j not in x}
        B={x-{j} for x in F if j in x and i not in x}
        if A<=B:
            A,B=B,A
            i,j=j,i
        if not B<=A:
            continue
        cases+=1
        left=A-B
        parts=[]
        while left:
            group={left.pop()}
            todo=list(group)
            while todo:
                u=todo.pop()
                new={v for v in left if u&v}
                left-=new
                group|=new
                todo.extend(new)
            parts.append(group)
        for mask in range(2**len(parts)):
            move=set().union(*(p for k,p in enumerate(parts) if mask>>k&1))
            pre=(F-{x|{i} for x in move})|{x|{j} for x in move}
            changes+=int(identify(pre)!=identify(F))
    return cases,changes


def equality():
    src=Path(__file__).resolve().parents[1]/'evidence'/'triple_equality.json.gz'
    proof=json.loads(gzip.decompress(src.read_bytes()))
    winner,nodes,cuts,transfers=replay(20,3,410,7312,7313,proof)
    assert winner==model(2)
    print('strict upper search',nodes,cuts,transfers)
    for i in (2,4):
        F=model(i)
        assert len(F)==410 and sum(len(x&y)==2 for x,y in combinations(F,2))==7313
        assert identify(F)==(2 if i==2 else 1)
        print('type',identify(F),'comparable pairs and changes',predecessors(F))


if __name__=='__main__':
    equality()
