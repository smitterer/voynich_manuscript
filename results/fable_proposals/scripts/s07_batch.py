import sys; sys.path.insert(0,'out/scripts')
from lib import *
from collections import Counter
rng=np.random.default_rng(7)
d=load(); d=d[d.clean].reset_index(drop=True)
g=dict(zip(d.word,d.g)); glen={w:len(x) for w,x in g.items()}
L=[(gg.page.iloc[0],list(gg.word)) for _,gg in d.groupby('lid',sort=False)]
mids=[(p,s[1:-1]) for p,s in L if len(s)>=5]
seqs=[s for _,s in mids]
# (i) edge-preserving shuffle: permute within (page, first glyph, last glyph)
def edge_shuffle(mids,with_len=False):
    b={}
    for li,(p,s) in enumerate(mids):
        for i,w in enumerate(s):
            key=(p,g[w][0],g[w][-1])+((glen[w],) if with_len else ())
            b.setdefault(key,[]).append((li,i))
    out=[list(s) for _,s in mids]
    for items in b.values():
        ws=[mids[li][1][i] for li,i in items]; perm=rng.permutation(len(ws))
        for (li,i),j in zip(items,perm): out[li][i]=ws[j]
    return out
def stats(ss):
    c=Counter((a,b) for s in ss for a,b in zip(s[:-1],s[1:]) if a!=b)
    tok=sum(v for v in c.values() if v>=2)
    und={}
    for (a,b),v in c.items(): und.setdefault(frozenset((a,b)),[]).append(v)
    num=den=0
    for v in und.values():
        t=sum(v)
        if t>=4: num+=abs(v[0]-(v[1] if len(v)>1 else 0)); den+=t
    a1=[glen[s[i]] for s in ss for i in range(len(s)-1)]; b1=[glen[s[i+1]] for s in ss for i in range(len(s)-1)]
    n1=np.mean([ned(s[i],s[i+1]) for s in ss for i in range(len(s)-1) if s[i]!=s[i+1]])
    n2=np.mean([ned(s[i],s[i+2]) for s in ss for i in range(len(s)-2) if s[i]!=s[i+2]])
    l2=np.mean([g[s[i]][-2:]==g[s[i+1]][-2:] for s in ss for i in range(len(s)-1) if s[i]!=s[i+1]])
    r1=np.mean([s[i]==s[i+1] for s in ss for i in range(len(s)-1)]); r2=np.mean([s[i]==s[i+2] for s in ss for i in range(len(s)-2)])
    return tok,num/max(den,1),np.corrcoef(a1,b1)[0,1],n1,n2,l2,r1,r2
names=['tokens in repeated bigrams','order asymmetry','len corr lag1','ned lag1 (no rep)','ned lag2 (no rep)','same last2 lag1','rep lag1','rep lag2']
o=stats(seqs)
for wl in (False,True):
    nl=np.array([stats(edge_shuffle(mids,wl)) for _ in range(100)])
    for i,nm in enumerate(names): summ(f'(i) edge-preserving{"+len" if wl else ""}: {nm}',o[i],nl[:,i])
# (ii) position gradient among mid words (lines >=8 words => >=6 mid)
lm=[s for s in seqs if len(s)>=6]
def grad(ss):
    pos=[];fl=[];ll=[];ln=[]
    for s in ss:
        n=len(s)
        for i,w in enumerate(s):
            pos.append(min(2,int(3*i/n))); fl.append(g[w][0]); ll.append(g[w][-1]); ln.append(glen[w])
    rel=[i/(len(s)-1) for s in ss for i in range(len(s))]
    return mi(pos,fl),mi(pos,ll),np.corrcoef(rel,ln)[0,1]
o=grad(lm); nl=np.array([grad([[s[i] for i in rng.permutation(len(s))] for s in lm]) for _ in range(200)])
for i,nm in enumerate(['MI(tercile,first glyph)','MI(tercile,last glyph)','corr(relpos,len)']): summ('(ii) mid-only '+nm,o[i],nl[:,i])
pos=[];fl=[]
for s in lm:
    for i,w in enumerate(s): pos.append(min(2,int(3*i/len(s)))); fl.append(g[w][0])
t=pd.crosstab(pd.Series(fl),pd.Series(pos),normalize='columns'); print(t[t.max(axis=1)>0.03].round(3))
# (iii) p/f as first-line variants of k/t
dd=load(); dd=dd[dd.clean]
fl_=dd[(dd.line_in_par==1)&(dd.word_index>0)]; rest=dd[dd.line_in_par>1]
vocab=set(rest.word)
def sub_rate(words,src,dst):
    hit=n=0
    for w in words:
        gl=g.get(w) or w
        gl=dd_g[w]
        if src in gl and gl.count(src)==1:
            n+=1; hit+= ''.join(dst if x==src else x for x in gl) in vocab
    return hit/max(n,1),n
dd_g=dict(zip(dd.word,dd.g))
for src in ['p','f']:
    for dst in ['k','t','d','ch','l','']:
        r,n=sub_rate(list(fl_.word),src,dst); print(f'(iii) first-line tokens {src}->{dst or "del"}: attested-in-rest {r:.3f} (n={n})')
r,n=sub_rate(list(fl_.word),'p','p'); print('(iii) first-line p-words themselves attested in rest',round(r,3),n)
for src,dst in [('k','t'),('t','k'),('k','p'),('t','p'),('k','d'),('t','d'),('k','ch'),('k','')]:
    r,n=sub_rate(list(rest[rest.word_index>0].word),src,dst); print(f'(iii) control rest tokens {src}->{dst or "del"}: {r:.3f} (n={n})')
