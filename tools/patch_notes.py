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

# Phase 2 : numerotation locale. Dans chaque fiche, les notes repartent de 1 (chiffre en exposant et liste), ids renommes fn1.. fnref1..
d = json.load(open('data/cahier.json', encoding='utf8'))
for x in d['fiches']:
    h = x['html']
    refs = re.findall(r'<a class="footnote-ref" href="#(fn\d+)" id="(fnref\d+)" role="doc-noteref"><sup>\d+</sup></a>', h)
    if not refs or 'class="footnotes"' not in h: continue
    for i, (fn, fr) in enumerate(refs, 1):
        h = h.replace(f'href="#{fn}" id="{fr}" role="doc-noteref"><sup>', f'href="#@@{i}" id="@@r{i}" role="doc-noteref"><sup>@@')
        h = re.sub(r'(id="@@r%d" role="doc-noteref"><sup>)@@\d+' % i, r'\g<1>%d' % i, h)
        h = h.replace(f'<li id="{fn}">', f'<li id="@@{i}">').replace(f'href="#{fr}" role="doc-backlink"', f'href="#@@r{i}" role="doc-backlink"')
    h = re.sub(r'@@r(\d+)', r'fnref\1', h); h = re.sub(r'@@(\d+)', r'fn\1', h)
    h = re.sub(r'<ol start="\d+">', '<ol>', h)
    x['html'] = h
json.dump(d, open('data/cahier.json', 'w', encoding='utf8'), ensure_ascii=False)
open('data/cahier.js', 'w', encoding='utf8').write('window.__CAHIER__=' + json.dumps(d, ensure_ascii=False) + ';')
print('numerotation locale OK')

# ---- Etape 2 : numerotation propre a chaque fiche (1, 2, 3...) et ids uniques (fn-ID-n) ----
# Role : chaque fiche recommence ses notes a 1. Les ids contiennent l'id de la fiche pour rester uniques dans le PDF complet.
d = json.load(open('data/cahier.json', encoding='utf8'))
chg = 0
for x in d['fiches']:
    h = x['html']
    if not re.search(r'href="#fn\d+"', h): continue
    order = []
    for r in re.findall(r'href="#(fn\d+)"', h):
        if r not in order: order.append(r)
    for n, old in enumerate(order, 1):
        new = f'fn-{x["id"]}-{n}'; oldref = 'fnref' + old[2:]; newref = f'fnref-{x["id"]}-{n}'
        h = h.replace(f'href="#{old}" id="{oldref}" role="doc-noteref"><sup>{old[2:]}</sup>', f'href="#{new}" id="{newref}" role="doc-noteref"><sup>{n}</sup>')
        h = h.replace(f'<li id="{old}">', f'<li id="{new}">').replace(f'href="#{oldref}"', f'href="#{newref}"')
    h = re.sub(r'<ol start="\d+">', '<ol>', h)
    x['html'] = h; chg += 1
json.dump(d, open('data/cahier.json', 'w', encoding='utf8'), ensure_ascii=False)
open('data/cahier.js', 'w', encoding='utf8').write('window.__CAHIER__=' + json.dumps(d, ensure_ascii=False) + ';')
print('fiches renumerotees :', chg)
