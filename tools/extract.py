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
# objets OLE (PDF integres dans le Word) : marqueur dans le paragraphe + extraction du PDF
O_NS = 'urn:schemas-microsoft-com:office:office'
R_NS = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
rels = zin.read('word/_rels/document.xml.rels').decode('utf8')
rel_target = {}
for m in re.finditer(r'<Relationship [^>]*>', rels):
    i = re.search(r'Id="([^"]+)"', m.group(0)); t = re.search(r'Target="([^"]+)"', m.group(0))
    if i and t: rel_target[i.group(1)] = t.group(1)
ole_pdf = {}   # numero -> octets du PDF (vide si l'objet est vide dans le Word)
try:
    import olefile, io
except ImportError:
    olefile = None
for ole in list(tree.iter('{%s}OLEObject' % O_NS)):
    tg = rel_target.get(ole.get('{%s}id' % R_NS), '')
    mm = re.search(r'oleObject(\d+)\.bin', tg)
    if not mm: continue
    num = int(mm.group(1))
    data = b''
    if olefile:
        try:
            of = olefile.OleFileIO(io.BytesIO(zin.read('word/' + tg)))
            if of.exists('CONTENTS'): data = of.openstream('CONTENTS').read()
        except Exception as e:
            print('OLE illisible', tg, e)
    ole_pdf[num] = data if data[:4] == b'%PDF' else b''
    run = ole
    while run is not None and run.tag != q('r'): run = run.getparent()
    if run is None: continue
    r = etree.Element(q('r')); te = etree.SubElement(r, q('t')); te.text = '\u27eaPDF:%d\u27eb' % num
    run.addnext(r)
print('objets PDF :', len(ole_pdf), '| vides :', sorted(k for k, v in ole_pdf.items() if not v))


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

# Chapitres des fiches medicaments, dans l'ordre et avec les titres du site Drupal.
# (cle, titre, type de couleur : 1 generalites, 2 posologie/indications, 3 CAT/classe/surveillance, 4 savoir/interactions, 5 attention)
CHAPS = [
    ('presentation', 'Présentation(s)', 1), ('classe', 'Classe pharmaceutique', 3), ('indication', 'Indication(s)', 2),
    ('posologie', 'Posologie et Préparation ADULTE', 2), ('posologie_ped', 'Posologie et Préparation PÉDIATRIQUE', 2),
    ('delai', 'Délai et durée d’action', 1), ('surveillance', 'Surveillance', 3), ('contre', 'Contre-indication(s)', 5),
    ('effets', 'Effets', 1), ('metabolisme', 'Métabolisme', 3), ('interactions', 'Interactions médicamenteuses', 4),
    ('indesirables', 'Effets secondaires et/ou indésirables', 4)]

def parse_drug(ns):
    """Retourne (html, champs). Le html est range en chapitres <section class="chap"> comme sur le Drupal ;
    champs = {cle: texte brut} (sert aux quiz)."""
    fields = {}
    key = None
    head = []
    chaps = {}  # cle chapitre -> liste de html
    lab_alt = '|'.join(v for _, v in FIELD_LABELS)
    for n in ns:
        if n.name not in ('p', 'blockquote', 'ul', 'ol', 'table', 'div', 'figure'):
            if key: chaps[key].append(str(n))
            else: head.append(str(n))
            continue
        first = n if n.name == 'p' else n.find('p')
        txt = text_of(first) if first is not None else ''
        m = LABEL_RE.match(txt) if n.name == 'p' else None
        if m:
            k = [g for g in m.groupdict() if m.group(g) is not None][0]
            key = {'duree': 'delai'}.get(k, k)
            fields.setdefault(k, [])
            chaps.setdefault(key, [])
            rest = txt[m.end():]
            if rest: fields[k].append(rest)
            inner = n.decode_contents()
            if k in ('delai', 'duree'):   # on garde le sous-libelle (Delai / Duree d'action)
                inner2 = re.sub(r'^(\s*(?:<[^>]+>)*\s*)(' + lab_alt + r')(\s*(?:</[^>]+>)*\s*:\s*(?:</[^>]+>)*\s*)',
                                lambda mm: mm.group(1) + '<span class="lab">' + ('Durée d’action' if k == 'duree' else 'Délai d’action') + '</span> : ', inner, count=1, flags=re.I)
                chaps[key].append('<p class="f f-%s">%s</p>' % (k, inner2))
            else:
                inner2 = re.sub(r'^(\s*(?:<[^>]+>)*\s*)(?:' + lab_alt + r')(\s*(?:</[^>]+>)*\s*:\s*(?:</[^>]+>)*\s*)', r'\1', inner, count=1, flags=re.I)
                if re.sub(r'<[^>]+>|\s|&nbsp;', '', inner2): chaps[key].append('<p>%s</p>' % inner2)
            continue
        if key is None:
            head.append(str(n)); continue
        if key == 'posologie' and re.match(r'\s*PÉDIATRI', txt):
            key = 'posologie_ped'; chaps.setdefault(key, [])
        if txt: fields.setdefault({'posologie_ped': 'posologie'}.get(key, key), []).append(txt)
        chaps[key].append(str(n))
    out = []
    hh = ''.join(head)
    if hh.strip():
        ht = text_of(BeautifulSoup(hh, 'lxml'))
        if ht and len(ht) <= 80 and '<img' not in hh:
            out.append('<p class="nomco"><span class="lab">Nom commercial</span> %s</p>' % re.sub(r'</?p>', '', hh))
        else:
            out.append(hh)
    ped = bool(chaps.get('posologie_ped'))
    for k, title, t in CHAPS:
        body = chaps.get(k)
        if not body or not re.sub(r'<[^>]+>|\s|&nbsp;', '', ''.join(body)) and '<img' not in ''.join(body): continue
        if k == 'posologie' and not ped: title = 'Posologie et Préparation'
        out.append('<section class="chap c-%s t%d" data-k="%s"><h4 class="chap-title">%s</h4>%s</section>' % (k, t, k, title, ''.join(body)))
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

# 6b) post-traitement : PDF integres, liens internes corriges, images centrees + legendes
def norm_t(t):
    return slug(re.sub(r'\s+', ' ', t))
title_to_id = {norm_t(f['title']): f['id'] for f in fiches if f['level'] == 2}
os.makedirs(os.path.join(OUT, 'pdf'), exist_ok=True)
for fn in os.listdir(os.path.join(OUT, 'pdf')): os.remove(os.path.join(OUT, 'pdf', fn))
pdf_names = {}
n_links_fixed = []
def pdf_block(num, caption, fiche_title):
    data = ole_pdf.get(num, b'')
    if not data:
        return '<div class="pdfobj pdfmiss"><p>PDF absent du document Word d’origine (objet vide).</p></div>'
    nm = slug(re.sub(r'^(Figure\s*\d*\s*:\s*)?(Mode d.emploi\s*)?', '', caption, flags=re.I))[:90] or slug(fiche_title)[:70] or 'document-%d' % num
    base, k = nm, 1
    while nm in pdf_names.values(): k += 1; nm = '%s-%d' % (base, k)
    pdf_names[num] = nm
    open(os.path.join(OUT, 'pdf', nm + '.pdf'), 'wb').write(data)
    return ('<div class="pdfobj" data-src="pdf/%s.pdf"><span class="pdfico">PDF</span><span class="pdfbar">'
            '<a class="btn" href="pdf/%s.pdf" target="_blank" rel="noopener">Ouvrir le PDF</a> '
            '<button type="button" class="btn sec pdfshow">Afficher ici</button> <span class="muted">%.1f Mo</span></span></div>') % (nm, nm, len(data) / 1048576)

def finish(h, ftitle):
    soup = BeautifulSoup('<div id="r">' + h + '</div>', 'lxml'); root = soup.find(id='r')
    # PDF
    for p in list(root.find_all('p')):
        mk = re.search('\u27eaPDF:(\\d+)\u27eb', p.get_text())
        if not mk: continue
        nx = p.find_next_sibling('p'); cap = text_of(nx) if nx is not None else ''
        blk = BeautifulSoup(pdf_block(int(mk.group(1)), cap, ftitle), 'lxml').find('div')
        p.replace_with(blk)
    # images seules : centrees ; paragraphe suivant court : legende centree
    for p in root.find_all('p'):
        if p.find('img') and not text_of(p):
            p['class'] = (p.get('class') or []) + ['fig']
            nx = p.find_next_sibling()
            if nx is not None and nx.name == 'p' and 0 < len(text_of(nx)) <= 240 and not nx.find('img'):
                nx['class'] = (nx.get('class') or []) + ['cap']
    # liens internes : si le texte du lien est le titre exact d'une autre fiche, on suit le texte
    for a in root.find_all('a'):
        hr = a.get('href') or ''
        if not hr.startswith('#') or hr.startswith('#/'): continue
        tid = title_to_id.get(norm_t(text_of(a)))
        cur = slug(__import__('urllib.parse', fromlist=['x']).unquote(hr[1:]))
        if tid and tid != cur and not any(f['id'] == cur and norm_t(f['title']) == norm_t(text_of(a)) for f in fiches):
            n_links_fixed.append((ftitle, text_of(a), hr, '#' + tid)); a['href'] = '#' + tid
    return root.decode_contents()

for f in fiches:
    f['html'] = finish(f['html'], f['title'])
print('liens internes corriges :', len(n_links_fixed))
for x in n_links_fixed: print('   ', x)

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
