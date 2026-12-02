import pandas as pd, numpy as np
from rapidfuzz.distance import Levenshtein
from functools import lru_cache
WS='/tmp/scratchpad/fable_ws/'
def load(par_only=True):
    d=pd.read_csv(WS+'exploration_words.tsv',sep='\t',keep_default_na=False)
    if par_only: d=d[d.locus_generic=='paragraph'].copy()
    d['g']=d.glyph.str.split(' ')
    d['g0']=d.g.str[0]; d['g1']=d.g.str[-1]
    d['len']=d.g.str.len()
    d['lid']=d.page+'|'+d.line_num.astype(str)
    d['pid']=d.page+'|'+d.par_index.astype(str)
    d['first']=d.word_index==0
    d['last']=d.word_index==d.n_words_line-1
    d['mid']=~d['first']&~d['last']
    return d.reset_index(drop=True)
@lru_cache(maxsize=None)
def ned(a,b):
    return Levenshtein.normalized_distance(a,b)
def z(obs,null):
    null=np.asarray(null,float); return (obs-null.mean())/(null.std(ddof=1)+1e-12)
def summ(name,obs,null):
    null=np.asarray(null,float)
    p=(np.sum(null>=obs)+1)/(len(null)+1); p2=(np.sum(null<=obs)+1)/(len(null)+1)
    print(f'{name}: obs={obs:.5f} null={null.mean():.5f}±{null.std(ddof=1):.5f} z={z(obs,null):+.2f} p_hi={p:.4f} p_lo={p2:.4f}')
def mi(a,b):
    from collections import Counter
    n=len(a); ca=Counter(a); cb=Counter(b); cab=Counter(zip(a,b))
    return sum(c/n*np.log2(c*n/(ca[x]*cb[y])) for (x,y),c in cab.items())
