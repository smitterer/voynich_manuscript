import sys; sys.path.insert(0,'out/scripts')
from lib import *
from collections import Counter
rng=np.random.default_rng(8)
d=load(); d=d[d.clean].reset_index(drop=True)
g=dict(zip(d.word,d.g)); glen={w:len(x) for w,x in g.items()}
# ---- sandhi robustness
top=set(d.word.value_counts().head(30).index)
def sandhi(sub,sepdot=False,notop=False,n=100):
    A=[];B=[];grp=[]
    for li,(lid,gg) in enumerate(sub.groupby('lid',sort=False)):
        w=gg.word.values; sp=gg.sep_before.values
        for i in range(1,len(w)-2):
            if sepdot and sp[i+1]!='.': continue
            if notop and (w[i] in top or w[i+1] in top): continue
            A.append(g[w[i]][-1]); B.append(g[w[i+1]][0]); grp.append(li)
    A=np.array(A);B=np.array(B);grp=np.array(grp)
    o=mi(A,B); idx={}
    for i,x in enumerate(grp): idx.setdefault(x,[]).append(i)
    nul=[]
    for _ in range(n):
        Bp=B.copy()
        for ix in idx.values(): Bp[ix]=B[rng.permutation(ix)]
        nul.append(mi(A,Bp))
    return o,np.mean(nul),np.std(nul),len(A)
for nm,sub in [('all',d),('A',d[d.currier=='A']),('B',d[d.currier=='B']),('h1',d[d.hand==1]),('h2',d[d.hand==2]),('h3',d[d.hand==3])]:
    print('sandhi',nm,'MI obs %.4f null %.4f±%.4f n=%d'%sandhi(sub))
print('sandhi all, "." separators only','MI obs %.4f null %.4f±%.4f n=%d'%sandhi(d,sepdot=True))
print('sandhi all, no top-30 words','MI obs %.4f null %.4f±%.4f n=%d'%sandhi(d,notop=True))
# ---- wrap test (Rezepte + all): width proxy = EVA chars + spaces
def wrap(sub,label):
    rows=[]
    for pid,gg in sub.groupby('pid',sort=False):
        ls=[x for _,x in gg.groupby('line_num',sort=True)]
        if len(ls)<4: continue
        widths=[sum(len(w) for w in l.word)+len(l)-1 for l in ls]
        W=max(widths[:-1]) if len(widths)>1 else widths[0]
        for a in range(len(ls)-2):   # exclude transitions into nothing; last line excluded as 'next' ok
            gap=W-widths[a]; nxt=ls[a+1].word.iloc[0]; lastw=ls[a].word.iloc[-1]
            rows.append((gg.page.iloc[0],gap,len(nxt),len(lastw)))
    r=pd.DataFrame(rows,columns=['page','gap','nxt','lastw'])
    def st(x): return np.mean(x.nxt+1>x.gap), np.corrcoef(x.gap,x.nxt)[0,1], np.corrcoef(x.gap,x.lastw)[0,1]
    o=st(r); nul=[]
    for _ in range(300):
        x=r.copy(); x['nxt']=x.groupby('page').nxt.transform(lambda s:s.values[rng.permutation(len(s))]); x['lastw']=x.groupby('page').lastw.transform(lambda s:s.values[rng.permutation(len(s))]); nul.append(st(x))
    nul=np.array(nul)
    print(label,'n',len(r),'gap quantiles',r.gap.quantile([.25,.5,.75]).tolist())
    for i,nm in enumerate(['frac first-word-next would not fit in gap','corr(gap, len next first word)','corr(gap, len own last word)']): summ('  wrap '+nm,o[i],nul[:,i])
wrap(d[d.section=='Rezepte'],'Rezepte'); wrap(d[d.section=='Balneo'],'Balneo'); wrap(d[d.section=='Herbal'],'Herbal')
# ---- burstiness: within-page type count in first half vs shuffle; and adjacent-line shared types
def half_types(seqs): return np.mean([len(set(s[:len(s)//2]))/ (len(s)//2) for s in seqs])
pages=[list(gg.word) for _,gg in d.groupby('page',sort=False) if len(gg)>=100]
o=half_types(pages); nul=[half_types([[s[i] for i in rng.permutation(len(s))] for s in pages]) for _ in range(200)]
summ('TTR of first half of page vs within-page shuffle',o,nul)
def win_ttr(seqs,w=20): return np.mean([len(set(s[i:i+w]))/w for s in seqs for i in range(0,len(s)-w+1,w)])
o=win_ttr(pages); nul=[win_ttr([[s[i] for i in rng.permutation(len(s))] for s in pages]) for _ in range(200)]
summ('TTR in 20-word windows vs within-page shuffle',o,nul)
# top vs bottom: mean word length, q-rate, by relative page position quintile (paragraph text), per section
d['rel']=d.groupby('page').cumcount()/d.groupby('page').word.transform('size')
d['qi']=d.g0=='q'; d['quint']=(d.rel*5).astype(int).clip(upper=4)
d['edy']=d.word.str.endswith('edy'); d['aiin']=d.word.str.endswith('aiin'); d['hap']=d.word.map(d.word.value_counts())==1
print(d.groupby(['currier','quint'])[['len','qi','edy','aiin','hap']].mean().round(3))
