import sys; sys.path.insert(0,'out/scripts')
from lib import *
from collections import Counter
from scipy import stats as ss
rng=np.random.default_rng(9)
d=load(); d=d[d.clean].reset_index(drop=True)
g=dict(zip(d.word,d.g)); glen={w:len(x) for w,x in g.items()}
# ---- page drift: per line (excluding par-first lines, mid words only) mean len, q-rate, edy; within-page Spearman with line rank; perm lines within page
m=d[d.mid&(d.line_in_par>1)].copy(); m['q']=m.g0=='q'; m['edy']=m.word.str.endswith('edy'); m['sh']=m.g0=='sh'; m['ch']=m.g0=='ch'; m['o']=m.g0=='o'; m['ol']=m.word.str.endswith('ol'); m['y']=m.g1=='y'
ln=m.groupby(['page','currier','line_num'])[['len','q','edy','sh','ch','o','ol','y']].mean().reset_index()
ln=ln[ln.groupby('page').line_num.transform('size')>=8]
def drift(x,col,perm=False):
    out=[]
    for p,gg in x.groupby('page'):
        r=gg.line_num.rank().values
        if perm: r=rng.permutation(r)
        v=gg[col].values
        if v.std()>0: out.append(np.corrcoef(r,ss.rankdata(v))[0,1])
    return np.mean(out)
for cur in ['A','B']:
    x=ln[ln.currier==cur]; print(cur,'pages',x.page.nunique(),'lines',len(x))
    for col in ['len','q','edy','sh','ch','o','ol','y']:
        o=drift(x,col); nul=[drift(x,col,True) for _ in range(300)]; summ(f'  drift mean within-page Spearman(line rank,{col})',o,nul)
# effect size: top third vs bottom third of lines in page
ln['third']=(ln.groupby('page').line_num.rank(pct=True)*3).clip(upper=2.999).astype(int)
print(ln.groupby(['currier','third'])[['len','q','edy','sh','y']].mean().round(3))
# ---- A/B edit operations
from rapidfuzz.distance import Levenshtein
cA=Counter(d[d.currier=='A'].word); cB=Counter(d[d.currier=='B'].word); nA=sum(cA.values()); nB=sum(cB.values())
typA=[w for w,c in cA.items() if c>=3 and (c/nA)/((cB.get(w,0)+0.5)/nB)>=4]
typB=[w for w,c in cB.items() if c>=3 and (c/nB)/((cA.get(w,0)+0.5)/nA)>=4]
print('typical A',len(typA),'typical B',len(typB))
def ops(X,Y,cx,cy,same=False):
    c=Counter()
    for a in X:
        for b in Y:
            if a==b or abs(glen[a]-glen[b])>1: continue
            if same and a>=b: continue
            e=Levenshtein.editops(g[a],g[b])
            if len(e)==1:
                t,i,j=e[0]
                op=('ins '+g[b][j]) if t=='insert' else (('del '+g[a][i]) if t=='delete' else f'sub {g[a][i]}>{g[b][j]}')
                c[op]+=1
    return c
cab=ops(typA,typB,cA,cB); print('A->B ops (type pairs)',sum(cab.values()),cab.most_common(15))
caa=ops(typA,typA,cA,cA,True); print('A-A',sum(caa.values()),caa.most_common(10))
cbb=ops(typB,typB,cB,cB,True); print('B-B',sum(cbb.values()),cbb.most_common(10))
# glyph-level: e-rate difference, a quick look at which glyph bigrams differ most
# ---- paragraph-first-word echo
pars=[list(gg.word) for _,gg in d.groupby('pid',sort=False)]; pg=[gg.page.iloc[0] for _,gg in d.groupby('pid',sort=False)]
GAL={'p','t','k','f'}
dif=[]
for i,s in enumerate(pars):
    if len(s)<12 or g[s[0]][0] not in GAL or glen[s[0]]<4: continue
    r=''.join(g[s[0]][1:])
    own=min(ned(r,w) for w in s[1:11])
    oth=[min(ned(r,w) for w in pars[j][1:11]) for j in range(len(pars)) if j!=i and pg[j]==pg[i] and len(pars[j])>=12]
    if oth: dif.append(own-np.mean(oth))
dif=np.array(dif); print('par-first echo: n',len(dif),'mean diff own-other',dif.mean().round(4),'t',ss.ttest_1samp(dif,0),'frac<0',np.mean(dif<0),np.mean(dif>0))
