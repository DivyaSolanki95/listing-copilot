import re, pandas as pd, json
import importlib.util as u, sys
spec=u.spec_from_file_location("audit","00_meesho_audit.py"); audit=u.module_from_spec(spec); spec.loader.exec_module(audit)
df, attrs = audit.df, audit.attrs  # reuse the audited real listings
# 40 realistic buyer queries the way Bharat users speak/type them (Hinglish, Hindi words, English), with the attributes they require.
Q = [
 ("black nehru jacket shaadi ke liye", "mens_ethnic_jackets", ["black","nehru","wedding"]),
 ("kaala modi jacket", "mens_ethnic_jackets", ["black","modi"]),
 ("brown jacket shaadi wala", "mens_ethnic_jackets", ["brown","wedding"]),
 ("sleeveless nehru jacket", "mens_ethnic_jackets", ["sleeveless","nehru"]),
 ("waistcoat for men party", "mens_ethnic_jackets", ["waistcoat"]),
 ("khadi waistcoat", "mens_ethnic_jackets", ["khadi","waistcoat"]),
 ("tyohar ke liye jacket", "mens_ethnic_jackets", ["festive"]),
 ("jawahar jacket", "mens_ethnic_jackets", ["jawahar"]),
 ("neeli saree", "sarees", ["blue"]),
 ("hari banarasi saree", "sarees", ["green","banarasi"]),
 ("art silk saree with blouse", "sarees", ["art silk"]),
 ("party wear georgette saree", "sarees", ["georgette","party"]),
 ("phoolon wali printed saree", "sarees", ["floral","printed"]),
 ("roz pehnne wali saree", "sarees", ["daily"]),
 ("golden saree", "sarees", ["golden"]),
 ("banarasi silk saree", "sarees", ["banarasi","silk"]),
 ("peacock design saree", "sarees", ["peacock"]),
 ("kanjivaram saree", "sarees", ["kanjivaram"]),
 ("anarkali kurti", "kurtis", ["anarkali"]),
 ("rayon anarkali kurti tyohar ke liye", "kurtis", ["rayon","anarkali","festive"]),
 ("safed kurti neeli kadhai", "kurtis", ["white","blue","embroidered"]),
 ("embroidered georgette kurti", "kurtis", ["embroidered","georgette"]),
 ("cotton printed kurti", "kurtis", ["cotton","printed"]),
 ("aasmani rang ki kurti", "kurtis", ["sky blue"]),
 ("ajrakh print kurti", "kurtis", ["ajrakh"]),
 ("short kurti", "kurtis", ["short"]),
 ("straight kurti", "kurtis", ["straight"]),
 ("orange kurti", "kurtis", ["orange"]),
 ("gold plated ring set", "rings", ["gold plated"]),
 ("adjustable ring", "rings", ["adjustable"]),
 ("couple ring gift", "rings", ["gift"]),
 ("dil wali ring", "rings", ["heart"]),
 ("titli wali ring", "rings", ["butterfly"]),
 ("rose gold ring", "rings", ["rose gold"]),
 ("silver plated rings combo", "rings", ["silver plated"]),
 ("waterproof kajal", "eye_makeup", ["waterproof"]),
 ("safed kajal", "eye_makeup", ["white"]),
 ("long lasting kajal", "eye_makeup", ["long lasting"]),
 ("golden eyeliner", "eye_makeup", ["golden"]),
 ("smudge proof kajal", "eye_makeup", ["smudge proof"]),
]
HINGLISH = {"kaala":"black","kali":"black","neeli":"blue","neela":"blue","hari":"green","hara":"green","safed":"white","laal":"red",
            "aasmani":"sky blue","shaadi":"wedding","tyohar":"festive","roz":"daily","phoolon":"floral","dil":"heart","titli":"butterfly",
            "kadhai":"embroidered","pehnne":"","wali":"","wala":"","ke":"","liye":"","rang":"","ki":""}
norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
def has(text, a):
    t = norm(text); a2 = norm(a)
    syn = {"banarasi": ["banarasi","banarsi"], "party": ["party","partywear"], "embroidered": ["embroidered","embroidery","embroidry"],
           "waterproof": ["waterproof","waterproof"], "smudgeproof": ["smudgeproof"], "longlasting": ["longlasting"], "daily": ["daily","everyday"]}
    return any(x in t for x in syn.get(a2, [a2]))
rows = []
for q, cat, need in Q:
    pool = df[df.category == cat]
    exists = pool[[all(has(st + ' ' + dt, a) for a in need) for st, dt in zip(pool.seller_text, pool.display_title)]]
    # what a buyer can match using ONLY the card title shown on Meesho's grid, raw query words (no translation)
    qwords = [w for w in re.findall(r'[a-z]+', q.lower()) if w not in ("for","with","ke","liye","wali","wala","ki","men","ring","rings","saree","kurti","jacket","kajal","eyeliner")]
    raw_hit = exists[[all(w in norm(dt) for w in qwords) for dt in exists.display_title]] if qwords else exists
    title_hit = exists[[all(has(dt, a) for a in need) for dt in exists.display_title]]
    hindi = any(w in HINGLISH and HINGLISH[w] for w in q.lower().split())
    rows.append({"query": q, "category": cat, "needs": ", ".join(need), "hinglish": hindi,
                 "matching_products": len(exists), "findable_from_card_title": len(title_hit), "raw_query_matches_card": len(raw_hit)})
r = pd.DataFrame(rows); r.to_csv("../data/buyer_search_test.csv", index=False)
v = r[r.matching_products > 0]
print("queries", len(r), "| with >=1 matching product (per seller text):", len(v))
print("products matching queries:", v.matching_products.sum(), "| visible on card title:", v.findable_from_card_title.sum(),
      f"({100*v.findable_from_card_title.sum()/v.matching_products.sum():.0f}%)")
print("queries where NO matching product shows the attribute on its card:", (v.findable_from_card_title == 0).sum(), f"/ {len(v)}")
print("hinglish queries", r.hinglish.sum(), "| raw hinglish words matching any card:", r[r.hinglish].raw_query_matches_card.sum())
print(r.groupby('category').agg(q=('query','size'),match=('matching_products','sum'),card=('findable_from_card_title','sum')).to_string())
print(r.to_string())
