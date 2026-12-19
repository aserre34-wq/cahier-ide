# Role : reconstruit les fiches "Combat Gauze" et "Pansement thoracique a valve" (sections claires, pas a pas numerote, illustrations).
# Utilise : data/cahier.json et data/cahier.js ; contenus : "Application SMURBMPM" (nodes 219 et 227, reference) completes par le cahier du 04/12/2026 ;
#           images : img/qc/ (7 illustrations du Drupal pour la Combat Gauze ; la fiche thoracique n'en a aucune sur le Drupal).
# Appele par : a la main (python3 tools/patch_pansements.py) puis bundle.py et make_pwa.py. Idempotent.
import json
def shot(n, alt): return f'<p class="shot"><img src="img/qc/{n}.jpg" alt="{alt}" loading="lazy"/></p>'
def steps(items):
    return '<ol class="steps">' + ''.join('<li><p>' + t + '</p>' + (shot(i, a) if i else '') + '</li>' for t, i, a in items) + '</ol>'
def ul(items): return '<ul>' + ''.join(f'<li><p>{t}</p></li>' for t in items) + '</ul>'

# ---------- QuikClot Combat Gauze ----------
q = '<p>Pansement hémostatique : bandes tissées imprégnées de micro-granules minéraux de kaolin. Au contact du sang, elles activent la coagulation (facteur XII), obstruent la plaie et arrêtent le saignement. Le but du packing est de contrôler une hémorragie en comblant une plaie profonde par compression.</p>'
q += '<h3 id="indication">Indication</h3><p>Hémorragie externe grave, quand la compression manuelle continue est inefficace ou impossible et que le siège est incompatible avec un garrot : cou, pli de l’aine, creux axillaire, abdomen.</p>'
q += '<h3 id="contre-indications">Contre-indications</h3>' + ul(['Boîte crânienne.', 'Plaies thoraciques (en particulier avec communication pleurale).', 'Plaies abdominales, plaies avec organes exposés (intestin, viscères).', 'Blessures oculaires ou des voies respiratoires supérieures.'])
q += '<h3 id="materiel">Matériel</h3>' + ul(['Paire de gants.', 'Sachet contenant une gaze pliée en accordéon.']) + shot('qc-materiel', 'Gaze hémostatique pliée en accordéon dans son sachet')
q += '<h3 id="mise-en-place">Mise en place</h3>'
q += '<p class="warn">Avant tout : compression directe à la main, immédiate. Elle reste quasi permanente pendant toute la procédure. Si possible, compression à distance en même temps.</p>'
q += steps([
 ('Nettoyer la plaie avec des compresses ou la main gantée, pour évacuer les débris et assécher au maximum le saignement.', None, ''),
 ('Ouvrir le sachet en le déchirant à partir de l’encoche prévue.', 'qc-1', 'Déchirer le sachet à partir de l’encoche'),
 ('Retirer la gaze de son emballage.', 'qc-2', 'Sortir la gaze du sachet'),
 ('Mécher la totalité de la plaie pour réaliser un packing compressif. Placer le surplus dessus. Garder une compression d’un ou plusieurs doigts entre chaque mouvement d’insertion.', 'qc-3', 'Mécher la plaie avec la gaze'),
 ('Faire un tampon compact, bien enfoncé dans la plaie, au contact direct de la source du saignement. Ajouter du packing si besoin pour pouvoir comprimer correctement.', 'qc-4', 'Tampon compact au contact du saignement'),
 ('Comprimer au moins 3 minutes, et jusqu’à l’arrêt du saignement.', 'qc-5', 'Compression de 3 minutes minimum'),
 ('Saignement arrêté : laisser la gaze en place et réaliser si possible un bandage avec un pansement compressif d’urgence, pour maintenir la gaze et la pression.', 'qc-6', 'Bandage compressif par-dessus la gaze'),
])
q += '<h3 id="a-savoir">À savoir</h3>' + ul([
 'Noter le nombre de pansements hémostatiques utilisés, l’heure de pose et leur localisation.',
 '<b>Une fois en place, ne jamais retirer le pansement hémostatique de la plaie.</b>',
 'L’efficacité vient de la combinaison de la compression mécanique et de l’action chimique de la bande.',
 'Si la longueur de bande ne suffit pas d’emblée, ajouter une 2<sup>e</sup> bande pour combler la cavité.',
 'Saignement toujours actif après 3 minutes : ajouter par-dessus une autre bande hémostatique et comprimer à nouveau au moins 3 minutes. Le paquet de gaze est peut-être insuffisant pour boucher la plaie.',
 'Si vous ne pouvez pas comprimer vous-même (nombreuses victimes), demander à un témoin de le faire.',
 'Surveiller très régulièrement l’efficacité du packing et toute reprise d’un saignement actif.'])
q += '<h3 id="a-eviter">À éviter</h3>' + ul([
 'Corps étranger dans la plaie : pas de gaze hémostatique, sa mise en place peut aggraver la lésion et le saignement en mobilisant le corps étranger.',
 'Attention au préjudice esthétique possible (plaies de la face notamment).'])
q += '<p class="src">Sources : Application SMURBMPM (pansement hémostatique type QuikClot® Combat Gauze), complétée par le Cahier de bonnes pratiques et recommandations IDE du BMPM (compression directe, contre-indications oculaires et organes exposés, surveillance).</p>'

# ---------- Pansement thoracique a valve ----------
t = '<p>Dispositif médical non occlusif (DMNO) destiné à protéger une plaie pénétrante du thorax. Plusieurs modèles existent, le principe reste le même.</p>'
t += '<h3 id="indications">Indications</h3><p>Plaie pénétrante thoracique, soufflante ou non, de dimension limitée :</p>' + ul(['plaie par balle ;', 'plaie par arme blanche ;', 'plaie par fragmentation.']) + '<p>Pneumothorax ouvert traumatique, ou risque de pneumothorax sous tension secondaire à une plaie thoracique ouverte.</p>'
t += '<h3 id="objectif">Objectif</h3><p>L’air entré dans la cavité pleurale ne peut pas ressortir à l’expiration. Il limite l’inflation du poumon et abîme la mécanique ventilatoire. La valve anti-retour, unique ou multiple, empêche l’air d’entrer par la plaie et lui permet de ressortir. Cela évite un pneumothorax compressif.</p>'
t += '<h3 id="contre-indications">Contre-indications</h3>' + ul(['Plaie thoracique fermée ou pneumothorax fermé.', 'Plaies multiples ou très irrégulières, qui empêchent une bonne adhérence.', 'Arrêt cardiorespiratoire avancé : priorité à la RCP et à la ventilation.', 'Zone trop humide ou ensanglantée (relative) : nettoyer ou raser avant la pose.'])
t += '<h3 id="materiel">Matériel</h3>' + ul(['1 paire de gants de soin à usage unique.', '1 pansement thoracique à valve.', '1 sachet de compresses stériles.'])
t += '<h3 id="mise-en-place">Mise en place</h3>' + steps([
 ('Mettre les gants.', None, ''), ('Exposer la plaie et chercher la plaie thoracique.', None, ''),
 ('Nettoyer l’orifice avec une compresse pour assécher la zone et favoriser l’adhérence.', None, ''),
 ('Tirer fermement l’onglet et retirer la doublure transparente.', None, ''),
 ('Coller le pansement en le centrant sur la plaie : l’orifice de la valve doit être juste au-dessus de la plaie.', None, ''),
 ('Appuyer fermement sur la peau pour que le pansement adhère totalement.', None, ''),
 ('Vérifier régulièrement la valve : l’air doit s’échapper sans retour.', None, ''),
 ('Noter l’heure de pose. Surveiller l’état respiratoire et les signes de pneumothorax sous tension.', None, '')])
t += '<h3 id="criteres-defficacite">Critères d’efficacité</h3>' + ul(['L’air s’échappe de la cavité thoracique.', 'Le statut respiratoire s’améliore.'])
t += '<h3 id="a-savoir">À savoir</h3>' + ul([
 'Sans DMNO commercial, on réalise souvent un pansement « 3 côtés » : film plastique (type emballage de compresse stérile) fixé sur trois côtés (latéraux et supérieur) par du ruban adhésif. Aucune étude clinique n’a montré son efficacité.',
 'Sans DMNO, l’ILCOR recommande de laisser la plaie soufflante à l’air libre. La British Thoracic Society recommande de retirer le dispositif improvisé si l’état s’aggrave ou si une détresse respiratoire aiguë apparaît.'])
t += '<h3 id="complications">Complications</h3>' + ul([
 'Le sang peut gêner l’adhérence : bien nettoyer le pourtour de la plaie, raser les poils s’ils sont excessifs.',
 'Un caillot peut obstruer la valve et rendre le dispositif inopérant.'])
t += '<p class="warn">Aggravation de l’état respiratoire : retirer ou décoller le pansement, puis réaliser une exsufflation du pneumothorax si elle est indiquée.</p>'
t += '<p class="src">Sources : Application SMURBMPM (pansement thoracique à valve), complété par le Cahier de bonnes pratiques et recommandations IDE du BMPM (contre-indications). Le Drupal ne contient aucune illustration pour cette fiche.</p>'

d = json.load(open('data/cahier.json', encoding='utf8'))
for x in d['fiches']:
    if x['id'] == 'pansement-hemostatique-quikclot-combat-gauze': x['html'] = q
    if x['id'] == 'pansement-thoracique-a-valve-type-chest-seal': x['html'] = t
json.dump(d, open('data/cahier.json', 'w', encoding='utf8'), ensure_ascii=False)
open('data/cahier.js', 'w', encoding='utf8').write('window.__CAHIER__=' + json.dumps(d, ensure_ascii=False) + ';')
print('pansements OK')
