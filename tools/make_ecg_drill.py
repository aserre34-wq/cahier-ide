# Role : ecrit data/ecg-drill.js (window.__ECGDRILL__), la liste des tracés de l'entrainement "choquable ou non ?" avec pour chacun le rythme, la categorie (choc / nonchoc / artefact), le contexte et l'explication. Les regles de conduite viennent de la fiche « Arrêt cardiaque de l'adulte » de l'Application SMURBMPM.
# Utilise : img/ecg/*.png (voir ecg_gen.py). Appele par : a la main (python3 tools/make_ecg_drill.py) ; lu par js/study.js (renderRythmes).
import json, os
ACR = 'Patient inconscient, sans respiration normale, sans pouls. Électrodes posées, analyse du rythme.'
CH = ('choc', 'Rythme choquable : 1 choc (200 J en biphasique), puis reprise immédiate de la RCP pendant 2 min avant la nouvelle analyse.')
NC = ('nonchoc', 'Rythme non choquable : pas de choc. On poursuit la RCP et on vérifie le pouls toutes les 2 min.')
D = []
def a(img, rythme, cat, expl, cas=ACR):
    assert os.path.exists('img/ecg/%s.png' % img), img
    D.append(dict(img='img/ecg/%s.png' % img, rythme=rythme, cat=cat[0], cas=cas, expl=expl + ' ' + cat[1]))
# --- choquables ---
a('fibrillation-ventriculaire', 'Fibrillation ventriculaire (grossière)', CH, 'Ondulations rapides, anarchiques, de grande amplitude, sans QRS identifiable.')
a('fv-grossiere-rapide', 'Fibrillation ventriculaire (grossière, rapide)', CH, 'Activité chaotique ample, sans QRS ni onde P : c’est une FV.')
a('fv-fine', 'Fibrillation ventriculaire fine', CH, 'Les ondulations sont de faible amplitude mais restent irrégulières et chaotiques : ce n’est pas une asystolie. Agrandir le gain ou changer de dérivation aide à ne pas la prendre pour une asystolie.')
a('tachycardie-ventriculaire', 'Tachycardie ventriculaire', CH, 'QRS larges, réguliers, à environ 180/min. En ACR, la TV sans pouls se traite comme une FV.')
a('tv-monomorphe-150', 'Tachycardie ventriculaire monomorphe (150/min)', CH, 'QRS larges et réguliers, sans onde P. TV sans pouls : même prise en charge que la FV.')
a('tv-monomorphe-220', 'Tachycardie ventriculaire monomorphe rapide (220/min)', CH, 'Complexes larges très rapides, d’aspect sinusoïdal. TV sans pouls : rythme choquable.')
a('torsade-de-pointes', 'Torsade de pointes', CH, 'Complexes larges dont l’amplitude varie en « fuseau ». Torsade sans pouls : rythme choquable.')
a('torsade-de-pointes-2', 'Torsade de pointes', CH, 'Pointes qui se « tordent » autour de la ligne de base, amplitude en fuseaux. Rythme choquable en cas d’arrêt cardiaque.')
a('esv-sur-t-puis-fv', 'ESV sur l’onde T (phénomène R/T) qui déclenche une FV', CH, 'Un rythme sinusal, puis une extrasystole ventriculaire tombant sur l’onde T, puis une fibrillation ventriculaire.', 'Patient monitoré, qui perd connaissance au moment où le tracé change. Pas de pouls.')
# --- non choquables ---
a('asystolie', 'Asystolie', NC, 'Ligne quasi plate : aucune activité électrique.')
a('asystolie-ondes-p', 'Asystolie ventriculaire (ondes P isolées)', NC, 'Des ondes P persistent mais aucun QRS ne les suit : il n’y a pas d’activité ventriculaire.')
a('asystolie-ligne-ondulante', 'Asystolie (ligne de base ondulante)', NC, 'La ligne de base ondule doucement, sans complexe QRS : asystolie. Vérifier câbles et dérivations avant de conclure.')
a('rythme-sinusal-75', 'Rythme sinusal organisé : activité électrique sans pouls (AESP)', NC, 'Le tracé a l’air normal, mais le patient n’a pas de pouls : c’est une AESP. Il faut rechercher une cause curable.')
a('bradycardie-sinusale-45', 'Bradycardie sinusale chez un patient sans pouls (AESP)', NC, 'Tracé organisé et lent, sans pouls : AESP.')
a('rythme-idioventriculaire-35', 'Rythme idioventriculaire lent', NC, 'QRS larges, lents (environ 35/min), sans onde P. Chez un patient sans pouls : AESP.')
a('rythme-agonique-qrs-larges', 'Rythme agonique (QRS larges, de plus en plus espacés)', NC, 'QRS larges, lents et irréguliers : rythme agonique, de très mauvais pronostic.')
a('rythme-jonctionnel-45', 'Rythme jonctionnel lent', NC, 'QRS fins sans onde P, à environ 45/min. Chez un patient sans pouls : AESP.')
a('bav-complet', 'BAV complet', NC, 'Ondes P régulières sans lien avec les QRS lents. Chez un patient sans pouls : AESP.')
a('hyperkaliemie-qrs-larges', 'Hyperkaliémie sévère (QRS larges, T amples)', NC, 'QRS élargis, ondes T amples et pointues, sans onde P : évoque une hyperkaliémie sévère. Rechercher cette cause curable.')
a('rythme-sinusal-60', 'Rythme sinusal organisé : AESP', NC, 'Rythme sinusal à 60/min sans pouls : activité électrique sans pouls.')
# --- artefacts ---
a('artefact-compressions', 'Artefact des compressions thoraciques', ('artefact', 'Pas de choc sur ce tracé : on ne peut pas analyser le rythme pendant les compressions. On fait une courte pause pour l’analyse, puis on décide.'), 'Les grandes oscillations régulières à environ 110/min correspondent aux compressions thoraciques. Elles masquent le rythme.', 'RCP en cours : le massage cardiaque est réalisé en continu pendant l’enregistrement.')
a('artefact-mouvement', 'Artefact de mouvement sur rythme sinusal', ('artefact', 'Pas de choc : on regarde le patient et on vérifie les électrodes avant toute décision.'), 'Un rythme sinusal normal est visible de part et d’autre de la salve : c’est un mouvement du patient ou des électrodes qui bouge, pas une FV.', 'Patient conscient qui parle, qui s’est retourné sur le brancard. L’alarme du scope retentit.')
json.dump(D, open('data/ecg-drill.js', 'w', encoding='utf8'), ensure_ascii=False)
s = 'window.__ECGDRILL__=' + json.dumps(D, ensure_ascii=False) + ';'
open('data/ecg-drill.js', 'w', encoding='utf8').write(s)
print(len(D), 'tracés')
