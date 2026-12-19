import pandas as pd, re
from lexicon import attrs, count
m = pd.DataFrame([l.strip().split('|') for l in open('../data/meesho_raw.txt') if l.strip()], columns=['category','title','price','rating','url'])
m['platform'] = 'Meesho'; m['segment'] = m.category.map(lambda c: 'Branded' if c == 'eye_makeup' else 'Unbranded long-tail')
o = pd.DataFrame([l.strip().split('|') for l in open('../data/other_platforms_raw.txt') if l.strip()], columns=['platform','category','brand','title'])
o['platform'] = o.platform.map({'ajio': 'Ajio', 'nykaa': 'Nykaa'}); o['segment'] = 'Branded'
d = pd.concat([m[['platform','segment','category','title']], o[['platform','segment','category','title']]], ignore_index=True)
d['n_attrs'] = d.title.map(lambda t: count(attrs(t)))
d['zero_attrs'] = d.n_attrs == 0
d['title_words'] = d.title.str.split().map(len)
d.to_csv('../data/cross_platform_titles.csv', index=False)
s = d.groupby(['platform','segment']).agg(listings=('title','size'), avg_attrs=('n_attrs','mean'), zero_detail=('zero_attrs','mean'), avg_words=('title_words','mean')).round(2)
print(s.to_string())
print('\nby category'); print(d.groupby(['platform','category']).agg(n=('title','size'), avg_attrs=('n_attrs','mean'), zero=('zero_attrs','mean')).round(2).to_string())
