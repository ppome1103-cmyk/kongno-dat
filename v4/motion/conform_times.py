"""Conform an approved cut list to edited REAL speech starts. Never synthesize word times.
A bounded dynamic program chooses actual 30 Hz cuts, minimizing squared distance from target
plus distance to an actual word onset. A brief evidence shot must stay between 1s and 2s.
"""
from collections import deque
import numpy as np,math
FPS=30
def fit_cuts(desired,duration,word_starts,evidence_idxs=(),strong=None,custom_bounds=None):
    N=round(duration*FPS);n=len(desired);ii=np.arange(N+1)
    inf=1.e16
    # data distance array: only terms near a candidate cut, not clip-tail or silence.
    ww=np.asarray([round(v*FPS) for v in word_starts],int)
    wd=np.minimum(8,np.abs(ii[:,None]-ww[None,:]).min(axis=1)) if len(ww) else np.zeros(N+1)
    prev=np.full(N+1,inf);prev[0]=0; parent=[None]
    for j in range(1,n+1):
        is_ev=j-1 in evidence_idxs
        lo,hi=(30,60) if is_ev else (18,85)
        if custom_bounds and j-1 in custom_bounds:lo,hi=custom_bounds[j-1]
        target=N if j==n else round(desired[j]*FPS)
        lock=strong is not None and j in strong
        cost=(ii-target)**2*(8 if lock else 1)+.33*wd**2
        if j==n:cost=np.where(ii==N,0,inf)
        nxt=np.full(N+1,inf);path=np.full(N+1,-1,int);active=deque()
        for x in range(N+1):
            k=x-lo
            if k>=0:
                while active and prev[active[-1]]>=prev[k]:active.pop()
                active.append(k)
            while active and active[0]<x-hi:active.popleft()
            if active:
                k=active[0]
                if prev[k]<inf and cost[x]<inf:nxt[x]=prev[k]+cost[x];path[x]=k
        parent.append(path);prev=nxt
    if prev[N]>=inf:raise ValueError(f'Unachievable cadence: {n} shots, {duration}s, evidence {evidence_idxs}')
    seq=[N];k=N
    for j in range(n,0,-1):
        k=parent[j][k];seq.append(k)
    return [int(x) for x in seq[::-1]]
def remap(time,pos,tgt):
    # Smooth constraints between consecutive speech anchors. No claim of predicted word sync.
    return float(np.interp(time,np.asarray(pos),np.asarray(tgt)))
if __name__=='__main__':
    a=fit_cuts([0,1.61,4.13,6.19,6.55],8,[.03,1.58,3.86,4.11,5.12,6.51],evidence_idxs=[2])
    assert a[0]==0 and a[-1]==240 and 30<=a[3]-a[2]<=60
    print(a)
