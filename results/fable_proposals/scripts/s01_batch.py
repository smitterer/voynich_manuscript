import sys; sys.path.insert(0,'out/scripts')
from lib import *
rng=np.random.default_rng(1)
d=load(); d=d[d.clean].reset_index(drop=True)
print(len(d))
# ---------- T1 sandhi: last glyph w_i x first glyph w_{i+1}, both mid, same line
lines=[g for _,g in d.groupby('lid',sort=False)]
def pairs_from(seq_lists):
    A=[];B=[]
    for s in seq_lists:
        A+= [x[-1] for x in s[:-1]]; B+=[x[0] for x in s[1:]]
    return A,B
mids=[list(g.g[g.mid]) for g in lines if g.mid.sum()>=3]
A,B=pairs_from(mids); obs=mi(A,B); print('T1 n pairs',len(A))
null=[]
for _ in range(200):
    sh=[[s[i] for i in rng.permutation(len(s))] for s in mids]
    null.append(mi(*pairs_from(sh)))
summ('T1 MI(last glyph, next first glyph) within-line perm',obs,null)
# strongest cells
from collections import Counter
ca=Counter(A);cb=Counter(B);cab=Counter(zip(A,B));n=len(A)
rows=[(x,y,c,ca[x]*cb[y]/n) for (x,y),c in cab.items() if ca[x]*cb[y]/n>=20]
rows.sort(key=lambda r:(r[2]-r[3])/np.sqrt(r[3]))
print('under:',[(x,y,c,round(e,1)) for x,y,c,e in rows[:10]])
print('over:',[(x,y,c,round(e,1)) for x,y,c,e in rows[-10:]])
# ---------- T2 lag-k similarity among mid words, page null (mid permuted within page) and line null
def lag_stats(seqs,K=6):
    out=[]
    for k in range(1,K+1):
        v=[ned(s[i],s[i+k]) for s in seqs for i in range(len(s)-k)]
        r=[s[i]==s[i+k] for s in seqs for i in range(len(s)-k)]
        out.append((np.mean(v),np.mean(r),len(v)))
    return out
midw=[(g.page.iloc[0],list(g.word[g.mid])) for g in lines if g.mid.sum()>=2]
seqs=[s for _,s in midw]
obs=lag_stats(seqs)
# page null
pages={}
for p,s in midw: pages.setdefault(p,[]).append(s)
nullp=[];nulll=[]
for _ in range(100):
    sh=[]
    for p,ss in pages.items():
        flat=[w for s in ss for w in s]; flat=[flat[i] for i in rng.permutation(len(flat))]
        k=0
        for s in ss: sh.append(flat[k:k+len(s)]); k+=len(s)
    nullp.append(lag_stats(sh))
    sh=[[s[i] for i in rng.permutation(len(s))] for s in seqs]
    nulll.append(lag_stats(sh))
nullp=np.array(nullp);nulll=np.array(nulll)
for k in range(6):
    print('T2 lag',k+1,'n',obs[k][2])
    summ('   ned page-null',obs[k][0],nullp[:,k,0]); summ('   ned line-null',obs[k][0],nulll[:,k,0])
    summ('   rep page-null',obs[k][1],nullp[:,k,1]); summ('   rep line-null',obs[k][1],nulll[:,k,1])
