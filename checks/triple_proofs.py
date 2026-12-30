"""Generate or replay exact comparison trees for the triple recurrence."""
from pathlib import Path
import argparse
import gzip
import json
from collections import Counter
from math import comb
from triples import optimum,witness,exterior
from triple_bounds import order,replay,segment

if not __debug__:
    raise SystemExit('Run with assertions enabled')
base=Path(__file__).resolve().parents[1]
folder=base/'evidence'/'triples'


def generate(n,path):
    from exact_slice import Slice
    sl=Slice(3,n-3)
    temp=path.with_suffix('.partial')
    with gzip.open(temp,'wt',encoding='ascii',compresslevel=5) as f:
        for i in range(1,sl.n//2+1):
            stream=[]
            ans=sl.solve(i,proof=stream)
            if ans['edges']!=optimum(n,i)[0]:
                print('Different',n,i,ans['edges'],optimum(n,i),flush=True)
            f.write(json.dumps([ans['edges'],stream],separators=(',',':'))+'\n')
            if i%100==0:
                print('generation',n,i,sl.nodes,flush=True)
    temp.replace(path)


def check(n,path):
    V=comb(n,3)
    stats=dict(n=n,bounds=0,nodes=0,cuts=0,transfers=0,avoidable=0)
    with gzip.open(path,'rt',encoding='ascii') as f:
        for m in range(1,V//2+1):
            edges,events=json.loads(next(f))
            assert edges==optimum(n,m)[0],(n,m,edges,optimum(n,m))
            signed=segment(n,3,m)
            a,b,c=replay(n,3,m,signed,edges,events,ties=False)
            stats['bounds']+=1
            stats['nodes']+=a
            stats['cuts']+=b
            stats['transfers']+=c
            stats['avoidable']+=int(signed<edges)
            if m%100==0:
                print('replay',n,m,stats['nodes'],flush=True)
        assert f.read()==''
    for m in range(V+1):
        words=witness(n,m)
        assert len(words)==m
        lines=Counter()
        for x in words:
            assert len(x)==3 and x<=set(range(n))
            for i in x:
                lines[x-{i}]+=1
        score=sum(comb(c,2) for c in lines.values())
        assert score==optimum(n,m)[0],(n,m,score,optimum(n,m))
        assert optimum(n,V-m)[0]==score+3*(n-3)*(V-2*m)//2
    order.cache_clear()
    exterior.cache_clear()
    return stats


def bundled():
    source=base/'evidence'/'triple_bounds_through_19.jsonl.gz'
    with gzip.open(source,'rt',encoding='ascii') as f:
        totals=Counter()
        for n in range(6,20):
            stats=Counter()
            for m in range(1,comb(n,3)//2+1):
                goal,events=json.loads(next(f))
                signed=segment(n,3,m)
                assert goal==signed==optimum(n,m)[0]
                a,b,c=replay(n,3,m,signed,goal,events,ties=False)
                stats.update(bounds=1,nodes=a,cuts=b,transfers=c)
            order.cache_clear()
            exterior.cache_clear()
            totals.update(stats)
            print(n,dict(stats),flush=True)
        assert f.read()==''
        print('Replayed all comparisons',dict(totals),flush=True)


if __name__=='__main__':
    import sys
    if len(sys.argv)==1:
        bundled()
        raise SystemExit(0)
    cli=argparse.ArgumentParser()
    cli.add_argument('mode',choices=('resume','verify'))
    cli.add_argument('first',type=int)
    cli.add_argument('last',type=int)
    opt=cli.parse_args()
    folder.mkdir(exist_ok=True)
    for n in range(opt.first,opt.last+1):
        path=folder/f'n{n}.jsonl.gz'
        meta=folder/f'n{n}.json'
        if opt.mode=='resume' and not path.is_file():
            generate(n,path)
        report=check(n,path)
        print(report,flush=True)
        if opt.mode=='resume':
            meta.write_text(json.dumps(report,indent=2)+'\n',encoding='ascii')
        else:
            assert report==json.loads(meta.read_bytes())
