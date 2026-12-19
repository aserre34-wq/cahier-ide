# Lot 5 : (1) rend chaque question autonome (le sujet est nomme dans l'enonce), (2) ajoute des questions sur l'ISR adulte et enfant et sur le ventilateur MONNAL T60.
# Sources : Cahier de bonnes pratiques et recommandations IDE du BMPM (version du 04/12/2026), fiches du site (Application SMURBMPM) et Manuel utilisateur Monnal T60 (Air Liquide, YL180116 ind. 9D).
# Entree/sortie : data/questions-mil.js (reecrit). A lancer depuis site/tools : python3 questions_mil_lot5.py
import json
P="../data/questions-mil.js"
s=open(P,encoding="utf-8").read(); base=json.loads(s[s.index("=")+1:].rstrip().rstrip(";"))
REW={
"mil-15":"Pour l'amiodarone, quelle surveillance locale la fiche demande-t-elle en plus du scope ECG et de la PA ?",
"mil-17":"Quel risque la fiche Amiodarone associe-t-elle à une vitesse d'administration trop élevée ?",
"mil-18":"Quelle est la posologie de l'amiodarone indiquée pour un trouble du rythme chez l'adulte ?",
"mil-25":"Pour le diltiazem, quelle surveillance ECG la fiche demande-t-elle pendant l'injection ?",
"mil-31":"Pour l'esmolol, à quel rythme la fiche demande-t-elle de mesurer la PA, et quelles précautions de voie ?",
"mil-46":"Chez un patient intubé ventilé, quelle est la norme d'EtCO2 ?",
"mil-48":"Chez un patient intubé sous sédation, quelle échelle évalue la vigilance et l'agitation ?",
"mil-57":"Dans l'intoxication au monoxyde de carbone, à partir de quels seuils le SpCO est-il pathologique ?",
"mil-58":"Dans l'intoxication au monoxyde de carbone, quel est le traitement de première intention ?",
"mil-67":"Dans l'ISR, quelle étape de la séquence dure au moins 3 minutes et précède l'injection ?",
"mil-68":"En pédiatrie, quels éléments le « quick look » évalue-t-il ?",
"mil-69":"Pour la kétamine, dans quelle situation faut-il être prudent ?",
"mil-72":"Pourquoi l'association kétamine + propofol (« KétoFol ») est-elle intéressante ?",
"mil-74":"Parmi ces médicaments, lequel doit idéalement passer sur une voie veineuse dédiée ?",
"mil-76":"Quelle couleur correspond au cathéter veineux de 18 G ?",
"mil-78":"Après l'administration d'un ou plusieurs flacons d'OctaplasLG, que faut-il faire pour la traçabilité ?",
"mil-79":"Dans la messagerie radio des engins, que signifie le statut 5 ?",
}
for x in base:
    if x["id"] in REW: x["q"]=REW[x["id"]]
    # filtre les anciennes questions du lot 5 si le script est relance
base=[x for x in base if x.get("lot")!=5]
C="Cahier de bonnes pratiques et recommandations IDE du BMPM"
M="Manuel utilisateur Monnal T60 (Air Liquide)"
Q=[
# ISR adulte
("induction-en-sequence-rapide","ISR adulte","Le médecin décide d'intuber un patient en préhospitalier.","Pourquoi utilise-t-on l'ISR en préhospitalier ?","Tout patient est considéré comme estomac plein, avec un risque d'inhalation important","Le patient est toujours à jeun","L'ISR évite d'avoir besoin d'un hypnotique","L'ISR dispense de préoxygéner",C+", Induction en séquence rapide","L'ISR associe un hypnotique et un curare de délai et de durée d'action courts."),
("induction-en-sequence-rapide","ISR adulte","Préparation d'une ISR chez l'adulte.","Quelle est la durée de préoxygénation avec une FiO2 de 1 ?","3 minutes","30 secondes","1 minute","10 minutes",C+", Induction en séquence rapide","Préoxygénation pendant 3 minutes avec FiO2 = 1 et monitorage de la SpO2 (pré-oxygénation de 3 à 5 min, objectif SpO2 100 %)."),
("etomidate","ISR adulte","ISR chez un adulte sans instabilité hémodynamique.","Quelle est la posologie de l'étomidate (Hypnomidate) ?","0,3 à 0,5 mg/kg","2 à 3 mg/kg","1 à 1,5 mg/kg","1,2 mg/kg",C+", Induction en séquence rapide (p. 145)","Étomidate : 2 ampoules pures, soit 40 mg dans 20 mL, concentration de 2 mg/mL."),
("ketamine","ISR adulte","ISR chez un adulte en instabilité hémodynamique, brûlé ou asthmatique.","Quel hypnotique le cahier propose-t-il à la place de l'étomidate ?","La kétamine, à 2 à 3 mg/kg","Le midazolam seul","Le suxaméthonium","Le sufentanil seul",C+", Induction en séquence rapide (p. 145)","Kétamine pure à 50 mg/mL (1 ampoule de 250 mg dans 5 mL), posologie 2 à 3 mg/kg."),
("suxamethonium","ISR adulte","Choix du curare pour une ISR standard chez l'adulte.","Quelle posologie de suxaméthonium (Célocurine) est indiquée ?","1 à 1,5 mg/kg","0,3 à 0,5 mg/kg","2 à 3 mg/kg","1,2 mg/kg",C+", Induction en séquence rapide (p. 145)","Dilution : 1 ampoule de 100 mg/2 mL + 9 mL de NaCl 0,9 %, soit 10 mg/mL."),
("rocuronium","ISR adulte","Choix du curare pour une ISR chez l'adulte, alternative au suxaméthonium.","Quelle posologie de rocuronium (Esméron) est indiquée en ISR ?","1,2 mg/kg","0,3 à 0,5 mg/kg","1 à 1,5 mg/kg","2 à 3 mg/kg",C+", Induction en séquence rapide (p. 145)","Rocuronium : 2 ampoules pures, soit 100 mg dans 10 mL, concentration de 10 mg/mL."),
("induction-en-sequence-rapide","ISR adulte","Après l'injection du suxaméthonium chez un patient en ISR.","Que peut-on observer juste après l'injection du curare dépolarisant ?","Des fasciculations, plus rarement un spasme massétérin (trismus)","Une tachycardie ventriculaire systématique","Une décurarisation immédiate","Une hypertension sévère obligatoire",C+", Induction en séquence rapide","La curarisation complète des muscles du larynx est obtenue en moins d'une minute."),
("induction-en-sequence-rapide","ISR adulte","Une ISR vient d'être réalisée, l'intubation a eu lieu.","Quel moyen de vérification de la position de la sonde est qualifié de médico-légal chez tout patient intubé ?","La mise en place et la surveillance de l'EtCO2","L'auscultation seule","La radiographie thoracique seule","Le simple aspect de la fixation",C+", Induction en séquence rapide","Après l'EtCO2, le médecin vérifie la position à l'auscultation, puis le patient est mis sous respirateur."),
("induction-en-sequence-rapide","ISR adulte","Une ISR est réalisée. La séquence est échouée après plusieurs essais.","Dans le schéma du cahier, que prévoit le plan B en cas d'échec de l'intubation ?","Ventiler et oxygéner","DSG ou cricothyrotomie","Évaluer les risques et décider de l'IOT","Retirer le monitorage",C+", Induction en séquence rapide","Plan A : évaluation des risques, décision IOT. Plan B : ventiler, oxygéner. Plan C : DSG, cricothyrotomie, oxygéner."),
("induction-en-sequence-rapide","ISR adulte","Entretien de l'anesthésie après une IOT en préhospitalier.","Quelle association est le plus souvent utilisée pour l'entretien au pousse-seringue ?","Midazolam et sufentanil","Étomidate et kétamine","Suxaméthonium et rocuronium","Propofol et naloxone",C+", Induction en séquence rapide (p. 143 et 145)","Midazolam 2,5 à 15 mg/h (0,05 à 0,1 mg/kg), sufentanil 0,2 à 1 µg/kg/h."),
# ISR enfant
("epiglottite","ISR enfant","Enfant de moins de 2 ans en épiglottite aggravée, IOT en position assise.","Quelle est la prophylaxie par atropine prévue avant l'ISR ?","20 µg/kg","2 mg/kg","0,3 à 0,5 mg/kg","200 µg/kg",C+", Épiglottite (p. 89)","Atropine 20 µg/kg (0,02 mg/kg) en prophylaxie d'ISR chez l'enfant, avec kétamine et suxaméthonium."),
("epiglottite","ISR enfant","Enfant de moins de 2 ans, ISR pour une IOT.","Quelle posologie de suxaméthonium est indiquée ?","2 mg/kg","1 à 1,5 mg/kg","0,3 à 0,5 mg/kg","4 mg/kg",C+", Épiglottite (p. 89)","Chez l'enfant de plus de 2 ans, la posologie est de 1 à 1,5 mg/kg."),
("epiglottite","ISR enfant","Enfant de plus de 2 ans, ISR pour une IOT.","Quels hypnotiques le cahier propose-t-il ?","Kétamine à 2 mg/kg ou étomidate à 0,3 à 0,5 mg/kg","Étomidate à 4 mg/kg uniquement","Midazolam seul","Propofol seul à 10 mg/kg",C+", Épiglottite (p. 89)","L'étomidate est contre-indiqué chez l'enfant de moins de 2 ans."),
("epiglottite","ISR enfant","Enfant de moins de 18 mois à intuber en ISR.","Quelle dose de kétamine est indiquée ?","4 mg/kg","2 mg/kg","0,3 mg/kg","10 mg/kg",C+", Épiglottite (p. 89)","4 mg/kg avant 18 mois, 2 mg/kg après 18 mois."),
("epiglottite","ISR enfant","Enfant intubé après une épiglottite.","Quels paramètres de ventilation sont prévus ?","VAC avec Vt à 6 mL/kg, PEP à 3 cmH2O, pression de plateau < 30 cmH2O","VAC avec Vt à 15 mL/kg, PEP à 15 cmH2O","VS-AI sans PEP","Vt à 6 mL/kg sans surveillance de pression de plateau",C+", Épiglottite (p. 89)","I/E à 1/2, FR selon l'âge, FiO2 pour une SpO2 > 90 %."),
# MONNAL T60
("modes-d-emploi-materiels-electriques-presents-dans-l-ar","MONNAL T60","Vous préparez le ventilateur MONNAL T60 avant de l'utiliser sur un patient.","Que préconise le constructeur avant chaque utilisation sur patient ?","Réaliser les autotests","Ne faire les autotests qu'une fois par an","Réaliser les autotests uniquement après une panne","Retirer les deux batteries",M+", 3.2.8 Autotests","Les autotests vérifient les composants internes et étalonnent notamment le capteur de débit expiratoire et la cellule oxygène."),
("modes-d-emploi-materiels-electriques-presents-dans-l-ar","MONNAL T60","Les autotests du MONNAL T60 sont en cours après une ventilation sous oxygène.","Que faut-il faire avant de lancer l'autotest ?","Ventiler quelques minutes à 21 % d'oxygène","Ventiler à 100 % d'oxygène","Éteindre l'appareil 1 heure","Retirer le circuit patient",M+", 3.2.8 Autotests","À la fin des tests, il faut retirer le bouchon de la pièce Y du circuit patient."),
("modes-d-emploi-materiels-electriques-presents-dans-l-ar","MONNAL T60","Mise en service du MONNAL T60.","Quelle précaution concerne les deux batteries (interne et interchangeable) ?","Les charger complètement avant l'utilisation","Les décharger complètement avant l'utilisation","Retirer la batterie interne","N'utiliser que la batterie interchangeable",M+", 3.2.7 Mise sous tension","Le temps d'appui sur ON/OFF peut être plus long si l'appareil n'est pas connecté au secteur."),
("modes-d-emploi-materiels-electriques-presents-dans-l-ar","MONNAL T60","Patient en détresse nécessitant une ventilation immédiate sur MONNAL T60.","Quel mode propose la ventilation d'urgence depuis l'écran de démarrage ?","VAC (ventilation assistée contrôlée en volume)","VS-AI seul","CPAP","VACI",M+", 4.6 Démarrage d'urgence","Il faut renseigner la catégorie de patient, le sexe et la taille, puis appuyer sur la touche de ventilation d'urgence."),
("modes-d-emploi-materiels-electriques-presents-dans-l-ar","MONNAL T60","Ventilation d'urgence lancée sur MONNAL T60.","Quel volume par kg de poids prédit est délivré par défaut ?","8 mL/kg, configurable de 6 à 8 mL/kg","15 mL/kg","4 mL/kg, non modifiable","10 mL/kg, configurable de 8 à 12 mL/kg",M+", 4.6 Démarrage d'urgence","Le poids prédit est calculé à partir de la taille et du sexe renseignés."),
("modes-d-emploi-materiels-electriques-presents-dans-l-ar","MONNAL T60","Préoxygénation d'un patient asthmatique sur MONNAL T60.","Quelle touche permet de lancer une préoxygénation en VNI depuis l'écran de démarrage ?","Pré-Oxygénation / VNI","VAC Ventil. d'urgence","Autotests","Pause",M+", 4.6 Démarrage d'urgence","Le mode utilisé est la VS-AI / VNI."),
("modes-d-emploi-materiels-electriques-presents-dans-l-ar","MONNAL T60","Vous souhaitez choisir un mode de ventilation sur MONNAL T60.","Par quelle touche accède-t-on aux autres modes depuis l'écran de démarrage ?","Autres Modes","Autotests","Pause","Menu patient",M+", 4.7 Démarrer / arrêter la ventilation","Parmi les modes : V(A)C, VP(A)C, VS-AI, CPAP, VACI, avec leur variante VNI."),
("modes-d-emploi-materiels-electriques-presents-dans-l-ar","MONNAL T60","Ventilation en cours sur MONNAL T60, vous voulez la suspendre.","Quelle touche faut-il utiliser ?","Pause, puis valider avec le bouton rotatif","Autotests","100 % O2","Verrouillage écran",M+", 4.7 Démarrer / arrêter la ventilation","Après validation, l'appareil arrête la ventilation et passe à la page de veille."),
("modes-d-emploi-materiels-electriques-presents-dans-l-ar","MONNAL T60","Désaturation brutale d'un patient ventilé sur MONNAL T60.","Que fait la touche 100 % O2 ?","Règle la FiO2 à 100 % puis revient à la valeur initiale au bout de 2 minutes","Règle la FiO2 à 100 % de façon définitive","Règle le débit à 100 L/min","Coupe l'oxygène après 2 minutes",M+", 4.17.1 100 % O2","Sur concentrateur, la FiO2 peut ne pas atteindre 100 %."),
("modes-d-emploi-materiels-electriques-presents-dans-l-ar","MONNAL T60","Alarme sonore sur MONNAL T60 pendant la prise en charge.","Pendant combien de temps un appui bref sur la touche d'inhibition coupe-t-il le son ?","2 minutes","30 secondes","10 minutes","1 heure",M+", 5.3 Inhibition des alarmes","Le message d'alarme reste affiché à l'écran."),
]
start=max(int(x["id"].split("-")[1]) for x in base)+1
for t in Q: assert len(t)==10 and len(set(t[4:8]))==4,t[3]
out=[{"fid":f,"id":"mil-%02d"%(start+i),"niveau":"militaire","theme":th,"cas":c,"q":q,"good":g,"bad":[a,b,d],"source":so,"explain":e,"aValider":False,"lot":5} for i,(f,th,c,q,g,a,b,d,so,e) in enumerate(Q)]
open(P,"w",encoding="utf-8").write("window.__QMIL__="+json.dumps(base+out,ensure_ascii=False)+";")
print(len(base),len(out))
