#!/usr/bin/env python3
"""Extraction du cahier .docx vers data/cahier.json + images compressees.
Role : etape 1 de la chaine de build. Lit le docx, recupere le texte des zones de texte (schemas),
lance pandoc, decoupe le HTML en parties / categories / fiches, normalise les libelles,
compresse les images. Appele par : build.sh. Utilise : lxml, bs4, PIL, pandoc."""
import sys, os, re, json, shutil, zipfile, subprocess, unicodedata, html
from lxml import etree
from bs4 import BeautifulSoup, NavigableString
from PIL import Image

SRC, OUT = sys.argv[1], sys.argv[2]
WORK = os.path.join(OUT, '_work')
os.makedirs(WORK, exist_ok=True)

W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
MC = 'http://schemas.openxmlformats.org/markup-compatibility/2006'
XML = 'http://www.w3.org/XML/1998/namespace'
q = lambda t: '{%s}%s' % (W, t)


def para_text(p):
    """Texte d'un paragraphe Word (runs concatenes, tab/br geres)."""
    out = []
    for el in p.iter():
        if el.tag == q('t'):
            out.append(el.text or '')
        elif el.tag == q('tab'):
            out.append(' ')
        elif el.tag == q('br'):
            out.append(' ')
    return ''.join(out)


def clean(s):
    s = s.replace('\u00a0', ' ')
    s = re.sub(r'\s+', ' ', s).strip()
    s = re.sub(r'\s+([,.;:)\]])', r'\1', s) if False else s
    s = re.sub(r'\(\s+', '(', s)
    s = re.sub(r'\s+\)', ')', s)
    s = re.sub(r'\s+,', ',', s)
    s = re.sub(r'\s+\.', '.', s)
    s = re.sub(r'\s*:\s*', ' : ', s)
    s = re.sub(r'(\d)\s+(ème|ère|e)\b', r'\1\2', s)
    return s.strip()


# 1) docx -> docx avec marqueurs de zones de texte
zin = zipfile.ZipFile(SRC)
tree = etree.fromstring(zin.read('word/document.xml'))
n_box = 0
for ac in list(tree.iter('{%s}AlternateContent' % MC)):
    choice = ac.find('{%s}Choice' % MC)
    if choice is None:
        continue
    # zones de texte non imbriquees
    boxes = []
    for tb in choice.iter(q('txbxContent')):
        anc = tb.getparent()
        nested = False
        while anc is not None and anc is not choice:
            if anc.tag == q('txbxContent'):
                nested = True
                break
            anc = anc.getparent()
        if not nested:
            boxes.append(tb)
    texts = []
    for tb in boxes:
        ps = [clean(para_text(p)) for p in tb.iter(q('p'))]
        ps = [x for x in ps if x]
        t = ' \u00a6 '.join(ps)
        if t and t != 'Retour sommaire':
            texts.append(t)
    if not texts:
        continue
    run = ac
    while run is not None and run.tag != q('r'):
        run = run.getparent()
    if run is None:
        continue
    para = run.getparent()
    idx = list(para).index(run)
    for t in texts:
        r = etree.Element(q('r'))
        te = etree.SubElement(r, q('t'))
        te.set('{%s}space' % XML, 'preserve')
        te.text = '\u27e6' + t + '\u27e7'
        para.insert(idx, r)
        idx += 1
        n_box += 1
print('zones de texte injectees :', n_box)

tmp_docx = os.path.join(WORK, 'marked.docx')
with zipfile.ZipFile(tmp_docx, 'w', zipfile.ZIP_DEFLATED) as zo:
    for it in zin.infolist():
        data = zin.read(it.filename)
        if it.filename == 'word/document.xml':
            data = etree.tostring(tree, xml_declaration=True, encoding='UTF-8', standalone=True)
        zo.writestr(it, data)

# 2) pandoc
media_dir = os.path.join(WORK, 'media')
shutil.rmtree(media_dir, ignore_errors=True)
full_html = os.path.join(WORK, 'full.html')
subprocess.run(['pandoc', tmp_docx, '-t', 'html', '--extract-media=' + media_dir, '--wrap=none', '-o', full_html], check=True, cwd=WORK)
soup = BeautifulSoup(open(full_html, encoding='utf8').read(), 'lxml')
body = soup.body

# 3) zones de texte -> blocs schema
def box_to_html(txt):
    parts = [html.escape(x.strip()) for x in txt.split('\u00a6') if x.strip()]
    return '<li>' + '<br>'.join(parts) + '</li>'

for p in list(body.find_all('p')):
    s = p.decode_contents()
    if '\u27e6' not in s:
        continue
    boxes = re.findall('\u27e6(.*?)\u27e7', s, flags=re.S)
    rest = re.sub('\u27e6.*?\u27e7', '', s, flags=re.S)
    rest_txt = BeautifulSoup(rest, 'lxml').get_text().strip()
    items = ''.join(box_to_html(BeautifulSoup(b, 'lxml').get_text()) for b in boxes)
    block = BeautifulSoup('<div class="schema"><div class="schema-t">Éléments du schéma</div><ul>%s</ul></div>' % items, 'lxml').div
    if rest_txt or p.find('img'):
        # paragraphe mixte : on garde le reste puis on ajoute le bloc apres
        for node in list(p.contents):
            if isinstance(node, NavigableString) and '\u27e6' in node:
                node.replace_with(re.sub('\u27e6.*?\u27e7', '', str(node), flags=re.S))
        p.insert_after(block)
    else:
        p.replace_with(block)

# fusion des blocs schema consecutifs
def is_schema(x):
    return x is not None and getattr(x, 'name', None) == 'div' and 'schema' in (x.get('class') or [])
for d in list(body.find_all('div', class_='schema')):
    if d.parent is None:
        continue
    nxt = d.find_next_sibling()
    while is_schema(nxt):
        for li in list(nxt.find_all('li')):
            d.ul.append(li)
        n2 = nxt.find_next_sibling()
        nxt.decompose()
        nxt = n2

for d in body.find_all('div', class_='schema'):
    seen_li = set()
    for li in list(d.find_all('li')):
        k = li.decode_contents()
        if k in seen_li:
            li.decompose()
        else:
            seen_li.add(k)

# 4) liens "Retour sommaire", nettoyage
for a in body.find_all('a'):
    if 'Retour sommaire' in a.get_text():
        a.decompose()
for p in body.find_all('p'):
    if not p.get_text(strip=True) and not p.find('img'):
        p.decompose()
for li in body.find_all('li'):
    if not li.get_text(strip=True) and not li.find('img'):
        li.decompose()
for t in body.find_all(['strong', 'em', 'span']):
    if not t.get_text(strip=True) and not t.find('img'):
        t.decompose()
for sc in body.find_all('span', class_='smallcaps'):
    sc['class'] = ['sc']

# 5) decoupage
def slug(s):
    s = unicodedata.normalize('NFD', s)
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')

def text_of(el):
    return re.sub(r'\s+', ' ', el.get_text()).strip()

nodes = [n for n in body.children if getattr(n, 'name', None)]
front, sections = [], []
cur = None
started = False
for n in nodes:
    if n.name == 'h1':
        t = text_of(n)
        if t.lower().startswith('table des mati'):
            started = 'toc'
            continue
        if started == 'toc' and t:
            started = True
        if started is True:
            cur = {'level': 1, 'title': t, 'nodes': []}
            sections.append(cur)
            continue
    if started is True:
        if cur is not None:
            cur['nodes'].append(n)
    elif started is False:
        front.append(n)
    # started == 'toc' : on saute le sommaire

# parties
PART_TITLES = {'Matériel AR': 'materiel', 'Fiches techniques': 'technique', 'Fiches thérapeutiques': 'therapeutique'}
parts = []
cat_titles_seen = []
part = {'id': 'protocoles', 'title': 'Protocoles infirmiers', 'kind': 'protocole', 'categories': []}
parts.append(part)
for s in sections:
    t = s['title']
    if t == 'Protocoles infirmiers':
        continue
    if t in PART_TITLES:
        part = {'id': PART_TITLES[t], 'title': t, 'kind': PART_TITLES[t], 'categories': []}
        parts.append(part)
        cat = {'id': slug(t), 'title': t, 'fiches': []}
        part['categories'].append(cat)
        # contenu d'introduction + h2
        cur_f = None
        intro = []
        for n in s['nodes']:
            if n.name == 'h2':
                ft = text_of(n)
                cur_f = {'id': slug(ft) or 'fiche', 'title': ft, 'nodes': []}
                cat['fiches'].append(cur_f)
            elif cur_f is None:
                intro.append(n)
            else:
                cur_f['nodes'].append(n)
        cat['intro'] = intro
        continue
    cat = {'id': slug(t), 'title': t, 'fiches': []}
    part['categories'].append(cat)
    cur_f = None
    intro = []
    for n in s['nodes']:
        if n.name == 'h2':
            ft = text_of(n)
            cur_f = {'id': slug(ft), 'title': ft, 'nodes': []}
            cat['fiches'].append(cur_f)
        elif cur_f is None:
            intro.append(n)
        else:
            cur_f['nodes'].append(n)
    cat['intro'] = intro

def nodes_html(ns):
    return ''.join(str(n) for n in ns)

# 6) libelles medicaments : champs
FIELD_LABELS = [
    ('presentation', r'Présentations?'),
    ('classe', r'Classe pharmaceutique'),
    ('indication', r'Indication\(s\)s?|Indications?'),
    ('posologie', r'Posologie et Préparation|Posologies? et Préparations?'),
    ('delai', r'Délai d’action|Délai d\'action|Délai et durée d’action'),
    ('duree', r'Durée d’action|Durée d\'action'),
    ('surveillance', r'Surveillance'),
    ('contre', r'Contre-Indication\(s\)s?|Contre-indications?'),
    ('effets', r'Effets'),
    ('metabolisme', r'Métabolisme'),
    ('interactions', r'Interactions médicamenteuses'),
    ('indesirables', r'Effets indésirables et/ou secondaires|Effets secondaires et/ou indésirables'),
]
LABEL_NORM = {
    'presentation': 'Présentation', 'classe': 'Classe pharmaceutique', 'indication': 'Indication(s)',
    'posologie': 'Posologie et Préparation', 'delai': 'Délai d’action', 'duree': 'Durée d’action',
    'surveillance': 'Surveillance', 'contre': 'Contre-indication(s)', 'effets': 'Effets',
    'metabolisme': 'Métabolisme', 'interactions': 'Interactions médicamenteuses',
    'indesirables': 'Effets indésirables et/ou secondaires'}
LABEL_RE = re.compile(r'^\s*(' + '|'.join('(?P<%s>%s)' % (k, v) for k, v in FIELD_LABELS) + r')\s*:\s*', re.I)

def parse_drug(ns):
    """Retourne (html_normalise, champs) : champs = {cle: texte brut}. Les libelles deviennent des <span class=lab>."""
    fields = {}
    key = None
    out = []
    for n in ns:
        if n.name in ('p', 'blockquote', 'ul', 'ol'):
            first = n if n.name == 'p' else n.find('p')
            txt = text_of(first) if first is not None else ''
            m = LABEL_RE.match(txt) if (n.name == 'p') else None
            if m:
                k = [g for g in m.groupdict() if m.group(g) is not None][0]
                key = k
                fields.setdefault(k, [])
                rest = txt[m.end():]
                if rest:
                    fields[k].append(rest)
                # remplace le libelle dans le html
                inner = n.decode_contents()
                lab_alt = '|'.join(v for _, v in FIELD_LABELS)
                inner2 = re.sub(r'^(\s*(?:<[^>]+>)*\s*)(?:' + lab_alt + r')(\s*(?:</[^>]+>)*\s*:\s*(?:</[^>]+>)*\s*)',
                                lambda mm: mm.group(1) + '<span class="lab">' + LABEL_NORM[k] + '</span> : ', inner, count=1, flags=re.I)
                n2 = BeautifulSoup('<p class="f f-%s">%s</p>' % (k, inner2), 'lxml').p
                out.append(str(n2))
                continue
            if key and txt:
                fields[key].append(txt)
        out.append(str(n))
    return ''.join(out), {k: ' ; '.join(v) for k, v in fields.items()}

fiches = []
categories = []
order = 0
for pt in parts:
    for cat in pt['categories']:
        cid = cat['id']
        cat_rec = {'id': cid, 'part': pt['id'], 'title': cat['title']}
        categories.append(cat_rec)
        if cat.get('intro') and text_of(BeautifulSoup(nodes_html(cat['intro']), 'lxml')) and cat['title'] not in PART_TITLES:
            order += 1
            fiches.append({'id': 'cat-' + cid, 'part': pt['id'], 'category': cid, 'title': cat['title'], 'kind': pt['kind'], 'level': 1,
                           'html': nodes_html(cat['intro']), 'order': order})
        elif cat.get('intro') and cat['title'] in PART_TITLES and text_of(BeautifulSoup(nodes_html(cat['intro']), 'lxml')):
            order += 1
            fiches.append({'id': 'intro-' + cid, 'part': pt['id'], 'category': cid, 'title': 'Introduction : ' + cat['title'], 'kind': 'intro', 'level': 1,
                           'html': nodes_html(cat['intro']), 'order': order})
        for f in cat['fiches']:
            if not f['title'] and not text_of(BeautifulSoup(nodes_html(f['nodes']), 'lxml')):
                continue
            order += 1
            rec = {'id': f['id'] or ('fiche-%d' % order), 'part': pt['id'], 'category': cid, 'title': f['title'] or 'Sans titre', 'kind': pt['kind'], 'level': 2, 'order': order}
            if pt['kind'] == 'therapeutique':
                rec['html'], rec['fields'] = parse_drug(f['nodes'])
            else:
                rec['html'] = nodes_html(f['nodes'])
            fiches.append(rec)

# ids uniques
seen = {}
for f in fiches:
    base = f['id']
    if base in seen:
        seen[base] += 1
        f['id'] = '%s-%d' % (base, seen[base])
    else:
        seen[base] = 1

# 7) preambule
front_html = nodes_html(front)
fb = BeautifulSoup(front_html, 'lxml')
tables = fb.find_all('table')
cover = {'version_table': str(tables[0]) if len(tables) > 0 else '', 'visa_table': str(tables[1]) if len(tables) > 1 else ''}
for t in tables:
    t.decompose()
# retire logo et titre (repris par la page de garde)
for p in fb.find_all('p')[:2]:
    p.decompose()
front_clean = str(fb.body.decode_contents()) if fb.body else ''

# 8) images : compression + remplacement des chemins
img_out = os.path.join(OUT, 'img')
shutil.rmtree(img_out, ignore_errors=True)
os.makedirs(img_out)
srcdir = os.path.join(media_dir, 'media')
imgmap = {}
raw_sz = comp_sz = 0
for fn in sorted(os.listdir(srcdir)):
    p = os.path.join(srcdir, fn)
    base, ext = os.path.splitext(fn)
    ext = ext.lower()
    raw_sz += os.path.getsize(p)
    try:
        if ext in ('.jpg', '.jpeg', '.png', '.gif'):
            im = Image.open(p)
            im.load()
            w, h = im.size
            if w > 1600:
                im = im.resize((1600, int(h * 1600 / w)), Image.LANCZOS)
            has_alpha = im.mode in ('RGBA', 'LA', 'P') and ('transparency' in im.info or im.mode in ('RGBA', 'LA'))
            if ext == '.png' and (has_alpha or os.path.getsize(p) < 60000):
                name = base + '.png'
                im.save(os.path.join(img_out, name), optimize=False)
            else:
                name = base + '.jpg'
                im.convert('RGB').save(os.path.join(img_out, name), quality=78)
        elif ext == '.svg':
            name = fn
            shutil.copy(p, os.path.join(img_out, name))
        elif ext in ('.emf', '.wmf'):
            subprocess.run(['python3', '/mnt/skills/public/docx/scripts/office/soffice.py', '--headless', '--convert-to', 'png', '--outdir', WORK, p], capture_output=True)
            q2 = os.path.join(WORK, base + '.png')
            if os.path.exists(q2):
                name = base + '.png'
                shutil.copy(q2, os.path.join(img_out, name))
            else:
                print('EMF non converti :', fn)
                continue
        else:
            continue
        imgmap[fn] = name
        comp_sz += os.path.getsize(os.path.join(img_out, name))
    except Exception as e:
        print('image ignoree', fn, e)
print('images : %.1f Mo -> %.1f Mo (%d)' % (raw_sz / 1e6, comp_sz / 1e6, len(imgmap)))

def fix_imgs(s):
    def rep(m):
        fn = os.path.basename(m.group(1))
        return 'src="img/%s"' % imgmap.get(fn, fn)
    s = re.sub(r'src="[^"]*?media/media/([^"]+)"', lambda m: 'src="img/%s"' % imgmap.get(m.group(1), m.group(1)), s)
    s = re.sub(r'\s*style="width:[^"]*"', '', s)
    return s

for f in fiches:
    f['html'] = fix_imgs(f['html'])
front_clean = fix_imgs(front_clean)

data = {
    'meta': {
        'title': 'Cahier de procédures d’interventions infirmiers',
        'subtitle': 'Document exclusivement destiné au personnel infirmier du SMUR BMPM',
        'unit': 'Bataillon de Marins-Pompiers de Marseille', 'service': 'Groupement Santé',
        'updated': '', 'version': '2', 'build': __import__('datetime').datetime.now().strftime('%Y%m%d%H%M%S'),
        'cover': cover, 'front': front_clean,
        'logo': 'img/' + imgmap.get('image1.png', imgmap.get('image1.jpeg', ''))
    },
    'parts': [{'id': p['id'], 'title': p['title'], 'kind': p['kind']} for p in parts],
    'categories': categories,
    'fiches': fiches,
}
os.makedirs(os.path.join(OUT, 'data'), exist_ok=True)
json.dump(data, open(os.path.join(OUT, 'data', 'cahier.json'), 'w', encoding='utf8'), ensure_ascii=False)
print('fiches :', len(fiches), '| categories :', len(categories))
from collections import Counter
print(Counter(f['kind'] for f in fiches))
