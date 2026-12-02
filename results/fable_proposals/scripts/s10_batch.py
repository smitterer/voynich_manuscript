import sys; sys.path.insert(0,'out/scripts')
from lib import *
from collections import Counter
rng=np.random.default_rng(10)
d=load(); d=d[d.clean].reset_index(drop=True)
g=dict(zip(d.word,d.g)); glen={w:len(x) for w,x in g.items()}
# (E) vertical alignment: offset 0 vs upper-line order permuted (mid words), adjacent lines in same paragraph
pairs=[]
for pid,gg in d.groupby('pid',sort=False):
    ls=[list(x.word) for _,x in gg.groupby('line_num',sort=True)]
    for a,b in zip(ls[:-1],ls[1:]):
        if len(a)>=6 and len(b)>=6: pairs.append((a[1:-1],b[1:-1]))
def al(pairs,perm=False):
    v=[]
    for up,cur in pairs:
        u=[up[i] for i in rng.permutation(len(up))] if perm else up
        for i in range(min(len(u),len(cur))): v.append(ned(u[i],cur[i]))
    return np.mean(v)
o=al(pairs); nul=[al(pairs,True) for _ in range(300)]; summ('(E) aligned ned (same word index, line above) vs upper-line order perm',o,nul)
def al_right(pairs,perm=False):
    v=[]
    for up,cur in pairs:
        u=[up[i] for i in rng.permutation(len(up))] if perm else up
        for i in range(1,min(len(u),len(cur))+1): v.append(ned(u[-i],cur[-i]))
    return np.mean(v)
o=al_right(pairs); nul=[al_right(pairs,True) for _ in range(300)]; summ('(E) right-aligned ned vs perm',o,nul)
# (F) line-final m vs gap to margin (non-last lines of paragraphs with >=4 lines)
rows=[]
for pid,gg in d.groupby('pid',sort=False):
    ls=[x for _,x in gg.groupby('line_num',sort=True)]
    if len(ls)<4: continue
    widths=[sum(len(w) for w in l.word)+len(l)-1 for l in ls]; W=max(widths)
    for k,l in enumerate(ls[:-1]):
        if k==0: continue
        lw=l.word.iloc[-1]
        rows.append((l.page.iloc[0],W-widths[k],g[lw][-1]=='m',g[lw][-1]=='y',glen[lw],len(l),np.mean([g[w][0]=='q' for w in l.word])))
r=pd.DataFrame(rows,columns=['page','gap','m','y','ll','nw','q'])
r['gapc']=pd.cut(r.gap,[-1,1,3,6,10,100]); print(r.groupby('gapc',observed=True)[['m','y','ll','nw']].agg(['mean','size']).round(3))
def st(x): return np.corrcoef(x.gap,x.m)[0,1]
o=st(r); nul=[]
for _ in range(500):
    x=r.copy(); x['m']=x.groupby('page').m.transform(lambda s:s.values[rng.permutation(len(s))]); nul.append(st(x))
summ('(F) corr(gap to margin, line ends in m) perm within page',o,nul)
# (H) lag-2 first glyph: per-glyph lift, mid words, excluding identical words
A=[];B=[];A1=[];B1=[]
for lid,gg in d.groupby('lid',sort=False):
    w=list(gg.word)[1:-1]
    for i in range(len(w)-2):
        if w[i]!=w[i+2]: A.append(g[w[i]][0]); B.append(g[w[i+2]][0])
    for i in range(len(w)-1):
        if w[i]!=w[i+1]: A1.append(g[w[i]][0]); B1.append(g[w[i+1]][0])
def lift(A,B):
    n=len(A); ca=Counter(A); cb=Counter(B); cab=Counter(zip(A,B))
    return {x:(cab[(x,x)], round(ca[x]*cb[x]/n,1), round(cab[(x,x)]/(ca[x]*cb[x]/n),2)) for x in ['q','o','ch','sh','d','k','t','a','l','y','s','aiin'] if ca[x]*cb[x]/n>5}
print('(H) lag2 same-first-glyph obs/exp/lift',lift(A,B)); print('(H) lag1 same-first-glyph obs/exp/lift',lift(A1,B1))
print('(H) global MI first-first lag1 %.4f lag2 %.4f lag3 n/a; last-last lag1 %.4f'%(mi(A1,B1),mi(A,B),0))
