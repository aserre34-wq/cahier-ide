# Role : lot 11 de questions avec tracés ECG simules (entrainement choquable / non choquable et reconnaissance des rythmes), a partir des images de img/ecg (ecg_gen.py, lot 10). Regles de conduite : Application SMURBMPM, fiche « Arrêt cardiaque de l’adulte » et fiches de troubles du rythme. Idempotent.
# Utilise : tools/qlib.py. Appele par : a la main (python3 tools/add_questions_lot11.py) puis bundle.py et make_pwa.py.
from qlib import q, write
E, P, M = 'ecg', 'procedures', 'medicaments'
CL = '=Électrocardiographie classique (tracé simulé)'
AA = 'Arrêt cardiaque de l’adulte'
TH = 'ECG : tracés'
SIM = 'Tracé simulé en dérivation II, 25 mm/s (1 gros carreau = 0,2 s).'
ACR = SIM + ' Patient inconscient, sans respiration normale, sans pouls.'
def r(img, fiche, fid, qu, good, b1, b2, b3, explain, med=False, cas=SIM, cats=None):
    q(fid, TH, cats or [E], fiche, qu, good, b1, b2, b3, explain, med, cas, 'img/ecg/%s.png' % img)
ARR = 'arret-cardiaque-chez-l-adulte'; TR = 'troubles-du-rythme'
# ---- choquable ou non ? ----
CH = 'Choquable : 1 choc de 200 J (biphasique), puis RCP 2 minutes'
NC = 'Non choquable : pas de choc, on poursuit la RCP'
for img, nom, cas, expl in [
 ('fibrillation-ventriculaire', 'fibrillation ventriculaire', ACR, 'Ondulations chaotiques de grande amplitude, sans QRS : FV.'),
 ('fv-fine', 'fibrillation ventriculaire fine', ACR, 'Petites ondulations irrégulières : c’est une FV fine, qu’on ne confond pas avec une asystolie.'),
 ('fv-grossiere-rapide', 'fibrillation ventriculaire rapide', ACR, 'Activité chaotique ample, sans QRS identifiable : FV.'),
 ('tv-monomorphe-150', 'tachycardie ventriculaire sans pouls', ACR, 'QRS larges réguliers. En arrêt cardiaque, la TV sans pouls est choquable.'),
 ('tv-monomorphe-220', 'tachycardie ventriculaire sans pouls', ACR, 'Complexes larges très rapides. TV sans pouls : choquable.'),
 ('torsade-de-pointes-2', 'torsade de pointes sans pouls', ACR, 'Complexes larges en fuseaux : torsade, qui se défibrille si elle est mal tolérée.'),
 ('esv-sur-t-puis-fv', 'FV déclenchée par une ESV tombant sur l’onde T', SIM + ' Patient monitoré, qui perd connaissance au moment où le tracé change. Pas de pouls.', 'Une ESV sur l’onde T a déclenché une FV : choquable.')]:
    r(img, AA, ARR, 'Ce tracé correspond à un patient en arrêt cardiaque. Quelle est la conduite ?', CH, NC, 'Cardioversion synchronisée à 100 J', 'Atropine 3 mg en bolus', 'Rythme : ' + nom + '. ' + expl, cas=cas)
for img, nom, cas, expl in [
 ('asystolie', 'asystolie', ACR, 'Ligne quasi plate, aucune activité électrique.'),
 ('asystolie-ondes-p', 'asystolie ventriculaire avec ondes P', ACR, 'Des ondes P sans QRS : pas d’activité ventriculaire.'),
 ('asystolie-ligne-ondulante', 'asystolie à ligne de base ondulante', ACR, 'Aucun QRS sur une ligne qui ondule seulement. Vérifier les électrodes et changer de dérivation avant de conclure.'),
 ('rythme-sinusal-75', 'activité électrique sans pouls (rythme sinusal)', ACR, 'Un tracé d’allure normale chez un patient sans pouls est une AESP.'),
 ('rythme-sinusal-60', 'activité électrique sans pouls (rythme sinusal)', ACR, 'Tracé organisé sans pouls : AESP.'),
 ('rythme-idioventriculaire-35', 'rythme idioventriculaire lent, donc AESP', ACR, 'QRS larges lents sans pouls : AESP.'),
 ('rythme-agonique-qrs-larges', 'rythme agonique', ACR, 'QRS larges de plus en plus espacés : non choquable.'),
 ('rythme-jonctionnel-45', 'rythme jonctionnel lent sans pouls (AESP)', ACR, 'QRS fins lents sans pouls : AESP.'),
 ('hyperkaliemie-qrs-larges', 'hyperkaliémie sévère sans pouls (AESP)', ACR, 'QRS larges et T pointues sans pouls : AESP, avec une cause curable à traiter.')]:
    r(img, AA, ARR, 'Ce tracé correspond à un patient en arrêt cardiaque. Quelle est la conduite ?', NC, CH, 'Cardioversion synchronisée à 120 J', 'Entraînement électro-systolique à 80/min', 'Rythme : ' + nom + '. ' + expl, cas=cas)
# ---- artefacts ----
r('artefact-compressions', AA, ARR, 'Le scope affiche ces grandes oscillations pendant la RCP. Que représentent-elles ?', 'Les compressions thoraciques, qui masquent le rythme', 'Une FV, donc un choc immédiat', 'Une asystolie', 'Une TV sans pouls', 'Les grandes oscillations régulières suivent la fréquence des compressions. On ne peut pas analyser le rythme sans pause courte.', cas=SIM + ' RCP en cours, compressions continues.')
r('artefact-mouvement', AA, ARR, 'Patient conscient qui bouge et alarme du scope. Que faire devant ce tracé ?', 'Ne pas choquer : regarder le patient et vérifier les électrodes', 'Défibriller à 200 J', 'Débuter la RCP', 'Injecter 1 mg d’épinéphrine', 'Un rythme sinusal est visible de part et d’autre de la salve : artefact de mouvement. Pas de choc devant un patient conscient.', cas=SIM + ' Patient conscient qui parle et s’est retourné.')
r('fv-fine', AA, ARR, 'Que faire devant un tracé presque plat dont les petites ondulations sont irrégulières ?', 'Agrandir le gain et changer de dérivation avant de conclure à une asystolie', 'Conclure à une asystolie sans autre vérification', 'Cardioverser à 50 J en mode synchronisé', 'Entraîner électro-systoliquement à 60/min', 'Les ondulations irrégulières évoquent une FV fine. Il faut éliminer les fausses asystolies : position des électrodes, changement de dérivation.', cas=ACR)
# ---- reconnaissance ----
r('bav-2e-degre-mobitz-2', 'Troubles de la conduction : BAV de haut degré', TR, 'Dans ce BAV2 Mobitz II, que remarque-t-on sur le PR ?', 'Il est constant avant l’onde P bloquée', 'Il s’allonge progressivement avant l’onde P bloquée', 'Il est toujours supérieur à 0,40 s', 'Il n’existe pas, les P sont absentes', 'Dans le Mobitz II, les P sont bloquées de façon brutale avec un PR constant. Dans le Mobitz I, le PR s’allonge puis une P est bloquée.')
r('bav-2e-degre-mobitz-1', CL, TR, 'Quelle particularité du PR caractérise ce bloc ?', 'Il s’allonge de battement en battement jusqu’à une onde P bloquée', 'Il est constant avant la P bloquée', 'Il est inférieur à 0,12 s', 'Il varie sans régularité', 'Mobitz I (Wenckebach) : allongement progressif du PR jusqu’à une P bloquée, puis le cycle recommence.')
r('bav-complet-qrs-fins-40', 'Troubles de la conduction : BAV de haut degré', TR, 'Quel est le diagnostic ?', 'BAV complet à QRS fins', 'Rythme sinusal normal', 'Fibrillation atriale', 'Flutter auriculaire 2:1', 'Les ondes P sont régulières et rapides, les QRS fins sont plus lents et sans lien avec elles : BAV complet à QRS fins, lésion nodale, cadence ventriculaire souvent plus rapide.')
r('pause-sinusale', CL, TR, 'Quelle anomalie observe-t-on sur ce tracé ?', 'Une pause sinusale', 'Une fibrillation atriale', 'Un BAV complet', 'Une extrasystole ventriculaire', 'Le rythme sinusal est interrompu par un silence de plusieurs secondes.')
r('pause-sinusale', 'Troubles de la conduction : BAV de haut degré', TR, 'Quel seuil de pause ventriculaire est un critère de gravité des BAV ?', 'Pauses ventriculaires supérieures à 3 secondes', 'Pauses supérieures à 0,5 seconde', 'Pauses supérieures à 1 seconde', 'Aucune pause n’est un critère de gravité', 'Critères de gravité : mauvaise tolérance, BAV2 type 2, BAV3 à QRS larges ou pauses ventriculaires supérieures à 3 secondes.')
r('fa-lente-70', CL, TR, 'Quel est le rythme de ce tracé ?', 'Fibrillation atriale à cadence ventriculaire lente', 'Rythme sinusal régulier', 'Flutter 2:1', 'BAV complet', 'Les QRS sont irréguliers sans onde P : FA, ici à cadence lente.')
r('flutter-4-1', CL, TR, 'Quelle est la particularité de ce flutter ?', 'Un QRS tous les 4 cycles auriculaires', 'Un QRS à chaque cycle auriculaire', 'Aucun QRS', 'Un QRS tous les 2 cycles', 'Les dents de scie sont régulières, avec un QRS tous les 4 cycles (flutter 4:1).')
r('tachycardie-sinusale-160', CL, TR, 'Une onde P précède chaque QRS à environ 160/min. De quoi s’agit-il ?', 'D’une tachycardie sinusale', 'D’une tachycardie ventriculaire', 'D’une fibrillation atriale', 'D’une tachycardie jonctionnelle', 'Une onde P précède chaque QRS fin, rythme régulier et rapide : tachycardie sinusale.')
r('tachycardie-sinusale-160', 'Troubles du rythme supra-ventriculaire : tachycardies jonctionnelles', TR, 'Quelle fréquence oriente vers une tachycardie jonctionnelle plutôt que sinusale ?', 'Plus de 180/min', 'Plus de 100/min', 'Plus de 120/min', 'Moins de 60/min', 'La tachycardie jonctionnelle dépasse en général 180/min, avec QRS fins et ondes P rétrogrades.')
r('esv-doublet', 'Troubles du rythme ventriculaires : Tachycardie ventriculaire', TR, 'Combien d’ESV consécutives faut-il pour parler de tachycardie ventriculaire ?', '3', '2', '5', '10', 'Une salve de 3 ESV est déjà une TV. Ici, 2 ESV consécutives forment un doublet.')
r('esv-doublet', 'Troubles du rythme ventriculaires : Extrasystoles ventriculaires', TR, 'Quels QRS repère-t-on sur ce tracé en plus du rythme sinusal ?', 'Deux QRS larges prématurés consécutifs', 'Un QRS fin tardif', 'Un spike de pacemaker', 'Une onde delta', 'Un doublet d’ESV : deux QRS larges prématurés qui se suivent.')
r('rythme-sinusal-60', CL, TR, 'Quelle est la fréquence de ce tracé ?', '60/min', '75/min', '100/min', '40/min', 'Deux QRS sont séparés de 5 gros carreaux : 300 / 5 donne 60/min.')
r('tv-monomorphe-150', CL, TR, 'Quelle est la fréquence de cette TV ?', 'Environ 150/min', 'Environ 75/min', 'Environ 220/min', 'Environ 100/min', 'Deux QRS sont séparés de 2 gros carreaux : 300 / 2 donne 150/min.')
r('tv-monomorphe-220', CL, TR, 'Quelle est la fréquence approximative de cette TV ?', 'Environ 220/min', 'Environ 150/min', 'Environ 75/min', 'Environ 300/min', 'Deux QRS sont séparés d’environ 1,35 gros carreau : 300 / 1,35 donne environ 220/min.')
r('tachycardie-jonctionnelle', 'Troubles du rythme supra-ventriculaire : tachycardies jonctionnelles', TR, 'Tachycardie jonctionnelle : que faut-il éviter ?', 'Associer des antiarythmiques et réaliser des manœuvres vagales agressives', 'Mettre en place un monitorage', 'Poser une VVP de bon calibre', 'Réaliser une manœuvre de Valsalva', 'À éviter : associer les antiarythmiques (potentialisation du risque arythmogène) et les manœuvres vagales agressives.')
r('hypokaliemie-onde-u', 'Troubles métaboliques : Hypokaliémie', TR, 'Quels signes ECG l’hypokaliémie peut-elle donner ?', 'Onde T aplatie, QT allongé apparent, onde U, ESV, torsade', 'Ondes T amples pointues symétriques', 'Sus-décalage du ST', 'Onde delta', 'ECG de l’hypokaliémie : onde T aplatie, QT allongé apparent, onde U, ESV, torsade de pointes.')
r('hyperkaliemie-ondes-t', 'Troubles métaboliques : Hyperkaliémie', TR, 'Le chlorure de calcium est contre-indiqué dans l’hyperkaliémie dans quel cas ?', 'Si le patient prend des digitaliques ou chez un greffé cardiaque', 'Si le patient est diabétique', 'Si le patient est âgé', 'Si le patient est asthmatique', 'Le chlorure de calcium 1 g en IVL est contre-indiqué si le patient prend des digitaliques et chez les greffés cardiaques.', True)
r('hypothermie-onde-j', 'Hypothermie accidentelle', 'hypothermie', 'Quels signes ECG évoquent l’hypothermie ?', 'Bradycardie, onde J d’Osborn et tremblements de la ligne de base', 'Ondes T pointues et amples', 'Sus-décalage du ST', 'PR court et onde delta', 'L’hypothermie donne bradycardie, onde J d’Osborn, et trémulations de la ligne de base liées au frisson.')
r('pacemaker-ventriculaire', 'Aimant', 'aimant', 'Sur un patient stimulé, que signale le spike devant chaque QRS large ?', 'Une stimulation ventriculaire par pacemaker', 'Une FV', 'Une onde delta', 'Un artefact de compression', 'Le spike fin est l’impulsion du stimulateur. Chaque spike est suivi d’un QRS large.')
r('preexcitation-onde-delta', 'Troubles du rythme supra-ventriculaire : tachycardies jonctionnelles', TR, 'PR court et onde delta : à quoi correspond cet aspect de base ?', 'Un syndrome de Wolff-Parkinson-White', 'Une hypothermie', 'Un BAV du 1er degré', 'Une hypokaliémie', 'Un PR court avec onde delta évoque un WPW (préexcitation).')
write(11)
