import sys; sys.path.insert(0,'out/scripts')
from lib import *
rng=np.random.default_rng(11)
d=load(); d=d[d.clean].reset_index(drop=True)
g=dict(zip(d.word,d.g)); glen={w:len(x) for w,x in g.items()}
# --- wrap calibration: re-wrap Rezepte paragraphs greedily with noisy true widths, measure with char proxy
def measure(parlines):
    rows=[]
    for page,ls in parlines:
        if len(ls)<4: continue
        widths=[sum(len(w) for w in l)+len(l)-1 for l in ls]; W=max(widths[:-1])
        for a in range(len(ls)-2): rows.append((page,W-widths[a],len(ls[a+1][0])))
    r=pd.DataFrame(rows,columns=['page','gap','nxt'])
    o=np.mean(r.nxt+1>r.gap); nul=[]
    for _ in range(200):
        x=r.groupby('page').nxt.transform(lambda s:s.values[rng.permutation(len(s))]); nul.append(np.mean(x+1>r.gap))
    return o,np.mean(nul),np.std(nul),len(r),np.corrcoef(r.gap,r.nxt)[0,1]
for sec in ['Rezepte','Balneo']:
    sub=d[d.section==sec]
    real=[(gg.page.iloc[0],[list(x.word) for _,x in gg.groupby('line_num',sort=True)]) for _,gg in sub.groupby('pid',sort=False)]
    print(sec,'observed: frac %.3f null %.3f±%.3f n=%d corr %.3f'%measure(real))
    for noise in (0,0.1,0.2,0.3):
        sim=[]
        for page,ls in real:
            if len(ls)<4: continue
            W=max(sum(len(w) for w in l)+len(l)-1 for l in ls); words=[w for l in ls for w in l]
            out=[[]];cur=0
            for w in words:
                tw=len(w)*(1+rng.normal(0,noise))+1
                if cur+tw>W+1 and out[-1]: out.append([]);cur=0
                out[-1].append(w);cur+=tw
            sim.append((page,out))
        print('   re-wrapped, width noise',noise,': frac %.3f null %.3f±%.3f n=%d corr %.3f'%measure(sim))
# --- project-style Δed on ALL adjacent pairs within line (incl. edges) with page × length × position-class null
L=[(gg.page.iloc[0],list(gg.word)) for _,gg in d.groupby('lid',sort=False) if len(gg)>=2]
def ded(seqs): return np.mean([ned(s[i],s[i+1]) for s in seqs for i in range(len(s)-1)])
def shuf(L,use_len):
    b={}
    for li,(p,s) in enumerate(L):
        for i,w in enumerate(s):
            cls=0 if i==0 else (2 if i==len(s)-1 else 1)
            b.setdefault((p,cls)+((glen[w],) if use_len else ()),[]).append((li,i))
    out=[list(s) for _,s in L]
    for items in b.values():
        ws=[L[li][1][i] for li,i in items]; perm=rng.permutation(len(ws))
        for (li,i),j in zip(items,perm): out[li][i]=ws[j]
    return out
o=ded([s for _,s in L])
summ('Δed all within-line adjacent pairs, page×posclass null',o,[ded(shuf(L,False)) for _ in range(100)])
summ('Δed all within-line adjacent pairs, page×posclass×len null',o,[ded(shuf(L,True)) for _ in range(100)])
# sandhi conditional at boundary vs within line
dd=d.copy()
