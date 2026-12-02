import pandas as pd
d=pd.read_csv('exploration_words.tsv',sep='\t',keep_default_na=False)
print(d.shape); print(d.dtypes)
for c in ['section','currier','hand','locus_type','locus_generic','sep_before','clean','quire']:
    print(c, d[c].value_counts().to_dict())
print(d.groupby('page').size().describe())
print(d[d.page=='f103r'].head(60).to_string())
p=d[(d.locus_generic=='paragraph')]
print(p.groupby(['page','par_index']).size().describe())
print(p.groupby('section').apply(lambda x: x.groupby(['page','par_index']).ngroups))
print(p.word.value_counts().head(40))
