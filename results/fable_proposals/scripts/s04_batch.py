import sys; sys.path.insert(0,'out/scripts')
from lib import *
rng=np.random.default_rng(4)
d=load(); d=d[d.clean].reset_index(drop=True)
g=dict(zip(d.word,d.g)); glen={w:len(x) for w,x in g.items()}
# lines per page in order
L=[]
for lid,gg in d.groupby('lid',sort=False):
    L.append(dict(page=gg.page.iloc[0],par=gg.par_index.iloc[0],ln=gg.line_num.iloc[0],w=list(gg.word),full=gg.n_words_line.iloc[0]==len(gg),pstart=gg.par_start_line.iloc[0]))
bypage={}
for l in L: bypage.setdefault(l['page'],[]).append(l)
# ---- T4 line boundary: last word of line n -> first of line n+1 (same par, consecutive line_num)
trans=[]
for p,ls in bypage.items():
    for a,b in zip(ls[:-1],ls[1:]):
        if a['par']==b['par'] and b['ln']==a['ln']+1 and len(a['w'])>=2 and len(b['w'])>=2:
            trans.append((p,a['w'][-1],b['w'][0]))
print('T4 transitions',len(trans))
def t4(tr):
    A=[g[a][-1] for _,a,b in tr]; B=[g[b][0] for _,a,b in tr]
    return mi(A,B), np.mean([ned(a,b) for _,a,b in tr]), np.mean([a==b for _,a,b in tr]), np.mean([(g[a][-1]=='y')and(g[b][0]=='q') for _,a,b in tr])
obs=t4(trans)
def shuf(tr):
    bp={}
    for i,(p,a,b) in enumerate(tr): bp.setdefault(p,[]).append(i)
    out=list(tr)
    for p,ix in bp.items():
        perm=rng.permutation(ix)
        for i,j in zip(ix,perm): out[i]=(p,tr[i][1],tr[j][2])
    return out
null=np.array([t4(shuf(trans)) for _ in range(300)])
for i,nm in enumerate(['MI(lastglyph,firstglyph)','ned','rep','y->q rate']): summ('T4 '+nm,obs[i],null[:,i])
A=[g[a][-1] for _,a,b in trans]; B=[g[b][0] for _,a,b in trans]
from collections import Counter
print(' line-final last glyph',Counter(A).most_common(8)); print(' line-initial first glyph',Counter(B).most_common(8))
# ---- T3 vertical: best-match ned of each mid word to words in line at distance D above (same page), D=1..6
def best(w,line): return min(ned(w,x) for x in line)
def vert(order_fn=None):
    res={D:[] for D in range(1,7)}; same={D:[] for D in range(1,7)}
    for p,ls in bypage.items():
        ls2=ls if order_fn is None else order_fn(ls)
        for i in range(len(ls2)):
            cur=ls2[i]['w'][1:-1]
            if len(cur)<2: continue
            for D in range(1,7):
                if i-D<0: continue
                up=ls2[i-D]['w']
                if len(up)<4: continue
                res[D].append(np.mean([best(w,up) for w in cur]))
    return {D:np.mean(v) for D,v in res.items()}
obs=vert()
nul=[vert(lambda ls:[ls[i] for i in rng.permutation(len(ls))]) for _ in range(60)]
for D in range(1,7): summ(f'T3 best-match ned to line {D} above (page line-order perm)',obs[D],[n[D] for n in nul])
# positional alignment: ned between word index i (cur) and index i+off (line above), mid words only, D=1
def align(ls_by_page,D=1):
    res={o:[] for o in range(-3,4)}
    for p,ls in ls_by_page.items():
        for i in range(D,len(ls)):
            cur=ls[i]['w']; up=ls[i-D]['w']
            for a in range(1,len(cur)-1):
                for o in range(-3,4):
                    b=a+o
                    if 1<=b<len(up)-1: res[o].append(ned(cur[a],up[b]))
    return {o:np.mean(v) for o,v in res.items()}
obs=align(bypage)
nul=[align({p:[ls[i] for i in rng.permutation(len(ls))] for p,ls in bypage.items()}) for _ in range(60)]
for o in range(-3,4): summ(f'T3b aligned ned offset {o:+d} line above',obs[o],[n[o] for n in nul])
