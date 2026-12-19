import re, pandas as pd, numpy as np, json
rows=[l.strip().split('|') for l in open('../data/meesho_raw.txt') if l.strip()]
df=pd.DataFrame(rows,columns=['category','display_title','price','rating','url'])
df['price']=df.price.astype(int); df['rating']=df.rating.astype(float)
df['seller_text']=df.url.str.extract(r'meesho\.com/(.+?)/p/')[0].str.replace('-',' ')
LEX={
 'colour':['black','white','blue','sky blue','pink','red','green','golden','brown','orange','yellow','purple','maroon','rose gold','jet black','nude'],
 'material':['cotton','rayon','georgette','satin','art silk','silk','crepe','cambric','poly','viscose','khadi','gold plated','silver plated','platinum plated','crystal','stone','ad studded','herbal','gel'],
 'style':['printed','embroidered','floral','ajrakh','block','anarkali','straight','aline','a line','short','nehru','modi','jawahar','banarasi','banarsi','kanjivaram','kasavu','waistcoat','sleeveless','mandarin','v shape','slim fit','stackable','adjustable','butterfly','heart','peacock','liquid','retractable','glitter','matte','volumizing','lengthening'],
 'occasion':['wedding','festive','party','daily','office','casual','valentine','anniversary','birthday','gift','everyday','partywear'],
 'quantity_size':[r'pack of \d+',r'set of \d+',r'\d+ piece',r'\d+ ?ml',r'\d+(\.\d+)? ?g\b','free size','combo',r'\d+ pcs','12 rings'],
 'claim':['waterproof','smudge ?proof','long ?lasting','water proof',r'\d+ ?h(ou)?rs','sweat resistant','fadeproof'],
}
def attrs(text):
    t=' '+text.lower().replace('-',' ')+' '; out={}
    for k,ws in LEX.items():
        hits=sorted({m.group(0).strip() for w in ws for m in [re.search(r'(?<![a-z])'+w+r'(?![a-z])',t)] if m})
        if hits: out[k]=hits
    return out
FLUFF=set('''trendy refined petite superior fashionable fabulous voguish attractive ensemble graceful sensational alluring modern classy comfy ethnic classic unique stylish elegant designer fancy sizzling shimmering chunky allure twinkling glittering elite charming bejeweled premium collection new sparkling infinite intense proffesional others drishya'''.split())
NAMES=set('banita myra alisha chitrarekha adrika kashvi charvi abhisarika aagyeyi jivika aishani'.split())
CATN=set('women men kurtis sarees saree jackets rings eyeliners kajal mascara eyebrow pencil colors tops tunics'.split())
def templated(title):
    toks=re.findall(r'[a-z]+',title.lower()); info=[w for w in toks if w not in FLUFF|NAMES|CATN]
    return len(info)==0 or (len(info)<=2 and all(w in ('georgette','rayon','satin','cotton','cambric') for w in info))
MISSPELL=['cottan','fingur','fingar','desinger','embroidry','balck','blak','tuxdeo','causul','singal','enterprice','kaeida','pics','womencottan','cot','sadi','proffesional','browsbased','waterprooflong','anarkalikurtis','womengirls','curlerpack']
def misspellings(t):
    toks=re.findall(r'[a-z]+',t.lower()); return [w for w in toks if w in MISSPELL]
def repetition(t):
    toks=[w for w in re.findall(r'[a-z]+',t.lower()) if len(w)>2]
    return 1-len(set(toks))/len(toks) if toks else 0
df['title_attrs']=df.display_title.map(attrs); df['seller_attrs']=df.seller_text.map(attrs)
df['title_attr_count']=df.title_attrs.map(lambda d:sum(len(v) for v in d.values()))
df['seller_attr_count']=df.seller_attrs.map(lambda d:sum(len(v) for v in d.values()))
df['attrs_lost']=[sorted({w for k,v in s.items() for w in v}-{w for k,v in t.items() for w in v}) for s,t in zip(df.seller_attrs,df.title_attrs)]
df['n_lost']=df.attrs_lost.map(len)
df['is_templated']=df.display_title.map(templated)
df['typos']=df.seller_text.map(misspellings); df['has_typo']=df.typos.map(bool)
df['seller_len']=df.seller_text.str.len(); df['repetition']=df.seller_text.map(repetition)
df['stuffed']=(df.seller_len>120)&(df.repetition>0.25)
df['title_has_colour']=df.title_attrs.map(lambda d:'colour' in d)
df['seller_has_colour']=df.seller_attrs.map(lambda d:'colour' in d)
df['title_has_occasion']=df.title_attrs.map(lambda d:'occasion' in d)
df['seller_has_occasion']=df.seller_attrs.map(lambda d:'occasion' in d)
df.to_csv('../data/meesho_listings_audit.csv',index=False)
print(len(df),'listings')
g=df.groupby('category').agg(n=('url','size'),templated=('is_templated','mean'),title_attrs=('title_attr_count','mean'),seller_attrs=('seller_attr_count','mean'),lost=('n_lost','mean'),typo=('has_typo','mean'),stuffed=('stuffed','mean'))
print(g.round(2))
print('overall templated',df.is_templated.mean().round(3),'title attrs',df.title_attr_count.mean().round(2),'seller attrs',df.seller_attr_count.mean().round(2))
print('lost>=1',(df.n_lost>=1).mean().round(3),'typo',df.has_typo.mean().round(3),'stuffed',df.stuffed.mean().round(3))
print('colour in seller but not title',(df.seller_has_colour&~df.title_has_colour).mean().round(3),'occasion in seller not title',(df.seller_has_occasion&~df.title_has_occasion).mean().round(3))
print('dup display titles', df.display_title.duplicated(keep=False).mean().round(3))


