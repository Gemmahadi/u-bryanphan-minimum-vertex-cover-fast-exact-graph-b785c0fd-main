# Minimum Vertex Cover: exact size, N<=40, up to 64 graphs, least CPU.
# Pass 1: 2^N enumeration — dead at N=40.
# Pass 2: branch and bound on edges. Pick an uncovered edge (u,v):
# branch include u / include v. Lower bound = greedy maximal matching
# on the remaining edges (each matched edge needs its own cover
# vertex). Kernel: degree-0 vertices vanish, degree-1 vertex's
# neighbour is forced in. Bitmasks as Python ints keep it fast.
import sys,glob
sys.setrecursionlimit(10000)

def solve(n,edges):
    adj=[0]*n
    for u,v in edges:
        adj[u]|=1<<v;adj[v]|=1<<u
    best=[n]
    def bound(mask):
        # greedy maximal matching lower bound on remaining graph
        used=0;cnt=0;m=mask
        while m:
            lsb=m&-m;u=lsb.bit_length()-1
            nb=adj[u]&m&~used
            if nb:
                v=(nb&-nb).bit_length()-1
                used|=lsb|(1<<v);cnt+=1;m&=~(lsb|(1<<v))
            else:
                m&=~lsb
        return cnt
    def rec(mask,chosen):
        # strip isolated vertices
        while True:
            iso=0;m=mask
            while m:
                lsb=m&-m;u=lsb.bit_length()-1
                if not adj[u]&mask:iso|=lsb
                m&=~lsb
            if not iso:break
            mask&=~iso
        if not mask:
            if chosen<best[0]:best[0]=chosen
            return
        if chosen+bound(mask)>=best[0]:return
        # degree-1 forcing: neighbour of a leaf is in some optimum
        m=mask
        while m:
            lsb=m&-m;u=lsb.bit_length()-1
            nb=adj[u]&mask
            if nb and not nb&(nb-1):
                v=nb.bit_length()-1
                rec(mask&~(1<<v),chosen+1)
                return
            m&=~lsb
        # branch on a max-degree vertex: include it, or include all
        # its neighbours (the classic bounded search tree)
        u=max((bin(adj[i]&mask).count('1'),i) for i in range(n) if mask>>i&1)[1]
        rec(mask&~(1<<u),chosen+1)
        nb=adj[u]&mask
        rec(mask&~nb&~(1<<u),chosen+bin(nb).count('1'))
    rec((1<<n)-1,0)
    return best[0]

for f in glob.glob('/input/*.in'):
    data=list(map(int,open(f).read().split()))
    it=iter(data);t=next(it);out=[]
    for _ in range(t):
        n=next(it);m=next(it)
        edges=[(next(it),next(it)) for _ in range(m)]
        out.append(str(solve(n,edges)))
    open('/output/'+f.split('/')[-1][:-3]+'.out','w').write('\n'.join(out))
