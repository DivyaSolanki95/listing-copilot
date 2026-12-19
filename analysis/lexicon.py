import re
LEX = {
 'colour': ['black','white','blue','sky blue','pink','red','green','golden','brown','orange','yellow','purple','maroon','rose gold','jet black','nude','grey','navy'],
 'material': ['cotton','rayon','georgette','satin','art silk','silk','crepe','cambric','poly','viscose','khadi','gold plated','silver plated','platinum plated','crystal','stone','ad studded','herbal','gel','denim','powder','liquid','cream','creamy','stick'],
 'style': ['printed','print','embroidered','floral','ajrakh','block','anarkali','straight','aline','a line','short','nehru','modi','jawahar','banarasi','banarsi','kanjivaram','kasavu','waistcoat','sleeveless','mandarin','v shape','slim fit','stackable','adjustable','butterfly','heart','peacock','glitter','matte','volumizing','lengthening','wide leg','skinny','bootcut','flared','boyfriend','high rise','mid rise','relaxed fit','regular fit','boxy fit','oversized','cropped','crew neck','round neck','henley neck','polo','typographic','graphic','striped','ribbed','washed','acid wash','stone wash','clean','lace','shimmer','sculpting','contour','baked','dewy','superdewy','buildable','highlighter','palette'],
 'occasion': ['wedding','festive','party','daily','office','casual','valentine','anniversary','birthday','gift','everyday','partywear','lounge','skiing','western wear'],
 'quantity_size': [r'pack of \d+', r'set of \d+', r'\d+ piece', r'\d+ ?ml', r'\d+(\.\d+)? ?g\b', 'free size', 'combo', r'\d+ pcs', 'plus', 'full length', 'kit', 'x2'],
 'claim': ['waterproof','smudge ?proof','long ?lasting','water proof', r'\d+ ?h(ou)?rs','sweat resistant','fadeproof','moisture control','lightweight'],
}
def attrs(text):
    t = ' ' + re.sub(r'[-_/+]', ' ', text.lower()) + ' '
    out = {}
    for k, ws in LEX.items():
        hits = sorted({m.group(0).strip() for w in ws for m in [re.search(r'(?<![a-z])' + w + r'(?![a-z])', t)] if m})
        if hits: out[k] = hits
    return out
count = lambda d: sum(len(v) for v in d.values())
