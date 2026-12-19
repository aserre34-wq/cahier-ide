# Role : cree (ou remet a jour) trois fiches pedagogiques pour les IDE dans data/cahier.json : « Lire un ECG pas à pas », « Rythmes choquables ou non » et « Atlas des tracés ». Les tracés sont ceux de img/ecg (ecg_gen.py). Les regles de conduite citent l'Application SMURBMPM (Drupal, export du 19/12/2026) ; les regles de lecture classiques sont indiquees comme telles.
# Utilise : data/cahier.json. Appele par : a la main (python3 tools/add_fiches_ecg.py) puis bundle.py et make_pwa.py. Idempotent (remplace les fiches du meme id).
import json
SRC_D = 'Application SMURBMPM'
def fig(img, cap):
    return '<p class="ecg"><img src="img/ecg/%s.png" alt="%s" loading="lazy"><br><em>%s</em></p>' % (img, cap.split(' : ')[0], cap)
def enc(titre, corps, kind='conseil'):
    return '<aside class="enc enc-%s"><div class="enc-t">%s</div>%s</aside>' % (kind, titre, corps)
def src(txt): return '<p class="src">Source : %s</p>' % txt

# ---------------- 1. Lire un ECG pas a pas ----------------
A = '<p>Cette fiche t’apprend une méthode simple, toujours dans le même ordre. Elle sert à reconnaître un rythme sur le scope, pas à poser un diagnostic. Le diagnostic reste médical.</p>'
A += enc('Avant de regarder le tracé', '<p>Regarde le patient. Un tracé ne remplace jamais le pouls ni l’état clinique. Un tracé d’allure normale chez un patient sans pouls est une AESP.</p>', 'attention')
A += '<h3>Les repères sur le papier</h3><ul><li>Vitesse habituelle : 25 mm/s.</li><li>1 petit carreau = 1 mm = 0,04 s.</li><li>1 gros carreau = 5 mm = 0,2 s.</li><li>Hauteur : 10 mm = 1 mV.</li></ul>'
A += '<h3>La méthode en 6 questions</h3><ol>'
A += '<li><b>Quelle est la fréquence ?</b> Si le rythme est régulier : 300 divisé par le nombre de gros carreaux entre deux QRS. Exemples : 4 gros carreaux = 75/min, 2 gros carreaux = 150/min, 6,5 gros carreaux = environ 45/min.</li>'
A += '<li><b>Le rythme est-il régulier ?</b> Compare les intervalles R-R sur une feuille de papier posée sous le tracé.</li>'
A += '<li><b>Les QRS sont-ils fins ou larges ?</b> Fin : moins de 0,12 s (3 petits carreaux). Large : 0,12 s ou plus.</li>'
A += '<li><b>Y a-t-il une onde P devant chaque QRS ?</b></li>'
A += '<li><b>Quel est le lien entre les P et les QRS ?</b> PR normal : 0,12 à 0,20 s. Au-delà de 0,20 s : bloc du 1er degré.</li>'
A += '<li><b>Le segment ST et l’onde T sont-ils normaux ?</b> Sus-décalage, T amples et pointues, T aplaties avec onde U : cherche une cause (infarctus, kaliémie).</li></ol>'
A += fig('rythme-sinusal-75', 'Rythme sinusal à 75/min : une onde P, un QRS fin, une onde T. 4 gros carreaux entre deux QRS.')
A += '<h3>Le tri rapide : lent ou rapide, fin ou large</h3><table><thead><tr><th></th><th>QRS fins</th><th>QRS larges</th></tr></thead><tbody>'
A += '<tr><th>Lent (moins de 50/min)</th><td>Bradycardie sinusale, rythme jonctionnel, BAV (BAV du 1er degré, Mobitz I)</td><td>BAV complet à QRS larges, rythme idioventriculaire, hyperkaliémie</td></tr>'
A += '<tr><th>Rapide (plus de 100/min)</th><td>Tachycardie sinusale, tachycardie jonctionnelle (plus de 180/min), flutter, FA rapide</td><td><b>Tachycardie ventriculaire jusqu’à preuve du contraire</b></td></tr></tbody></table>'
A += src('règles de lecture de l’électrocardiographie classique ; « Toute tachycardie à QRS larges est une TV jusqu’à preuve du contraire » et « tachycardie jonctionnelle : plus de 180/min » : %s, protocoles de troubles du rythme.' % SRC_D)
A += '<h3>Exemples à lire avec la méthode</h3>'
A += fig('tachycardie-jonctionnelle', 'Tachycardie jonctionnelle : environ 190/min, régulière, QRS fins, pas d’onde P visible.')
A += fig('fibrillation-atriale', 'Fibrillation atriale : QRS irréguliers, pas d’onde P, ligne de base ondulante.')
A += fig('tachycardie-ventriculaire', 'Tachycardie ventriculaire : environ 180/min, régulière, QRS larges.')
A += fig('bav-complet', 'BAV complet : des ondes P régulières, des QRS lents et réguliers, sans lien entre eux.')
A += '<h3>Les pièges</h3><ul><li><b>Mauvais contact ou électrode décollée</b> : une fausse asystolie ou une fausse FV. Vérifie les électrodes, le câble et change de dérivation (Drupal : éliminer les fausses asystolies).</li><li><b>Patient qui bouge</b> ou frissons : le tracé devient irrégulier alors que le rythme est sinusal.</li><li><b>Massage cardiaque</b> : il masque le rythme. Il faut une pause courte pour analyser.</li><li><b>Gain trop bas</b> : une FV fine ressemble à une asystolie.</li></ul>'
A += enc('Ce que tu dois retenir', '<p>Fréquence, régularité, largeur des QRS, ondes P. Dans cet ordre. Si tu hésites, appelle le médecin et décris ce que tu vois.</p>')
A += enc('S’entraîner', '<p>Rends-toi dans <a href="#/rythmes">Rythmes ECG</a> pour t’exercer sur des tracés tirés au hasard, ou dans <a href="#/quiz">Quiz</a>, thème « ECG et rythmes ».</p>')
A += '<p>Voir aussi : <a href="#/fiche/rythmes-choquables-ou-non">Rythmes choquables ou non</a>, <a href="#/fiche/atlas-des-traces-ecg">Atlas des tracés</a>, <a href="#/fiche/electrocardiogramme">Électrocardiogramme (pose des électrodes)</a>.</p>'

# ---------------- 2. Rythmes choquables ou non ----------------
B = '<p>En arrêt cardiaque, un seul choix compte : ce rythme doit-il être choqué ? Cette fiche te donne la règle, puis des tracés pour reconnaître chaque famille.</p>'
B += enc('La règle', '<p><b>Choquables : FV et TV sans pouls.</b> <b>Non choquables : asystolie et activité électrique sans pouls (AESP).</b></p>')
B += src('%s, fiche « Arrêt cardiaque de l’adulte ».' % SRC_D)
B += '<h3>1. Les rythmes choquables</h3><p>Ce sont la fibrillation ventriculaire et la tachycardie ventriculaire sans pouls. La torsade de pointes mal tolérée se défibrille aussi (fiche « Défibrillation »).</p>'
B += fig('fibrillation-ventriculaire', 'Fibrillation ventriculaire grossière : ondulations amples, chaotiques, sans QRS.')
B += fig('fv-fine', 'Fibrillation ventriculaire fine : ondulations de petite amplitude, mais irrégulières. Ce n’est pas une asystolie.')
B += fig('tachycardie-ventriculaire', 'Tachycardie ventriculaire : QRS larges et réguliers, environ 180/min.')
B += fig('torsade-de-pointes', 'Torsade de pointes : complexes larges dont l’amplitude varie en fuseau.')
B += enc('Que faire ?', '<ul><li>1 choc électrique : 200 J en biphasique, 360 J en monophasique.</li><li>Reprendre immédiatement la RCP pendant 2 minutes avant la nouvelle analyse.</li><li>Ne pas interrompre les compressions sauf au moment du choc.</li><li>Épinéphrine 1 mg IVD juste après le 3e choc, à renouveler toutes les 4 minutes.</li><li>Amiodarone 300 mg après l’épinéphrine, puis 150 mg si le trouble persiste après le 5e choc.</li><li>Rythme choquable réfractaire (plus de 3 chocs) : changer de vecteur (position antéro-postérieure des électrodes).</li></ul>')
B += src('%s, fiches « Arrêt cardiaque de l’adulte » et « Défibrillation ».' % SRC_D)
B += '<h3>2. Les rythmes non choquables</h3>'
B += fig('asystolie', 'Asystolie : ligne quasi plate.')
B += fig('asystolie-ondes-p', 'Asystolie ventriculaire : des ondes P, mais aucun QRS.')
B += fig('rythme-sinusal-75', 'Rythme sinusal : sur un patient sans pouls, c’est une AESP.')
B += fig('rythme-idioventriculaire-35', 'Rythme idioventriculaire lent : QRS larges à environ 35/min. Sans pouls : AESP.')
B += enc('Que faire ?', '<ul><li>Pas de choc.</li><li>Poursuivre la RCP et vérifier le pouls toutes les 2 minutes.</li><li>Mettre en place une VVP, ou une VIO après 2 échecs de VVP.</li><li>Éliminer une fausse asystolie : position des électrodes, changement de dérivation.</li><li>Épinéphrine 1 mg toutes les 4 minutes tant que l’asystolie persiste.</li><li>Chercher une cause curable : les 5 H (hypoxie, hypovolémie, hypo ou hyperkaliémie, acidose, hypothermie) et les 5 T (pneumothorax, tamponnade, thrombose coronaire, thromboembolie, toxiques).</li></ul>')
B += src('%s, fiche « Arrêt cardiaque de l’adulte ».' % SRC_D)
B += '<h3>3. Les pièges</h3>'
B += fig('artefact-compressions', 'Artefact des compressions thoraciques : grandes oscillations régulières, rythme illisible.')
B += fig('artefact-mouvement', 'Artefact de mouvement : un rythme sinusal normal de part et d’autre de la salve. Ce n’est pas une FV.')
B += fig('esv-sur-t-puis-fv', 'Phénomène R/T : une ESV tombe sur l’onde T et déclenche une FV.')
B += '<ul><li><b>FV fine ou asystolie ?</b> Agrandis le gain et change de dérivation avant de conclure.</li><li><b>Patient réactif avec une alarme de scope ?</b> Regarde le patient et les électrodes.</li><li><b>Tracé normal, patient sans pouls ?</b> C’est une AESP, pas un patient en bonne santé.</li></ul>'
B += enc('S’entraîner', '<p>Va dans <a href="#/rythmes">Rythmes ECG</a> : tu classes chaque tracé en choquable, non choquable ou artéfact, avec l’explication ensuite.</p>')
B += '<p>Voir aussi : <a href="#/fiche/arret-cardiaque-chez-l-adulte">Arrêt cardiaque chez l’adulte</a>, <a href="#/fiche/lire-un-ecg-pas-a-pas">Lire un ECG pas à pas</a>.</p>'

# ---------------- 3. Atlas ----------------
C = '<p>Chaque tracé est simulé, en dérivation II, à 25 mm/s. Pour chacun : les critères à repérer, puis ce que dit le protocole.</p>'
def bloc(titre, items):
    h = '<h3>%s</h3>' % titre
    for img, nom, crit, cat in items:
        h += '<h4>%s</h4>' % nom + fig(img, nom + ' : ' + crit) + (('<p>' + cat + '</p>') if cat else '')
    return h
C += bloc('Rythmes sinusaux', [
 ('rythme-sinusal-75', 'Rythme sinusal à 75/min', 'onde P devant chaque QRS, PR normal, QRS fins.', ''),
 ('bradycardie-sinusale-45', 'Bradycardie sinusale à 45/min', 'même aspect que le rythme sinusal, mais lent.', ''),
 ('tachycardie-sinusale-130', 'Tachycardie sinusale à 130/min', 'onde P devant chaque QRS, rythme rapide et régulier.', ''),
 ('tachycardie-sinusale-160', 'Tachycardie sinusale à 160/min', 'des ondes P précèdent chaque QRS.', ''),
 ('pause-sinusale', 'Pause sinusale', 'rythme sinusal, puis un silence de plus de 2 secondes.', '')])
C += bloc('Troubles de la conduction', [
 ('bav-1er-degre', 'BAV du 1er degré', 'PR constant et supérieur à 0,20 s.', ''),
 ('bav-2e-degre-mobitz-1', 'BAV du 2e degré, Mobitz I', 'PR qui s’allonge jusqu’à une onde P bloquée.', ''),
 ('bav-2e-degre-mobitz-2', 'BAV du 2e degré, Mobitz II', 'PR constant, onde P bloquée de façon brutale.', 'BAV de haut degré. ' + 'Protocole : atropine 0,5 mg, renouvelable jusqu’à 3 mg (a priori inefficace sur le Mobitz II), puis entraînement électro-systolique externe (source : %s, fiche « BAV de haut degré »).' % SRC_D),
 ('bav-complet', 'BAV complet', 'les ondes P et les QRS sont indépendants.', 'FC inférieure à 35/min : échappement lent, le plus souvent mal toléré, risque important d’ACR (source : %s).' % SRC_D),
 ('bav-complet-qrs-fins-40', 'BAV complet à QRS fins', 'P régulières, QRS fins et plus rapides.', 'Un BAV 3 à QRS fins évoque une lésion nodale, la cadence ventriculaire est souvent plus rapide (source : %s).' % SRC_D)])
C += bloc('Tachycardies à QRS fins', [
 ('tachycardie-jonctionnelle', 'Tachycardie jonctionnelle', 'plus de 180/min, très régulière, sans onde P visible.', 'Protocole : manœuvre vagale, puis adénosine 3, 6, 12 mg si échec. Éviter les massages sino-carotidiens (source : %s).' % SRC_D),
 ('fibrillation-atriale', 'Fibrillation atriale', 'QRS irréguliers, sans onde P.', ''),
 ('fibrillation-atriale-rapide', 'Fibrillation atriale rapide', 'comme ci-dessus, cadence plus rapide.', ''),
 ('fa-lente-70', 'Fibrillation atriale à cadence lente', 'QRS irréguliers à environ 70/min, pas d’onde P.', ''),
 ('flutter-2-1', 'Flutter 2:1', 'dents de scie régulières, un QRS un cycle sur deux.', ''),
 ('flutter-4-1', 'Flutter 4:1', 'dents de scie, un QRS tous les quatre cycles.', ''),
 ('preexcitation-onde-delta', 'Préexcitation (WPW)', 'PR court et onde delta.', 'Un PR court avec onde delta évoque un WPW (source : %s, tachycardies jonctionnelles).' % SRC_D)])
C += bloc('Rythmes à QRS larges ou ventriculaires', [
 ('extrasystole-ventriculaire-isolee', 'ESV isolée', 'QRS prématuré et large, repos compensateur.', ''),
 ('bigeminisme-ventriculaire', 'Bigéminisme ventriculaire', 'une ESV un battement sur deux.', ''),
 ('trigeminisme-ventriculaire', 'Trigéminisme ventriculaire', 'une ESV un battement sur trois.', ''),
 ('esv-doublet', 'Doublet d’ESV', 'deux ESV consécutives.', 'Une salve de 3 ESV est déjà une TV (source : %s, fiche « Tachycardie ventriculaire »).' % SRC_D),
 ('tachycardie-ventriculaire', 'Tachycardie ventriculaire', 'QRS larges, réguliers, plus de 120/min.', ''),
 ('tv-monomorphe-150', 'TV monomorphe à 150/min', 'complexes larges tous semblables.', ''),
 ('tv-monomorphe-220', 'TV monomorphe rapide à 220/min', 'très rapide, aspect sinusoïdal.', ''),
 ('torsade-de-pointes', 'Torsade de pointes', 'complexes larges en fuseaux, QT long.', 'Traitement : sulfate de magnésium 15 %%, 2 g en 1 à 2 minutes si suspicion de torsade en ACR (source : %s, fiche « Arrêt cardiaque de l’adulte »).' % SRC_D),
 ('rythme-idioventriculaire-35', 'Rythme idioventriculaire', 'QRS larges lents, sans onde P.', '')])
C += bloc('Arrêt cardiaque', [
 ('fibrillation-ventriculaire', 'Fibrillation ventriculaire', 'ondulations chaotiques, sans QRS.', 'Choquable : 200 J en biphasique.'),
 ('fv-fine', 'Fibrillation ventriculaire fine', 'petites ondulations irrégulières.', ''),
 ('asystolie', 'Asystolie', 'ligne quasi plate.', 'Non choquable.'),
 ('asystolie-ondes-p', 'Asystolie ventriculaire', 'ondes P seules.', ''),
 ('rythme-agonique-qrs-larges', 'Rythme agonique', 'QRS larges de plus en plus espacés.', '')])
C += bloc('Causes métaboliques, ischémie, froid, stimulation', [
 ('hyperkaliemie-ondes-t', 'Hyperkaliémie : ondes T amples', 'T amples, pointues et symétriques.', 'Hyperkaliémie au-delà de 5,5 mmol/L, sévère au-delà de 7 (source : %s).' % SRC_D),
 ('hyperkaliemie-qrs-larges', 'Hyperkaliémie sévère', 'QRS larges, T pointues, sans onde P.', ''),
 ('hypokaliemie-onde-u', 'Hypokaliémie', 'T aplaties et onde U.', 'Kaliémie inférieure à 3,5 mmol/L (source : %s).' % SRC_D),
 ('sus-decalage-st', 'Sus-décalage du ST', 'ST convexe vers le haut.', ''),
 ('hypothermie-onde-j', 'Hypothermie', 'bradycardie, onde J d’Osborn, tremblements de la ligne de base.', ''),
 ('pacemaker-ventriculaire', 'Stimulation ventriculaire', 'un spike fin devant chaque QRS large.', ''),
 ('rythme-jonctionnel-45', 'Rythme jonctionnel lent', 'QRS fins sans onde P.', '')])
C += bloc('Artefacts', [
 ('artefact-compressions', 'Artefact de massage cardiaque', 'grandes oscillations régulières.', ''),
 ('artefact-mouvement', 'Artefact de mouvement', 'salve irrégulière sur un rythme sinusal.', '')])
C += src('critères de lecture : électrocardiographie classique ; conduites à tenir : %s, protocoles cités.' % SRC_D)
C += '<p>Voir aussi : <a href="#/fiche/lire-un-ecg-pas-a-pas">Lire un ECG pas à pas</a>, <a href="#/rythmes">Entraînement aux rythmes</a>.</p>'

FICHES = [
 dict(id='lire-un-ecg-pas-a-pas', part='technique', category='fiches-techniques', title='Lire un ECG pas à pas', kind='technique', level=2, order=63, html=A),
 dict(id='rythmes-choquables-ou-non', part='technique', category='fiches-techniques', title='Rythmes choquables ou non', kind='technique', level=2, order=64, html=B),
 dict(id='atlas-des-traces-ecg', part='technique', category='fiches-techniques', title='Atlas des tracés ECG', kind='technique', level=2, order=65, html=C)]
d = json.load(open('data/cahier.json', encoding='utf8'))
ids = {f['id'] for f in FICHES}
d['fiches'] = [f for f in d['fiches'] if f['id'] not in ids] + FICHES
json.dump(d, open('data/cahier.json', 'w', encoding='utf8'), ensure_ascii=False)
open('data/cahier.js', 'w', encoding='utf8').write('window.__CAHIER__=' + json.dumps(d, ensure_ascii=False) + ';')
print('3 fiches :', [len(f['html']) for f in FICHES])
