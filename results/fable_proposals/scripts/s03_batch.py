import sys; sys.path.insert(0,'out/scripts')
from lib import *
rng=np.random.default_rng(3)
d=load(); d=d[d.clean].reset_index(drop=True)
g=dict(zip(d.word,d.g)); glen={w:len(x) for w,x in g.items()}
lines=[gg for _,gg in d.groupby('lid',sort=False)]
meta=[(gg.page.iloc[0],gg.currier.iloc[0],gg.hand.iloc[0],gg.section.iloc[0]) for gg in lines]
allw=[list(gg.word) for gg in lines]
def strat_shuffle(seqs,keys):
    b={}
    for li,s in enumerate(seqs):
        for i,w in enumerate(s): b.setdefault((keys[li],glen[w]),[]).append((li,i,w))
    out=[list(s) for s in seqs]; fixed=0
    for items in b.values():
        ws=[w for *_,w in items]; perm=rng.permutation(len(ws))
        if len(set(ws))==1: fixed+=len(ws)
        for (li,i,_),j in zip(items,perm): out[li][i]=ws[j]
    return out,fixed
def stat(seqs,k,kind,excl_rep=False):
    v=[]
    for s in seqs:
        for i in range(len(s)-k):
            a,b=s[i],s[i+k]
            if excl_rep and a==b: continue
            if kind=='ned': v.append(ned(a,b))
            elif kind=='first': v.append(g[a][0]==g[b][0])
            elif kind=='last2': v.append(g[a][-2:]==g[b][-2:])
    return np.mean(v)
for sub in ['all','A','B',1,2,3]:
    idx=[i for i,(p,c,h,s) in enumerate(meta) if sub=='all' or c==sub or h==sub]
    seqs=[[w for w in allw[i][1:-1]] for i in idx]; keep=[j for j,s in enumerate(seqs) if len(s)>=2]
    seqs=[seqs[j] for j in keep]
    kp=[meta[idx[j]][0] for j in keep]; kh=[(meta[idx[j]][2],meta[idx[j]][3]) for j in keep]
    print('==',sub,'lines',len(seqs),'words',sum(map(len,seqs)))
    shp=[strat_shuffle(seqs,kp) for _ in range(60)]; shh=[strat_shuffle(seqs,kh) for _ in range(60)]
    print('  fixed frac page-strat',shp[0][1]/sum(map(len,seqs)),'hand/sec-strat',shh[0][1]/sum(map(len,seqs)))
    for k in (1,2,3):
        for kind,ex in [('ned',False),('ned',True),('first',True),('last2',True)]:
            o=stat(seqs,k,kind,ex)
            summ(f'  lag{k} {kind} exclrep={ex} page×len',o,[stat(s,k,kind,ex) for s,_ in shp])
            if sub=='all': summ(f'  lag{k} {kind} exclrep={ex} hand×sec×len',o,[stat(s,k,kind,ex) for s,_ in shh])
