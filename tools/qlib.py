# Role : outils communs des scripts add_questions_lotN.py : cree une question redigee a la main (avec source Drupal) et l'ecrit dans data/questions-mil.js sans doublon (idempotent par numero de lot).
# Utilise : data/questions-mil.js, data/cahier.json (verifie que la fiche citee existe). Appele par : tools/add_questions_lot10.py et suivants.
import json
D = json.load(open('data/cahier.json', encoding='utf8')); IDS = {f['id'] for f in D['fiches']}
Q = []
def q(fid, theme, cats, fiche, qu, good, b1, b2, b3, explain, med=False, cas=None, img=None):
    assert fid == '' or fid in IDS, fid
    Q.append(dict(fid=fid, theme=theme, cat=cats, source=(fiche[1:] if fiche.startswith('=') else 'Application SMURBMPM, fiche « %s »' % fiche), q=qu, good=good, bad=[b1, b2, b3], explain=explain, med=med, cas=cas or '', img=img))
def write(lot):
    P = 'data/questions-mil.js'; s = open(P, encoding='utf8').read()
    arr = json.loads(s[s.index('['):s.rindex(']') + 1]); arr = [x for x in arr if x.get('lot') != lot]
    n = max(int(x['id'].split('-')[1]) for x in arr)
    for i, x in enumerate(Q, 1):
        assert x['good'] not in x['bad'] and len(set(x['bad'])) == 3, x['q']
        for t in [x['q'], x['good']] + x['bad'] + [x['explain']]: assert '—' not in t, t
        e = dict(fid=x['fid'], id='mil-%03d' % (n + i), niveau='militaire', theme=x['theme'], cas=x['cas'], q=x['q'], good=x['good'], bad=x['bad'], source=x['source'], explain=x['explain'], aValider=False, cat=x['cat'], med=x['med'], lot=lot)
        if x['img']: e['img'] = x['img']
        arr.append(e)
    open(P, 'w', encoding='utf8').write('window.__QMIL__=' + json.dumps(arr, ensure_ascii=False) + ';')
    print('lot', lot, ':', len(Q), 'questions ; total', len(arr))
