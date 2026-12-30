"""Exact Johnson maxima by branching and integral upper certificates.

Python 3.10+, NumPy and SciPy. A solver only proposes nonnegative transfers.
Every bound used for pruning is recomputed in integer arithmetic. An invalid
proposal can slow the search but cannot justify an invalid bound. Final
witnesses are checked for closure, size and edge count independently.
"""
from argparse import ArgumentParser
from functools import lru_cache
from itertools import combinations
from math import comb, gcd
from pathlib import Path
import json
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import maximum_flow, breadth_first_order

if not __debug__:
    raise SystemExit("Run without -O so the certificate checks are enabled.")


def indices(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


class Slice:
    def __init__(self, r, b):
        assert 1 <= r <= b
        self.r, self.b = r, b
        self.words = list(combinations(range(r+b), r))
        self.n = n = len(self.words)
        self.all = (1 << n) - 1
        self.weight = [sum(x) - r*(r-1)//2 for x in self.words]
        self.pred, self.down, self.up = [], [], [0]*n
        self.ix = {x:i for i,x in enumerate(self.words)}
        for i,x in enumerate(self.words):
            ps = [self.ix[x[:j]+(t-1,)+x[j+1:]] for j,t in enumerate(x)
                  if t and (j == 0 or t > x[j-1]+1)]
            d = 1 << i
            for j in ps:
                d |= self.down[j]
            self.pred.append(ps)
            self.down.append(d)
        for i in reversed(range(n)):
            self.up[i] |= 1 << i
            for j in self.pred[i]:
                self.up[j] |= self.up[i]
        self.colex = sorted(range(n), key=lambda i:self.words[i][::-1])
        self.weight_sum = lru_cache(maxsize=24000)(self._weight_sum)
        self.flow = lru_cache(maxsize=18000)(self._flow)
        self.bases = lru_cache(maxsize=10000)(self._bases)
        self.nodes = self.certs = self.transfers = 0

    def _weight_sum(self, M):
        return sum(self.weight[i] for i in indices(M))

    def _bases(self, M):
        # Original cover relations suffice even on subsets of a poset.
        labels = list(indices(M))
        ix = {i:j for j,i in enumerate(labels)}
        arcs = [(a,ix[t]) for a,i in enumerate(labels) for t in self.pred[i] if t in ix]
        return labels, arcs

    def _flow(self, M, den, num, proof=None):
        labels, arcs = self.bases(M)
        n = len(labels)
        S,T = n,n+1
        coeff = [den*self.weight[i] - num for i in labels]
        if max(coeff) <= 0 or min(coeff) >= 0:
            if proof is not None:
                proof.append([den,num,[]])
            return sum(max(c,0) for c in coeff), 0
        src = [i for i,j in arcs]
        dst = [j for i,j in arcs]
        cap = [10**8]*len(arcs)
        for a,val in enumerate(coeff):
            if val:
                src.append(S if val > 0 else a)
                dst.append(a if val > 0 else T)
                cap.append(abs(val))
        assert max(cap) < 2**31
        A = coo_matrix((cap,(src,dst)), shape=(n+2,n+2), dtype=np.int64).tocsr()
        f = maximum_flow(A,S,T)
        # Reconstruct a dual inequality WITHOUT using the reported flow value.
        # For a cover i -> j we know x_i <= x_j for each feasible completion.
        # Replacing t*x_i by t*x_j only increases the objective for t >= 0.
        block = f.flow.tocoo()
        transfer = {(int(i),int(j)):int(t) for i,j,t in zip(block.row,block.col,block.data)
                    if i < n and j < n and t > 0}
        for i,j in arcs:
            t = transfer.get((i,j),0)
            coeff[i] -= t
            coeff[j] += t
        if proof is None:
            self.certs += 1
            self.transfers += len(transfer)
        else:
            proof.append([den,num,[[labels[i],labels[j],t] for (i,j),t in transfer.items()]])
        upper = sum(max(c,0) for c in coeff)
        if upper == 0:
            return 0,0
        # The reachable set is only a heuristic for choosing the next slope.
        residual = A - f.flow
        residual.eliminate_zeros()
        reachable = breadth_first_order(residual,S,return_predecessors=False)
        D = sum(1 << labels[int(i)] for i in reachable if i < n)
        return upper,D

    def slope(self, M, k):
        # Locate a useful supporting line. No bound from a smaller block
        # is assumed valid on the whole active set.
        while True:
            size, weight = M.bit_count(), self.weight_sum(M)
            g = gcd(size,weight)
            den, num = size//g, weight//g
            surplus,D = self.flow(M,den,num)
            d = D.bit_count()
            if not surplus or not 0 < d < size or d == k:
                return den,num,M
            if k < d:
                M = D
            else:
                M ^= D
                k -= d

    def start(self,m):
        candidates = [(1<<m)-1, sum(1<<i for i in self.colex[:m])]
        for R in range(1,self.r+1):
            for B in range(1,self.b+1):
                if comb(R+B,R) == m:
                    a = self.r-R
                    candidates.append(sum(1<<i for i,x in enumerate(self.words)
                                          if (not a or x[a-1] == a-1) and x[-1] < self.r+B))
        return max(candidates,key=self.weight_sum)

    def verify(self, F, m, value):
        # Directly visit each pair 01, including nonadjacent positions.
        assert F & ~self.all == 0 and F.bit_count() == m
        total = 0
        for i in indices(F):
            A = set(self.words[i])
            for t in A:
                for s in range(t):
                    if s in A:
                        continue
                    swapped = tuple(sorted((A-{t})|{s}))
                    assert F >> self.ix[swapped] & 1
                    total += 1
        assert total == value
        return total

    def solve(self,m, *, collect=None, proof=None):
        assert 0 < m <= self.n
        witness = self.start(m)
        best = self.weight_sum(witness)
        old = self.nodes
        def visit(M,k,yes,value):
            nonlocal best,witness
            self.nodes += 1
            n = M.bit_count()
            if k == 0 or k == n:
                F = yes if not k else yes | M
                score = value if not k else value + self.weight_sum(M)
                if collect is not None and score >= best:
                    if score > best:
                        collect.clear()
                    collect.append(F)
                if score > best:
                    self.verify(F,m,score)
                    best,witness = score,F
                return
            drop = add = 0
            for i in indices(M):
                if (self.down[i]&M).bit_count() > k:
                    drop |= 1<<i
                if (self.up[i]&M).bit_count() > n-k:
                    add |= 1<<i
            if drop & add or add.bit_count() > k or drop.bit_count() > n-k:
                return
            if drop or add:
                return visit(M^drop^add,k-add.bit_count(),yes|add,value+self.weight_sum(add))
            den,num,mid = self.slope(M,k)
            surplus,_ = self.flow(M,den,num)
            if surplus + num*k < (best+int(collect is None)-value)*den:
                if proof is not None:
                    check,_=self._flow(M,den,num,proof)
                    assert check==surplus
                return
            def score(i):
                d = (M & self.down[i]).bit_count()
                u = (M & self.up[i]).bit_count()
                return min(d*(n-k),u*k), d*u
            i = max(indices(mid),key=score)
            if proof is not None:
                proof.append(i)
            D,U = M & self.down[i], M & self.up[i]
            visit(M^D,k-D.bit_count(),yes|D,value+self.weight_sum(D))
            visit(M^U,k,yes,value)
        visit(self.all,m,0,0)
        self.verify(witness,m,best)
        return dict(m=m,edges=best,mask=hex(witness),nodes=self.nodes-old)


def main():
    parser = ArgumentParser()
    parser.add_argument('r',type=int)
    parser.add_argument('b',type=int)
    parser.add_argument('sizes',type=int,nargs='*')
    parser.add_argument('--json',type=Path)
    opt = parser.parse_args()
    sl = Slice(opt.r,opt.b)
    rows = []
    sizes = opt.sizes or range(1,sl.n//2+1)
    for m in sizes:
        row = sl.solve(m)
        rows.append(row)
        if opt.sizes or m%50 == 0 or m == sl.n//2:
            print(sl.r,sl.b,m,row['edges'],sl.nodes,sl.certs,sl.transfers,flush=True)
    if opt.json:
        opt.json.write_text(json.dumps(dict(r=sl.r,b=sl.b,rows=rows,nodes=sl.nodes,
            certificates=sl.certs,transfers=sl.transfers),indent=2)+'\n',encoding='utf-8')


if __name__ == '__main__':
    main()
