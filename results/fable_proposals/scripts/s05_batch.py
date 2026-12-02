import sys; sys.path.insert(0,'out/scripts')
from lib import *
rng=np.random.default_rng(5)
d=load(); d=d[d.clean].reset_index(drop=True)
g=dict(zip(d.word,d.g)); glen={w:len(x) for w,x in g.items()}
L=[]
for lid,gg in d.groupby('lid',sort=False):
    L.append(dict(page=gg.page.iloc[0],par=gg.pid.iloc[0],ln=gg.line_num.iloc[0],lip=gg.line_in_par.iloc[0],w=list(gg.word),sec=gg.section.iloc[0]))
bypar={}
for l in L: bypar.setdefault(l['par'],[]).append(l)
# (a) vertical within paragraph, permuting lines 2..n within paragraph (first line excluded: gallows/p-f line)
def best(w,line): return min(ned(w,x) for x in line)
def vert(perm=False):
    res={D:[] for D in range(1,5)}
    for p,ls in bypar.items():
        ls=ls[1:]
        if len(ls)<5: continue
        if perm: ls=[ls[i] for i in rng.permutation(len(ls))]
        for i in range(len(ls)):
            cur=ls[i]['w'][1:-1]
            if len(cur)<2: continue
            for D in range(1,5):
                if i-D>=0 and len(ls[i-D]['w'])>=4: res[D].append(np.mean([best(w,ls[i-D]['w']) for w in cur]))
    return {D:(np.mean(v),len(v)) for D,v in res.items()}
obs=vert(); nul=[vert(True) for _ in range(100)]
for D in range(1,5): print('n',obs[D][1]); summ(f'(a) within-par best-match ned line {D} above',obs[D][0],[n[D][0] for n in nul])
# (b) lag-2 first-glyph sharing controlling sandhi: permute w_{i} within (page, last glyph of predecessor, own length)
lines=[l['w'] for l in L if len(l['w'])>=5]; pg=[l['page'] for l in L if len(l['w'])>=5]
def lag2(seqs):
    v=[];r=[]
    for s in seqs:
        for i in range(1,len(s)-3):
            a,c=s[i],s[i+2]
            if a==c: continue
            v.append(g[a][0]==g[c][0]); r.append(ned(a,c))
    return np.mean(v),np.mean(r)
def shuf_sandhi(seqs):
    b={}
    for li,s in enumerate(seqs):
        for i in range(2,len(s)-1):
            b.setdefault((pg[li],g[s[i-1]][-1],glen[s[i]]),[]).append((li,i))
    out=[list(s) for s in seqs]
    for items in b.values():
        ws=[seqs[li][i] for li,i in items]; perm=rng.permutation(len(ws))
        for (li,i),j in zip(items,perm): out[li][i]=ws[j]
    return out
o=lag2(lines); nul=np.array([lag2(shuf_sandhi(lines)) for _ in range(100)])
summ('(b) lag2 same-first-glyph | sandhi+len+page preserved',o[0],nul[:,0]); summ('(b) lag2 ned | same',o[1],nul[:,1])
# NOTE: this null changes predecessor's successor relation only approx (swapped word's own last glyph changes next constraint)
# (c) profile by line-in-paragraph
rows=[]
for p,ls in bypar.items():
    n=len(ls)
    for k,l in enumerate(ls):
        w=l['w']; inner=w[1:]
        cls='first' if k==0 else ('last' if k==n-1 else 'mid')
        if n<3: continue
        rows.append(dict(par=p,page=l['page'],sec=l['sec'],cls=cls,k=k,n=n,nw=len(w),
            pf=np.mean([any(x in('p','f','cph','cfh') for x in g[x_]) for x_ in inner]) if inner else np.nan,
            mlen=np.mean([glen[x] for x in inner]) if inner else np.nan,
            m_end=g[w[-1]][-1]=='m', y_end=g[w[-1]][-1]=='y', lastlen=glen[w[-1]],
            kt=np.mean([any(x in('k','t','ckh','cth') for x in g[x_]) for x_ in inner]) if inner else np.nan,
            q=np.mean([g[x_][0]=='q' for x_ in inner]) if inner else np.nan))
r=pd.DataFrame(rows)
print(r.groupby('cls')[['nw','pf','kt','q','mlen','m_end','y_end','lastlen']].mean().round(3)); print(r.cls.value_counts())
print(r[r.cls!='first'].assign(kk=lambda x:x.k.clip(upper=8)).groupby('kk')[['pf','mlen','q','m_end']].mean().round(3))
# permutation: class labels of line-final words within paragraph (mid vs last lines) for m_end
def perm_test(col,c1,c2,by='par',n=500):
    x=r[r.cls.isin([c1,c2])].dropna(subset=[col]); o=x[x.cls==c1][col].mean()-x[x.cls==c2][col].mean()
    nul=[]
    grp=x.groupby(by).indices; cl=x.cls.values; v=x[col].values.astype(float)
    for _ in range(n):
        c=cl.copy()
        for ix in grp.values(): c[ix]=cl[rng.permutation(ix)]
        nul.append(v[c==c1].mean()-v[c==c2].mean())
    summ(f'(c) {col} {c1}-{c2} perm within {by}',o,nul)
for col in ['pf','kt','q','mlen']: perm_test(col,'first','mid')
for col in ['m_end','y_end','lastlen','mlen','q','pf']: perm_test(col,'last','mid')
