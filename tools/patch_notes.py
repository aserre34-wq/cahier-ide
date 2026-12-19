# Role : les notes de bas de page du Word etaient toutes rangees a la fin de la derniere fiche (trinitrine).
#        Ce script remet chaque note (fn1..fn9) dans la fiche qui l'appelle, avec ses liens retour.
# Utilise : data/cahier.json et data/cahier.js. Idempotent. Appele par : a la main, avant bundle.py.
import json, re
d = json.load(open('data/cahier.json', encoding='utf8'))
F = {x['id']: x for x in d['fiches']}
src = F['trinitrine']['html']
m = re.search(r'<aside class="footnotes[^>]*>.*?</aside>', src, re.S)
if m:
    notes = dict(re.findall(r'<li id="(fn\d+)">(.*?)</li>', m.group(0), re.S))
    for x in d['fiches']:
        if x['id'] == 'trinitrine': continue
        refs = re.findall(r'href="#(fn\d+)"', x['html'])
        if not refs: continue
        lis = ''.join(f'<li id="{r}">{notes[r]}</li>' for r in refs)
        start = refs[0][2:]
        x['html'] += f'<aside class="footnotes" role="doc-endnotes"><hr/><ol start="{start}">{lis}</ol></aside>'
    F['trinitrine']['html'] = src.replace(m.group(0), '')
    json.dump(d, open('data/cahier.json', 'w', encoding='utf8'), ensure_ascii=False)
    open('data/cahier.js', 'w', encoding='utf8').write('window.__CAHIER__=' + json.dumps(d, ensure_ascii=False) + ';')
    print('notes redistribuees')
