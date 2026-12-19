# Role : reconstruit la fiche "therapies-electriques-cardiaques" (mise en page structuree, pas a pas LP 15 et LP 35 avec captures).
# Utilise : data/cahier.json et data/cahier.js ; contenus : cahier (04/12/2026) et "Application SMURBMPM" (fiches Defibrillation, Cardioversion, EES).
# Appele par : a la main (python3 tools/patch_therapies.py) puis bundle.py et make_pwa.py. Idempotent.
import json
def shot(n, alt):
    return f'<p class="shot"><img src="img/lp35/{n}.jpg" alt="{alt}" loading="lazy"/></p>'
def steps(items):
    out = ''
    for t, img, alt in items:
        out += '<li><p>' + t + '</p>' + (shot(img, alt) if img else '') + '</li>'
    return '<ol class="steps">' + out + '</ol>'
def dev(name, cls, body):
    return f'<div class="dev {cls}"><div class="dev-t">{name}</div>{body}</div>'

def gal(title, items):
    # galerie d'illustrations (images du Drupal) : items = (fichier, legende)
    f = ''.join(f'<figure><img src="img/pose/{n}.jpg" alt="{c}" loading="lazy"/><figcaption>{c}</figcaption></figure>' for n, c in items)
    return f'<div class="galt">{title}</div><div class="gal">{f}</div>'
h = ''
h += '<p><u>Définition :</u> Les thérapies électriques cardiaques regroupent les interventions qui utilisent un courant électrique pour rétablir, contrôler ou suppléer l’activité électrique du cœur.</p>'
h += ('<table class="recap"><thead><tr><th>Technique</th><th>Mode</th><th>Indications</th><th>Énergie</th></tr></thead><tbody>'
 '<tr><td><a href="#/fiche/therapies-electriques-cardiaques/défibrillation-manuelle">Défibrillation</a></td><td>Non synchronisé</td><td>FV, TV sans pouls ou mal supportée, torsade de pointes mal supportée</td><td>200 J biphasique, 360 J monophasique, 4 J/kg chez l’enfant</td></tr>'
 '<tr><td><a href="#/fiche/therapies-electriques-cardiaques/double-défibrillation-séquentielle">Double défibrillation</a></td><td>Non synchronisé, 2 appareils</td><td>FV réfractaire (après au moins 3 chocs)</td><td>200 J sur chaque appareil</td></tr>'
 '<tr><td><a href="#/fiche/therapies-electriques-cardiaques/cardioversion-électrique">Cardioversion</a></td><td>Synchronisé sur l’onde R</td><td>FA, flutter, TV avec pouls, mal tolérés</td><td>50 à 150 J selon le rythme, puis augmenter</td></tr>'
 '<tr><td><a href="#/fiche/therapies-electriques-cardiaques/électro-entraînement-systolique-stimulation-cardiaque-externe">Entraînement électro-systolique</a></td><td>Stimulation à la demande</td><td>Bradycardie sévère, BAV de haut degré, asystolie imminente</td><td>Fréquence 60 à 80 bpm, intensité à partir de 50 mA</td></tr>'
 '</tbody></table>')

# Defibrillation
h += '<h3 id="défibrillation-manuelle">Défibrillation manuelle</h3>'
h += '<p>Choc électrique externe transthoracique, non synchronisé et à haute énergie. Il dépolarise en même temps la majorité des fibres myocardiques, pour que le nœud sinusal reprenne le contrôle du rythme. Objectif : restaurer un rythme organisé et perfusant.</p>'
h += '<p><b>Indications :</b> fibrillation ventriculaire, tachycardie ventriculaire sans pouls ou mal supportée, torsade de pointes mal supportée.</p>'
h += '<h4>Mise en place</h4><ul>'\
 '<li>Oxygénothérapie au MHC si activité circulatoire. BAVU si RCP.</li>'\
 '<li>Électrodes auto-adhésives adaptées au patient (adulte ou pédiatrique). Si palettes : les enduire de gel.</li>'\
 '<li>Position antéro-latérale : 1<sup>re</sup> électrode sous la moitié externe de la clavicule droite, au-dessus du pectoral droit. 2<sup>e</sup> électrode à l’apex du cœur, sur la ligne médio-axillaire gauche (V6).</li>'\
 '<li>Position antéro-postérieure : 1<sup>re</sup> électrode sous le pectoral gauche, grand axe horizontal. 2<sup>e</sup> entre la scapula gauche et le rachis. Indiquée à partir du 4<sup>e</sup> choc si un seul défibrillateur est disponible.</li>'\
 '<li>Énergie : 200 J si biphasique, 360 J si monophasique, 4 J/kg chez l’enfant.</li>'\
 '<li>Déclencher si possible en expiration du patient, s’il a une activité circulatoire. Puis reprendre la RCP si arrêt cardiaque.</li></ul>'
h += gal('Position antéro-latérale (par défaut)', [('al-homme','Homme'),('al-femme','Femme'),('al-enfant','Enfant de plus de 30 kg : comme l’adulte')])
h += gal('Position antéro-postérieure', [('ap-homme-face','Homme, face'),('ap-homme-dos','Homme, dos'),('ap-femme-face','Femme, face'),('ap-femme-dos','Femme, dos'),('ap-enfant-face','Enfant de moins de 30 kg, face'),('ap-enfant-dos','Enfant de moins de 30 kg, dos'),('ap-bebe-face','Bébé, face'),('ap-bebe-dos','Bébé, dos')])
h += dev('Sur LP 15', 'lp15', '<ol class="steps"><li><p>Allumer l’appareil : bouton « MARCHE ».</p></li><li><p>Placer les électrodes Quik-Combo® : une sous la clavicule droite, une sous l’aisselle gauche (ou antéro-postérieure si besoin).</p></li><li><p>Sélectionner le mode « Palettes » sur le tracé électrique.</p></li><li><p>Analyser le rythme. Si FV ou TV sans pouls confirmée, le choc est indiqué.</p></li><li><p>Débuter un MCE si ce n’est pas déjà fait.</p></li><li><p>Sélectionner l’énergie : biphasique 200 J.</p></li><li><p>Appuyer sur CHARGE. Continuer le MCE pendant la charge (environ 5 secondes pour 200 J).</p></li><li><p>Annoncer « Éloignez-vous ! » et vérifier qu’aucun contact n’existe.</p></li><li><p>Appuyer sur CHOC (bouton rouge).</p></li><li><p>Reprendre aussitôt le massage. Nouvelle analyse après 2 minutes.</p></li></ol><p class="fig"><img src="img/image59.jpg" alt="LIFEPAK 15 : défibrillation" loading="lazy"/></p>')
h += dev('Sur LP 35 (écran tactile)', 'lp35', steps([
 ('Sélectionner « THÉRAPIE » sur l’écran pour passer en mode manuel.', 'defib1', 'LP 35 : bouton THERAPY en bas à droite'),
 ('Le mode par défaut de THÉRAPIE est la défibrillation. Vérifier l’énergie voulue, ou la régler avec les flèches haut et bas ou la molette de l’écran.', 'defib2', 'LP 35 : mode DEFIB et sélecteur d’énergie'),
 ('Appuyer sur CHARGE. Une zone jaune apparaît sur le sélecteur d’énergie et une tonalité montante retentit.', 'defib3', 'LP 35 : charge en cours'),
 ('Quand le défibrillateur est chargé, l’énergie disponible s’affiche, le bouton de choc clignote et le message « APPUYER POUR DÉLIVRER LE CHOC » apparaît.', 'defib4', 'LP 35 : PUSH SHOCK'),
 ('Vérifier que tout le monde, opérateur compris, est à l’écart du patient, du brancard, du lit et de tout équipement relié au patient.', None, ''),
 ('Confirmer que le rythme nécessite une défibrillation. Vérifier l’énergie disponible.', None, ''),
 ('Appuyer sur le bouton de choc du clavier. Le message « ÉNERGIE DÉLIVRÉE » s’affiche et le compteur de chocs, en haut à gauche de l’écran, augmente de 1.', 'defib5', 'LP 35 : Energy Delivered'),
]) + '<p><b>Désarmer :</b> appuyer sur la molette de sélection (Speed Dial). Le défibrillateur se désarme seul au bout de 60 secondes sans choc, ou si l’énergie est modifiée après le début de la charge. Appuyer sur PACING interrompt la défibrillation et désarme l’appareil.</p>')
h += '<h4>À savoir</h4><ul>'\
 '<li>Chez un patient conscient, réaliser une sédation procédurale.</li>'\
 '<li>Si pacemaker : électrodes à 10 à 15 cm du boîtier.</li>'\
 '<li>Temps de charge à 200 J : environ 5 secondes sur le LP 15, 7 secondes sur le DT 7. Le DT 7 se désarme au bout de 18 secondes.</li></ul>'
h += '<h4>À éviter</h4><ul>'\
 '<li>Électrodes sur un timbre de trinitrine : risque de lésions cutanées importantes.</li>'\
 '<li>Défibrillation sur un thorax ou un sol mouillé.</li>'\
 '<li>Défibrillation d’un patient posé sur une structure métallique.</li></ul>'
h += '<h4>Défibrillation monophasique et biphasique</h4>'\
 '<div class="cmp"><div><b>Monophasique</b><p>Le courant va dans un seul sens entre les deux électrodes. Il faut plus d’énergie, car une partie se perd dans les tissus thoraciques. En général 360 J par choc. Ces appareils ont été remplacés par les biphasiques.</p></div>'\
 '<div><b>Biphasique</b><p>Le courant passe dans un sens, puis dans l’autre pendant la même décharge. Plus efficace avec moins d’énergie. Moins de lésions myocardiques, moins de brûlures cutanées et moins de consommation de batterie.</p></div></div>'

# Double defibrillation
h += '<h3 id="double-défibrillation-séquentielle">Double défibrillation séquentielle</h3>'
h += '<p>Deux chocs quasi simultanés délivrés par deux défibrillateurs distincts, avec deux paires d’électrodes placées différemment. Elle augmente la surface de myocarde couverte et abaisse l’impédance transthoracique.</p>'
h += '<p><b>Indication :</b> fibrillation ventriculaire réfractaire, persistante après au moins 3 chocs externes conventionnels. Technique d’exception, non recommandée en routine.</p>'
h += gal('Deux défibrillateurs, deux paires d’électrodes', [('double','DEF 1 et DEF 2 : une paire par appareil')])
h += dev('En pratique au BMPM', 'bmpm', '<ol class="steps">'
 '<li><p>Placer 4 électrodes : antéro-latéral par le VSAV, antéro-postérieur par l’AR.</p></li>'
 '<li><p>Remplacer le DT 7 du VSAV (mode DSA) par le DT 7 médicalisé de l’AR, sur les électrodes antéro-latérales.</p></li>'
 '<li><p>Poser les électrodes du LP 15 en antéro-postérieur. Placer la plaque dorsale du LUCAS 3 lors d’un relais de masseur, en suspendant le MCE le moins possible.</p></li>'
 '<li><p>15 secondes avant la fin du cycle de massage et avant l’analyse : charger les deux défibrillateurs à 200 J.</p></li>'
 '<li><p>Le même opérateur choque avec les deux appareils, l’un après l’autre, à moins d’une seconde d’intervalle.</p></li>'
 '<li><p>Reprendre immédiatement le massage. Analyser le rythme après 2 minutes.</p></li>'
 '<li><p>Poursuivre la double défibrillation pour les chocs suivants, jusqu’au RACS ou à l’arrêt de la RCP.</p></li></ol>'
 '<p class="warn">Cette technique demande un entraînement en simulation. Ne pas la tenter sans y être à l’aise.</p>')

# Cardioversion
h += '<h3 id="cardioversion-électrique">Cardioversion électrique</h3>'
h += '<p>Technique proche de la défibrillation, mais en mode synchronisé. Le choc est délivré sur l’onde R pour éviter de déclencher une FV. Objectif : réinitialiser un rythme sinusal stable.</p>'
h += '<p><b>Indications :</b> fibrillation auriculaire, flutter auriculaire avec signes de choc, tachycardie ventriculaire avec pouls. Le plus souvent sous sédation.</p>'
h += '<h4>Mise en place</h4><ul>'\
 '<li>Oxygénothérapie au MHC si le patient est en choc.</li>'\
 '<li>Électrodes auto-adhésives en antéro-latéral (mêmes repères que pour la défibrillation).</li>'\
 '<li>Énergie initiale : TSV mal tolérée 50 à 100 J, TV monomorphe avec pouls 100 à 150 J, FA mal tolérée 120 J. Si échec : 100, puis 150, puis 200 J.</li></ul>'
h += gal('Position antéro-latérale', [('al-homme','Homme'),('al-femme','Femme')])
h += dev('Sur LP 15', 'lp15', '<ol class="steps"><li><p>Sélectionner le mode « Palettes » sur le tracé électrique.</p></li><li><p>Appuyer sur SYNC : des marques « ▲ » apparaissent sur chaque onde R.</p></li><li><p>Choisir l’énergie initiale (voir ci-dessus).</p></li><li><p>Appuyer sur CHARGE.</p></li><li><p>Vérifier la sécurité : personne ne touche le patient.</p></li><li><p>Quand « SYNC READY » s’affiche, appuyer sur CHOC et RESTER appuyé jusqu’au choc.</p></li></ol>')
h += dev('Sur LP 35 (écran tactile)', 'lp35', steps([
 ('Sélectionner « THÉRAPIE » sur l’écran pour passer en mode manuel.', 'sync1', 'LP 35 : bouton THERAPY'),
 ('Appuyer sur le mode SYNC.', 'sync2', 'LP 35 : onglet SYNC'),
 ('Des marques « ▲ » apparaissent sur chaque onde R. Vérifier qu’elles sont bien placées.', 'sync3', 'LP 35 : marqueurs de synchronisation sur les ondes R'),
 ('Choisir l’énergie initiale (voir ci-dessus).', None, ''),
 ('Appuyer sur CHARGE. Une tonalité montante retentit et un cercle jaune montre l’énergie accumulée.', 'sync4', 'LP 35 : charge en mode SYNC'),
 ('Quand l’appareil est chargé, l’écran affiche l’énergie et « MAINTENIR LE BOUTON DE CHOC ENFONCÉ ».', None, ''),
 ('Vérifier que tout le monde est à l’écart du patient, du lit, du brancard et de tout équipement relié au patient.', None, ''),
 ('Quand « SYNC READY » s’affiche, appuyer sur CHOC et RESTER appuyé jusqu’au message « ÉNERGIE DÉLIVRÉE ». Relâcher alors le bouton.', None, ''),
]) + '<p><b>Désarmer :</b> appuyer sur la molette de sélection (Speed Dial).</p>')
h += '<h4>Après le choc</h4><ul>'\
 '<li>Réévaluer tout de suite le rythme et le pouls.</li>'\
 '<li>Un choc délivré hors de l’onde R expose à une FV.</li>'\
 '<li>Le mode SYNC est quitté après chaque choc (noté pour le LP 15 dans l’Application SMURBMPM). Pour un second choc : réappuyer sur SYNC, revérifier les marqueurs, ajuster l’énergie, recharger.</li>'\
 '<li>Si échec : augmenter l’énergie.</li>'\
 '<li>Si la TV dégénère en FV ou si le pouls disparaît : désactiver SYNC et défibriller en mode asynchrone avec RCP (<a href="#/fiche/arret-cardiaque-chez-l-adulte">Arrêt cardiaque de l’adulte</a>).</li></ul>'
h += '<h4>À savoir</h4><ul><li>Chez un patient conscient, réaliser une sédation procédurale.</li><li>Le défibrillateur se désarme seul au bout de 60 secondes sans choc, ou si l’énergie est modifiée après le début de la charge (LP 15 comme LP 35).</li></ul>'

# EES
h += '<h3 id="électro-entraînement-systolique-stimulation-cardiaque-externe">Électro-entraînement systolique (stimulation cardiaque externe)</h3>'
h += '<p>Impulsions électriques répétées à travers la paroi thoracique, pour provoquer des contractions cardiaques quand la conduction propre du cœur est défaillante. Objectif : maintenir un rythme minimal efficace jusqu’à la prise en charge définitive.</p>'
h += '<p><b>Indications :</b> dysfonction sino-auriculaire (pauses sinusales, bloc sino-auriculaire), bradycardie jonctionnelle, BAV de haut degré, bradycardie sévère, asystolie imminente.</p>'
h += '<h4>Matériel et électrodes</h4><ul>'\
 '<li>Moniteur défibrillateur (LP 15, LP 35 ou autre), câble de thérapie, électrodes Quik-Combo®.</li>'\
 '<li>Antéro-latéral : 1<sup>re</sup> électrode sous la moitié externe de la clavicule droite, 2<sup>e</sup> à l’apex (V6). Elles doivent coller entièrement à la peau, avec plus de 2,5 cm entre elles.</li>'\
 '<li>Antéro-postérieur : 1<sup>re</sup> sous le pectoral gauche, 2<sup>e</sup> entre la scapula gauche et le rachis.</li>'\
 '<li>Porteur d’un défibrillateur implanté : position antéro-latérale. Porteur d’un stimulateur implanté : électrodes à distance du boîtier.</li></ul>'
h += gal('Positions des électrodes', [('al-homme','Antéro-latérale'),('ap-homme-face','Antéro-postérieure, face'),('ap-homme-dos','Antéro-postérieure, dos')])
h += '<h4>Réglages</h4><ul>'\
 '<li>Après une éventuelle sédation ou analgésie. Mode à la demande (sur le LP 15, touche SYNC).</li>'\
 '<li>Inefficacité circulatoire : intensité maximale d’emblée.</li>'\
 '<li>Patient conscient : fréquence initiale 60 à 80 bpm. Seuil initial 50 mA, augmenter de 10 en 10 jusqu’à ce que chaque spike soit suivi d’un QRS.</li>'\
 '<li>Mauvaise tolérance : sédation.</li></ul>'
h += dev('Sur LP 15', 'lp15', '<ol class="steps"><li><p>Allumer l’appareil : bouton « MARCHE ».</p></li><li><p>Placer les électrodes Quik-Combo® : une sous la clavicule droite, une sous l’aisselle gauche (ou antéro-postérieure si besoin).</p></li><li><p>Sélectionner le mode « STIMUL » sur le LP.</p></li><li><p>Régler la fréquence en cliquant sur « FRÉQ ».</p></li><li><p>Régler l’intensité en cliquant sur « COURANT » : l’augmenter progressivement jusqu’à ce que chaque spike soit suivi d’un QRS élargi. Augmenter de 10 en 10 mA. Vérifier la capture mécanique avec le pouls carotidien.</p></li><li><p>Surveiller la tolérance (douleur, agitation).</p></li><li><p>Maintenir jusqu’à la récupération d’un rythme spontané ou jusqu’au relais hospitalier.</p></li></ol>')
h += dev('Sur LP 35 (écran tactile)', 'lp35', steps([
 ('Sélectionner « THÉRAPIE » sur l’écran pour passer en mode manuel.', 'ees1', 'LP 35 : bouton THERAPY'),
 ('Appuyer sur « PACING ».', 'ees2', 'LP 35 : onglet PACING'),
 ('Le panneau de commande apparaît.', 'ees3', 'LP 35 : panneau de stimulation'),
 ('Observer le rythme ECG. En mode « à la demande », un marqueur triangulaire doit apparaître vers le milieu de chaque QRS. S’il manque ou s’il tombe au mauvais endroit (sur l’onde T par exemple), choisir une autre dérivation sur le canal 1 et ajuster l’amplitude de l’ECG. En cas d’artéfacts, vérifier que les électrodes adhèrent bien à une peau propre, sèche et sans poils. Les marqueurs ne s’affichent pas en mode « hors demande ».', 'ees4', 'LP 35 : marqueurs de détection sur les QRS'),
 ('Régler la FRÉQUENCE avec les flèches haut et bas ou la molette de l’écran. Plage : 40 à 170 bpm.', 'ees5', 'LP 35 : réglage de la fréquence'),
 ('Si le courant par défaut est à zéro, augmenter le COURANT pour démarrer la stimulation. Plage : 0 à 200 mA.', 'ees6', 'LP 35 : réglage du courant'),
 ('Fréquence et courant restent modifiables, mais la stimulation ne démarre qu’après appui sur START.', 'ees7', 'LP 35 : bouton START'),
 ('Augmenter le courant jusqu’à ce que chaque spike soit suivi d’un QRS élargi, puis d’une onde T ample et large.', 'ees8', 'LP 35 : spikes suivis de QRS élargis'),
 ('Chercher le pouls et contrôler la pression artérielle.', None, ''),
 ('Pour interrompre un instant la stimulation et voir le rythme propre du patient, maintenir appuyé le bouton « Pause ». La stimulation passe à 25 % de la fréquence réglée. Si une imprimante est connectée, l’ECG s’imprime pendant la pause. Relâcher pour reprendre.', 'ees9', 'LP 35 : bouton Pause'),
]) + '<p><b>Attention :</b> les boutons de l’écran tactile ne restent enfoncés que 15 secondes. Pour une pause plus longue, utiliser la molette de sélection (Speed Dial) pour choisir « Pause » et la maintenir.</p>')
h += '<h4>Surveillance et à savoir</h4><ul>'\
 '<li>Toujours sous contrôle électrocardioscopique.</li>'\
 '<li>La contraction synchrone du pectoral est habituelle et peut être douloureuse. Une faible intensité la diminue. Une sédation est parfois nécessaire.</li>'\
 '<li>Le risque de brûlure est non négligeable.</li></ul>'
h += '<p class="src">Sources : Cahier de bonnes pratiques et recommandations IDE du BMPM (LP 15) ; Application SMURBMPM, fiches Défibrillation, Cardioversion et Entraînement électro-systolique (LP 35, captures d’écran).</p>'

for fn in ('data/cahier.json',):
    d = json.load(open(fn, encoding='utf8'))
    f = [x for x in d['fiches'] if x['id'] == 'therapies-electriques-cardiaques'][0]
    f['html'] = h
    json.dump(d, open(fn, 'w', encoding='utf8'), ensure_ascii=False)
    open('data/cahier.js', 'w', encoding='utf8').write('window.__CAHIER__=' + json.dumps(d, ensure_ascii=False) + ';')
print(len(h))
