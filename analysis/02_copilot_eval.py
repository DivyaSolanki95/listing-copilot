"""Listing Copilot evaluation on 40 real Meesho listings.
Rewrites follow the tool's rules: use only facts in the seller's own text or Meesho's own catalog data; flag conflicts instead of guessing.
Scored with the same attribute dictionary as the audit; an automatic check looks for any attribute not present in the source text."""
import pandas as pd, re
from lexicon import attrs, count
m = pd.DataFrame([l.strip().split('|') for l in open('../data/meesho_raw.txt') if l.strip()], columns=['category','display_title','price','rating','url'])
m['seller_text'] = m.url.str.extract(r'meesho\.com/(.+?)/p/')[0].str.replace('-', ' ')
R = {  # index: (Listing Copilot title, flag raised for the seller)
 # --- batch 1
 2:  ("White Embroidered Short Kurti with Blue Thread Work", "Fabric conflict: seller text says both rayon and cotton"),
 7:  ("Sky Blue Printed Georgette Kurti for Women", ""),
 17: ("Embroidered Georgette Straight Kurti for Women", ""),
 19: ("Hand Block Printed Rayon Anarkali Kurti - Festive & Casual Wear", "Unverifiable claims removed: 'best selling', 'original brand'"),
 24: ("Floral Printed Art Silk Saree for Women", ""),
 25: ("Poly Georgette Hot-Fix Partywear Saree with Unstitched Blouse", ""),
 38: ("Green Kanjivaram-Style Silk Saree", "Weave conflict: seller text says both Kanjivaram and Banarasi"),
 39: ("Blue Art Silk Saree with Blouse Piece", ""),
 42: ("Brown Sleeveless Nehru Jacket for Wedding & Festive Wear", ""),
 47: ("Black 3-Pocket Nehru Jacket for Men - Wedding & Festive", ""),
 51: ("Poly Viscose V-Shape Tuxedo Waistcoat for Men", ""),
 57: ("Sleeveless Nehru Modi Jacket with Mandarin Collar for Men", ""),
 59: ("Gold Plated White Crystal Heart Ring Set - 8 Piece", ""),
 66: ("Rose Gold Plated White Crystal Heart Ring Set - 6 Piece", ""),
 73: ("Gold Plated Pink Stone Butterfly Stackable Rings - Set of 8", ""),
 76: ("Adjustable Heart Couple Rings - Anniversary & Valentine Gift", "Metal unclear: 'silver' may mean colour or metal"),
 80: ("4-in-1 Makeup Combo: Red Matte Lipstick, Waterproof Eyeliner, Mascara, Black Eyebrow Pencil", "Category mismatch: listed as Mascara, product is a 4-item combo"),
 81: ("Black Microblading Eyebrow Pen - 4-Fork Tip, Waterproof, Sweat Resistant", ""),
 83: ("Golden Waterproof Eyeliner - Pack of 1", ""),
 85: ("White Kajal - Waterproof, 24 Hrs Long Lasting", ""),
 # --- batch 2
 0:  ("Embroidered Georgette Straight Kurti for Women", ""),
 4:  ("Ajrakh Printed Cotton Cambric Kurti for Women", ""),
 9:  ("Gold Printed Rayon Straight Kurti for Women", ""),
 11: ("Printed Rayon Short Kurti for Women", "Fabric conflict: seller text says rayon, cotton and 'pure cotton'; keyword stuffing removed"),
 14: ("Crepe A-Line Straight-Cut Kurti for Women", ""),
 21: ("Printed Art Silk Designer Saree with Blouse Piece", ""),
 27: ("Solid Georgette Daily Wear Saree", ""),
 29: ("Poly Georgette Hot-Fix Partywear Saree with Unstitched Blouse", ""),
 31: ("Golden Designer Saree with Diamond Lace Border", ""),
 33: ("Banarasi Silk Saree with Blouse Piece", "Confirm fabric: pure silk vs art silk"),
 44: ("Modi Jacket for Men", "Typo fixed: 'modi cot'"),
 48: ("Jawahar Cut Ethnic Jacket for Men", ""),
 49: ("Slim Fit Waistcoat for Men", ""),
 56: ("Khadi-Style Waistcoat for Men", "Confirm fabric: 'khadi styles' may describe the look, not khadi fabric"),
 58: ("Gold Daily Wear Finger Ring Combo for Women - Pack of 6", ""),
 60: ("Gold Plated Adjustable Free Size Rings - Combo of 4", "Misleading claim risk: 'diamond ring' should say imitation/AD if not real diamond"),
 62: ("Gold Plated AD Studded Floral Rings for Women", ""),
 63: ("Silver Plated Ring Set for Women - 15 Piece", ""),
 68: ("Platinum Plated Crystal Adjustable Couple Ring - Gift", ""),
 71: ("Party Wear Ring Combo for Women - Pack of 12", ""),
}
rw = m.loc[list(R)].copy()
rw['copilot_title'] = [R[i][0] for i in rw.index]; rw['flag'] = [R[i][1] for i in rw.index]
setof = lambda d: {w for v in d.values() for w in v}
rw['before'] = rw.display_title.map(lambda t: count(attrs(t)))
rw['after'] = rw.copilot_title.map(lambda t: count(attrs(t)))
rw['seller_set'] = rw.seller_text.map(lambda t: setof(attrs(t)))
rw['before_set'] = rw.display_title.map(lambda t: setof(attrs(t)))
rw['after_set'] = rw.copilot_title.map(lambda t: setof(attrs(t)))
norm = lambda x: re.sub(r'[^a-z0-9]', '', x.lower())
STEM = {'embroidered': 'embroider', 'print': 'print', 'aline': 'aline', 'a line': 'aline'}
def in_source(a, src):
    a2 = STEM.get(a, norm(a)); return a2 in norm(src)
rw['invented'] = [sorted(a for a in s if not in_source(a, st + ' ' + dt)) for s, st, dt in zip(rw.after_set, rw.seller_text, rw.display_title)]
rw['has_colour_before'] = rw.display_title.map(lambda t: 'colour' in attrs(t)); rw['has_colour_after'] = rw.copilot_title.map(lambda t: 'colour' in attrs(t))
tot = sum(len(s) for s in rw.seller_set)
surf_b = sum(len(b & s) for b, s in zip(rw.before_set, rw.seller_set)) / tot
surf_a = sum(len(a & s) for a, s in zip(rw.after_set, rw.seller_set)) / tot
out = rw[['category','display_title','seller_text','copilot_title','flag','before','after','invented','url']]
out.to_csv('../data/copilot_eval_40.csv', index=False)
print(f"n={len(rw)} | details per title: {rw.before.mean():.2f} -> {rw.after.mean():.2f}")
print(f"seller-written details surfaced: {surf_b:.0%} -> {surf_a:.0%}")
print(f"titles naming colour: {rw.has_colour_before.sum()} -> {rw.has_colour_after.sum()}")
print(f"flags raised: {(rw.flag!='').sum()} | invented attributes: {sum(len(x) for x in rw.invented)} {[x for x in rw.invented if x]}")
print(f"max title length: {rw.copilot_title.str.len().max()} chars | median {rw.copilot_title.str.len().median():.0f}")
print(rw.groupby('category').agg(n=('url','size'), before=('before','mean'), after=('after','mean')).round(2).to_string())
