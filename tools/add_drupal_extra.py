# Role : ajoute deux elements du Drupal choisis par l'utilisateur : (1) les chapitres de la fiche "VNI : mode VS-AI-PEP" (nid 224) a la fin de la page VNI du site, (2) la nouvelle fiche materiel "Aimant" (nid 200). Le contenu existant n'est pas modifie. Idempotent (remplace les blocs ajoutes).
# Utilise : drupal-export.json, data/cahier.json, fonctions clean/save_img de tools/import_drupal.py (chargees par exec). Ecrit data/cahier.json, data/cahier.js, img/dr/*.jpg.
# Appele par : a la main : python3 tools/add_drupal_extra.py drupal-export.json  (puis bundle.py et make_pwa.py).
import sys, os, re, json, html as H
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'import_drupal.py'), encoding='utf8').read()
src = src[:src.index('ex = json.load')]
sys.argv = [sys.argv[0], sys.argv[1], '--site', '.']
exec(src)
ex = json.load(open(EXPORT, encoding='utf8'))
d = json.load(open('data/cahier.json', encoding='utf8')); F = {f['id']: f for f in d['fiches']}
N = {x['nid']: x for x in ex['fiches']}

def sections(x):
    out = ''
    for c in x['chapitres']:
        key = chap_key(c['titre']); ty = c.get('type') or 1
        out += f'<section class="chap c-{key.replace("_ped", "")} t{ty}" data-k="{key}"><h4 class="chap-title">{H.escape(c["titre"].strip(), quote=False)}</h4>{clean(c["html"], {})}</section>'
    return out

# (1) VNI : bloc ajoute a la fin, balise par un marqueur pour rester idempotent
MARK = '<!--drupal-224-->'
v = F['ventilation-non-invasive']; base = v['html'].split(MARK)[0]
v['html'] = base + MARK + '<h3 class="drupal-add">Mode VS-AI-PEP : fiche de l’Application SMURBMPM</h3>' + sections(N[224]) + '<p class="src">Source : Application SMURBMPM (fiche « Ventilation Non Invasive : Mode VS-AI-PEP »).</p>'

# (2) Aimant : nouvelle fiche materiel
aim = {'id': 'aimant', 'part': 'materiel', 'category': 'materiel-ar', 'title': 'Aimant', 'kind': 'materiel', 'level': 2, 'order': 55,
       'html': sections(N[200]) + '<p class="src">Source : Application SMURBMPM (fiche « Aimant »).</p>'}
if 'aimant' in F: F['aimant'].update(aim)
else: d['fiches'].append(aim)
json.dump(d, open('data/cahier.json', 'w', encoding='utf8'), ensure_ascii=False)
open('data/cahier.js', 'w', encoding='utf8').write('window.__CAHIER__=' + json.dumps(d, ensure_ascii=False) + ';')
print('VNI :', len(v['html']), 'car ; Aimant :', len(aim['html']), 'car ; images :', stats, len(images))
