import sys; sys.path.insert(0,'out/scripts')
from lib import *
from collections import Counter
rng=np.random.default_rng(6)
d=load(); d=d[d.clean].reset_index(drop=True)
g=dict(zip(d.word,d.g)); glen={w:len(x) for w,x in g.items()}
L=[(gg.page.iloc[0],list(gg.word)) for _,gg in d.groupby('lid',sort=False)]
# (4) repeated bigrams + order asymmetry, within-line bigrams, all positions; nulls: within-line perm
def bg(seqs):
    c=Counter((a,b) for s in seqs for a,b in zip(s[:-1],s[1:]) if a!=b)
    rep=sum(1 for v in c.values() if v>=2); tok=sum(v for v in c.values() if v>=2)
    und={}
    for (a,b),v in c.items(): und.setdefault(frozenset((a,b)),[]).append(v)
    num=den=0
    for k,v in und.items():
        t=sum(v)
        if t>=4: num+=abs(v[0]-(v[1] if len(v)>1 else 0)); den+=t
    return rep,tok,num/den,den
seqs=[s for _,s in L if len(s)>=2]
o=bg(seqs); print('bigram obs',o)
nl=np.array([bg([[s[i] for i in rng.permutation(len(s))] for s in seqs]) for _ in range(200)])
for i,nm in enumerate(['distinct bigram types >=2','tokens in repeated bigrams','order asymmetry (pairs>=4)']): summ('(4) '+nm+' line-null',o[i],nl[:,i])
# mid-only version to avoid edge-position vocabulary creating asymmetry
seqm=[s[1:-1] for s in seqs if len(s)>=4]
o=bg(seqm); nl=np.array([bg([[s[i] for i in rng.permutation(len(s))] for s in seqm]) for _ in range(200)])
for i,nm in enumerate(['distinct bigram types >=2','tokens in repeated bigrams','order asymmetry (pairs>=4)']): summ('(4mid) '+nm+' line-null',o[i],nl[:,i])
c=Counter((a,b) for s in seqm for a,b in zip(s[:-1],s[1:]) if a!=b)
print([(a,b,v,c.get((b,a),0)) for (a,b),v in c.most_common(25)])
# (3) length by position in line (lines >=8 words), from start and from end; z vs within-line perm
long=[s for s in seqs if len(s)>=8]
def prof(ss): 
    return [np.mean([glen[s[i]] for s in ss]) for i in (0,1,2,3,-4,-3,-2,-1)]+[np.mean([g[s[i]][0]=='q' for s in ss]) for i in (0,1,2,3,-4,-3,-2,-1)]
o=prof(long); nl=np.array([prof([[s[i] for i in rng.permutation(len(s))] for s in long]) for _ in range(200)])
for i,nm in enumerate(['len p1','len p2','len p3','len p4','len p-4','len p-3','len p-2','len p-1','q p1','q p2','q p3','q p4','q p-4','q p-3','q p-2','q p-1']): summ('(3) '+nm,o[i],nl[:,i])
# (2) same-line vs cross-line pairs at equal sequence distance k (paragraph running sequence), mid words only
d['seq']=d.groupby('pid').cumcount()
recs=[]
for pid,gg in d.groupby('pid',sort=False):
    w=gg.word.values; mid=gg.mid.values; lid=gg.lid.values; pg=gg.page.iloc[0]
    for k in range(2,7):
        for i in range(len(w)-k):
            if mid[i] and mid[i+k] and w[i]!=w[i+k]:
                recs.append((pg,k,lid[i]==lid[i+k],ned(w[i],w[i+k]),g[w[i]][0]==g[w[i+k]][0],abs(glen[w[i]]-glen[w[i+k]])))
R=pd.DataFrame(recs,columns=['page','k','same','ned','first','dl'])
print(R.groupby(['k','same'])[['ned','first','dl']].agg(['mean','size']).round(4))
pages=R.page.unique()
for k in range(2,7):
    x=R[R.k==k]; s=x.groupby(['page','same']).ned.agg(['sum','count']).unstack(fill_value=0)
    def diff(ix): 
        t=s.loc[ix].sum(); return t[('sum',True)]/t[('count',True)]-t[('sum',False)]/t[('count',False)]
    o=diff(s.index); bs=[diff(rng.choice(s.index,len(s.index))) for _ in range(500)]
    print(f'(2) k={k} ned same-line minus cross-line = {o:+.4f}  boot95 [{np.percentile(bs,2.5):+.4f},{np.percentile(bs,97.5):+.4f}]')
