#!/usr/bin/env python3
# Role : remplace les fiches medicaments du site par la copie exacte des fiches du Drupal (Application SMURBMPM = reference).
# Utilise : drupal-export.json (cree par tools/drupal-export.js, images integrees), data/cahier.json ; ecrit data/cahier.js, img/dr/*.jpg et un rapport.
# Appele par : a la main (python3 tools/import_drupal.py drupal-export.json [--site DIR] [--dry]) puis bundle.py et make_pwa.py.
# Regles : texte et ordre des chapitres du Drupal, titres du Drupal, images du Drupal ; renvois /node/N vers la fiche du site (sinon lien retire).
import sys, os, re, json, base64, hashlib, unicodedata, io, html as H
from bs4 import BeautifulSoup
from PIL import Image

args = [a for a in sys.argv[1:] if not a.startswith('--')]
SITE = (sys.argv[sys.argv.index('--site') + 1] if '--site' in sys.argv else '.')
DRY = '--dry' in sys.argv
EXPORT = args[0]
norm = lambda s: re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower())

# ---- cle de chapitre (meme logique que js/editor.js : chapKey) ----
def chap_key(t):
    n = norm(t)
    if n.startswith('presentation'): return 'presentation'
    if n.startswith('classe'): return 'classe'
    if n.startswith('indication'): return 'indication'
    if n.startswith('posologie'): return 'posologie_ped' if re.search(r'pediatri|enfant', n) else 'posologie'
    if n.startswith('delai') or n.startswith('duree'): return 'delai'
    if n.startswith('surveillance'): return 'surveillance'
    if n.startswith('contre'): return 'contre'
    if n.startswith('effetssecondaires') or n.startswith('effetsindesirables') or 'indesirables' in n: return 'indesirables'
    if n.startswith('effets'): return 'effets'
    if n.startswith('metabolisme'): return 'metabolisme'
    if n.startswith('interaction'): return 'interactions'
    return 'autre'

images = {}   # sha1 -> chemin relatif (img/dr/xxx.jpg)
stats = {'img': 0, 'noimg': 0, 'lien_retire': 0}

def save_img(src):
    m = re.match(r'data:image/[a-z+]+;base64,(.*)$', src, re.S)
    if not m: stats['noimg'] += 1; return None
    raw = base64.b64decode(m.group(1)); k = hashlib.sha1(raw).hexdigest()[:12]
    rel = f'img/dr/{k}.jpg'
    if k not in images:
        images[k] = rel
        if not DRY:
            os.makedirs(os.path.join(SITE, 'img/dr'), exist_ok=True)
            im = Image.open(io.BytesIO(raw)).convert('RGB'); im.save(os.path.join(SITE, rel), 'JPEG', quality=85)
        stats['img'] += 1
    return rel

def clean(htm, nid2site):
    soup = BeautifulSoup(htm or '', 'html.parser')
    for t in soup.find_all(True):
        a = t.attrs; cls = a.get('class') or []; keep = {}
        if t.name == 'a':
            h = a.get('href', ''); mm = re.search(r'(?:^|drupal\.smurbmpm\.fr)/(?:fr|en)?/?node/(\d+)', h)
            if mm:
                sid = nid2site.get(int(mm.group(1)))
                if sid: keep['href'] = '#/fiche/' + sid
                else: stats['lien_retire'] += 1; t.unwrap(); continue
            elif h: keep['href'] = h
        elif t.name == 'img':
            if a.get('src', '').rstrip('/').endswith('/null'): t.decompose(); continue
            rel = save_img(a.get('src', ''))
            keep['src'] = rel or a.get('src', ''); keep['loading'] = 'lazy'
            if a.get('alt'): keep['alt'] = a['alt']
        elif t.name in ('td', 'th'):
            for k in ('colspan', 'rowspan'):
                if a.get(k): keep[k] = a[k]
        elif t.name == 'blockquote' and cls: keep['class'] = ' '.join(cls)
        elif t.name == 'span' and any(c.startswith('posologie') for c in cls): keep['class'] = ' '.join(c for c in cls if c.startswith('posologie'))
        elif t.name == 'p' and 'text-align-center' in cls: keep['class'] = 'ctr'
        elif t.name in ('ul', 'ol') and a.get('type'): keep['type'] = a['type']
        t.attrs = keep
    for s in soup.find_all('span'):
        if not s.attrs: s.unwrap()
    for p in soup.find_all('p'):
        if not p.get_text(strip=True).replace('\xa0', '') and not p.find('img'): p.decompose()
    for im in soup.find_all('img'):  # image seule -> paragraphe .fig
        p = im.parent
        if p.name == 'p' and not p.get_text(strip=True) and len(p.find_all(True)) == 1: p.attrs = {'class': 'fig'}
        elif p.name in ('[document]', 'blockquote', 'li', 'div'):
            w = soup.new_tag('p', attrs={'class': 'fig'}); im.wrap(w)
    return re.sub(r'(:)(<span class="posologie)', r'\1 \2', str(soup))

def nomco(s):
    s = (s or '').strip()
    if not s: return ''
    esc = H.escape(s, quote=False)
    if re.search(r'[®™]', esc): body = re.sub(r'([^®™\-–—;,/]+?)\s*([®™])', lambda m: f'<span class="sc">{m.group(1).strip()}</span>{m.group(2)}', esc)
    else: body = f'<span class="sc">{esc}</span>'
    return f'<p class="nomco"><span class="lab">Nom commercial</span> {body}</p>'

def build(x, nid2site):
    out = nomco(x.get('nom_commercial'))
    for c in x['chapitres']:
        if c.get('encadre'):
            sl = norm(c.get('sous_type') or 'info') or 'info'
            out += f'<aside class="enc enc-{sl}"><div class="enc-t">{H.escape((c.get("titre") or c.get("sous_type") or "").strip(), quote=False)}</div>{clean(c["html"], nid2site)}</aside>'
            continue
        key = chap_key(c['titre']); ty = c.get('type') or 1
        out += f'<section class="chap c-{key.replace("_ped", "")} t{ty}" data-k="{key}"><h4 class="chap-title">{H.escape(c["titre"].strip(), quote=False)}</h4>{clean(c["html"], nid2site)}</section>'
    return out

ex = json.load(open(EXPORT, encoding='utf8'))
d = json.load(open(os.path.join(SITE, 'data/cahier.json'), encoding='utf8'))
site = {f['id']: f for f in d['fiches']}
by_title = {}
for f in d['fiches']: by_title.setdefault(norm(f['title']), f['id'])
nid2site = {}
def fuzzy(t):
    k = norm(t)
    if k in by_title: return by_title[k]
    c = {sid for kk, sid in by_title.items() if len(kk) > 5 and (kk in k or k in kk)}
    return c.pop() if len(c) == 1 else None
for x in list(ex['fiches']) + list(ex.get('titres', [])):
    sid = fuzzy(x['title'])
    if sid: nid2site[x['nid']] = sid
rep = []; done = 0
meds = [x for x in ex['fiches'] if x['type'] == 'fiche_medicament' and x.get('publie', True)]
for x in meds:
    sid = by_title.get(norm(x['title']))  # correspondance EXACTE de titre pour remplacer une fiche (le repli approximatif ne sert qu'aux renvois)
    if not sid or site[sid]['kind'] != 'therapeutique': rep.append(f'DRUPAL SANS FICHE SITE : {x["title"]} (nid {x["nid"]})'); continue
    new = build(x, nid2site); old = site[sid]['html']
    txt = lambda h: re.sub(r'\s+', ' ', BeautifulSoup(h, 'html.parser').get_text(' ')).strip()
    same = txt(new) == txt(old)
    rep.append(f'{"=" if same else "~"} {sid} : {"texte identique" if same else "texte modifie"} ; {len(x["chapitres"])} chapitres ; images {len(re.findall("<img", new))} (avant {len(re.findall("<img", old))})')
    site[sid]['html'] = new; done += 1
seen = {by_title.get(norm(x['title'])) for x in meds}
for sid, f in site.items():
    if f['kind'] == 'therapeutique' and sid not in seen: rep.append(f'SITE SANS FICHE DRUPAL : {sid} ({f["title"]})')
rep.append(f'--- {done} fiches remplacees, {stats["img"]} images enregistrees, {stats["noimg"]} images non integrees, {stats["lien_retire"]} liens retires')
print('\n'.join(rep))
if not DRY:
    json.dump(d, open(os.path.join(SITE, 'data/cahier.json'), 'w', encoding='utf8'), ensure_ascii=False)
    open(os.path.join(SITE, 'data/cahier.js'), 'w', encoding='utf8').write('window.__CAHIER__=' + json.dumps(d, ensure_ascii=False) + ';')
