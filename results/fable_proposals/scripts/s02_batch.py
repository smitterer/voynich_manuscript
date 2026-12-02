import sys; sys.path.insert(0,'out/scripts')
from lib import *
rng=np.random.default_rng(2)
d=load(); d=d[d.clean].reset_index(drop=True)
lines=[g for _,g in d.groupby('lid',sort=False)]
midw=[(g.page.iloc[0],list(g.word[g.mid])) for g in lines if g.mid.sum()>=2]
seqs=[s for _,s in midw]
glen={w:l for w,l in zip(d.word,d.len)}
# T2b length autocorrelation (glyph length), within-line perm
def lencorr(seqs,k):
    a=[glen[s[i]] for s in seqs for i in range(len(s)-k)]; b=[glen[s[i+k]] for s in seqs for i in range(len(s)-k)]
    return np.corrcoef(a,b)[0,1]
for k in range(1,6):
    obs=lencorr(seqs,k)
    null=[lencorr([[s[i] for i in rng.permutation(len(s))] for s in seqs],k) for _ in range(100)]
    summ(f'T2b len autocorr lag{k} line-null',obs,null)
# T2c lag ned with page x length stratified null (keeps length sequence)
def lag_ned(seqs,k): return np.mean([ned(s[i],s[i+k]) for s in seqs for i in range(len(s)-k)])
def shuffle_strat(midw):
    # permute words within (page,len)
    buckets={}
    for li,(p,s) in enumerate(midw):
        for i,w in enumerate(s): buckets.setdefault((p,glen[w]),[]).append((li,i,w))
    out=[list(s) for _,s in midw]
    for key,items in buckets.items():
        ws=[w for _,_,w in items]; perm=rng.permutation(len(ws))
        for (li,i,_),j in zip(items,perm): out[li][i]=ws[j]
    return out
nul=[[lag_ned(sh,k) for k in range(1,6)] for sh in (shuffle_strat(midw) for _ in range(100))]
nul=np.array(nul)
for k in range(1,6): summ(f'T2c ned lag{k} page×len-strat null',lag_ned(seqs,k),nul[:,k-1])
# T5: which part is shared: first glyph, last glyph, between w_i and w_{i+k}
g=dict(zip(d.word,d.g))
def share(seqs,k,f): return np.mean([f(g[s[i]])==f(g[s[i+k]]) for s in seqs for i in range(len(s)-k)])
fs={'first':lambda x:x[0],'last':lambda x:x[-1],'first2':lambda x:tuple(x[:2]),'last2':lambda x:tuple(x[-2:])}
for k in (1,2,3):
    shl=[[[s[i] for i in rng.permutation(len(s))] for s in seqs] for _ in range(100)]
    shp=[shuffle_strat(midw) for _ in range(100)]
    for nm,f in fs.items():
        o=share(seqs,k,f)
        summ(f'T5 lag{k} same {nm} line-null',o,[share(s,k,f) for s in shl])
        summ(f'T5 lag{k} same {nm} page×len-null',o,[share(s,k,f) for s in shp])
