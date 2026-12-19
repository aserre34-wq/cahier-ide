# Lot 3 : calculs de dose (diltiazem, esmolol, amiodarone). Regles issues des fiches Application SMURBMPM lues le 19/12/2026. Aucune dose inventee : seuls des poids varient.
import json, html
D="Application SMURBMPM, fiche Diltiazem"; E="Application SMURBMPM, fiche Esmolol"; A="Application SMURBMPM, fiche Amiodarone"
# (theme, cas, question, bonne, m1, m2, m3, source, explication, fid, aValider)
Q=[
("Calcul : diltiazem","FA rapide, diltiazem prescrit à 0,25 mg/kg. Patient de 60 kg. Flacon de 25 mg dilué dans 10 mL de NaCl 0,9 %, soit 2,5 mg/mL.","Quelle dose en mg et quel volume injectez-vous ?","15 mg, soit 6 mL","15 mg, soit 60 mL","6 mg, soit 2,4 mL","25 mg, soit 10 mL",D,"0,25 mg/kg × 60 kg = 15 mg. À 2,5 mg/mL : 15 / 2,5 = 6 mL. Contrôle avec la règle de la fiche : poids / 10 = 6 mL.","diltiazem",False),
("Calcul : diltiazem","FA rapide, diltiazem à 0,25 mg/kg, dilution à 2,5 mg/mL. Patient de 95 kg.","Quel volume préparez-vous ?","9,5 mL","23,75 mL","0,95 mL","25 mL (le flacon entier)",D,"La fiche donne : volume en mL = poids (kg) / 10, soit 9,5 mL. Vérification : 0,25 × 95 = 23,75 mg, divisé par 2,5 mg/mL = 9,5 mL.","diltiazem",False),
("Calcul : diltiazem","Diltiazem à 0,25 mg/kg chez un patient de 70 kg.","Quelle quantité de diltiazem, en mg, correspond à la dose ?","17,5 mg","7 mg","25 mg","175 mg",D,"0,25 mg/kg × 70 kg = 17,5 mg, soit 7 mL à 2,5 mg/mL. Le flacon de 25 mg n'est donc pas injecté en entier.","diltiazem",False),
("Calcul : esmolol","Ralentissement d'une FA, patient de 90 kg. Esmolol pur à 10 mg/mL.","Quel volume correspond à la dose de charge de 0,5 mg/kg ?","4,5 mL","45 mL","0,45 mL","9 mL",E,"0,5 mg/kg × 90 kg = 45 mg. À 10 mg/mL : 4,5 mL, en IVD sur 1 minute.","",False),
("Calcul : esmolol","Après la charge, entretien à 6 mg/kg/h chez un patient de 80 kg. Esmolol pur à 10 mg/mL, au PSE.","Quel débit programmez-vous ?","48 mL/h","4,8 mL/h","480 mL/h","8 mL/h",E,"6 mg/kg/h × 80 kg = 480 mg/h. À 10 mg/mL : 480 / 10 = 48 mL/h.","",False),
("Calcul : esmolol","Sous esmolol à 6 mg/kg/h, la réponse est insuffisante. Patient de 70 kg, esmolol pur à 10 mg/mL. Vous répétez la charge et augmentez la vitesse de 3 mg/kg/h.","Quel est le nouveau débit du PSE ?","63 mL/h","6,3 mL/h","42 mL/h","21 mL/h",E,"6 + 3 = 9 mg/kg/h. 9 × 70 = 630 mg/h. À 10 mg/mL : 63 mL/h. Le maximum pour une tachycardie est 12 mg/kg/h.","",False),
("Calcul : amiodarone","ACR avec rythme choquable chez un enfant de 30 kg. Amiodarone diluée à 10 mg/mL comme l'indique la fiche. Dose de 5 mg/kg.","Quel volume administrez-vous ?","15 mL","1,5 mL","30 mL","6 mL",A,"5 mg/kg × 30 kg = 150 mg. À 10 mg/mL : 15 mL.","amiodarone",False),
("Calcul : amiodarone","ACR avec rythme choquable chez un enfant de 12 kg. Amiodarone diluée à 10 mg/mL. Dose de 5 mg/kg.","Quelle quantité de principe actif, puis quel volume ?","60 mg, soit 6 mL","60 mg, soit 60 mL","6 mg, soit 0,6 mL","150 mg, soit 15 mL",A,"5 × 12 = 60 mg. À 10 mg/mL : 6 mL. La dose de 150 mg est celle de l'enfant de 30 kg.","amiodarone",False),
("Calcul : esmolol","Deux charges d'esmolol à 0,5 mg/kg ont été administrées à 5 minutes d'intervalle chez un patient de 80 kg. Esmolol pur à 10 mg/mL.","Le maximum est de 1,5 mg/kg. Quel volume reste-t-il à ne pas dépasser ?","4 mL","12 mL","8 mL","0 mL",E,"Maximum 1,5 × 80 = 120 mg, soit 12 mL. Déjà reçu : 2 × 40 mg = 80 mg, soit 8 mL. Reste : 4 mL. À VALIDER : la fiche parle d'un maximum de 1,5 mg/kg, à confirmer comme cumulé sur les charges.","",True),
]
base=json.load(open("questions-militaire-tout.json",encoding="utf-8"))
# Corrections de wording sur des questions deja publiees
for x in base:
    if x["id"]=="mil-09":
        x["bad"]=["Atropine","Amiodarone","Anticoagulation en urgence"]
        x["explain"]="Amiodarone si traitements contre-indiqués, inefficaces ou insuffisance cardiaque."
    if "150 mg dans 12 mL" in x["cas"]:
        x["cas"]=x["cas"].replace("150 mg dans 12 mL de G5 %, soit 10 mg/mL","dilution à 10 mg/mL")
start=max(int(q["id"].split("-")[1]) for q in base)+1
out=[{"fid":f,"id":"mil-%02d"%(start+i),"niveau":"militaire","theme":t,"cas":c,"q":q,"good":g,"bad":[b1,b2,b3],"source":s,"explain":e,"aValider":av} for i,(t,c,q,g,b1,b2,b3,s,e,f,av) in enumerate(Q)]
allq=base+out
json.dump(out,open("questions-militaire-lot3.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
json.dump(allq,open("questions-militaire-tout.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
open("questions-mil.js","w",encoding="utf-8").write("window.__QMIL__="+json.dumps(allq,ensure_ascii=False)+";")
h=["<!doctype html><meta charset=utf-8><title>Questions niveau militaire, lot 3</title><style>body{font-family:Arial;max-width:820px;margin:1rem auto;padding:0 1rem;line-height:1.5}.q{border:1px solid #ccd;border-radius:8px;padding:.7rem 1rem;margin:.8rem 0}.ok{color:#1b8a4b;font-weight:bold}.s{color:#555;font-size:.9em}</style><h1>Lot 3 : calculs de dose</h1>"]
for q in out:
    h.append("<div class=q><b>%s</b> %s%s<p><i>%s</i></p><p><b>%s</b></p><ul><li class=ok>%s</li>%s</ul><p class=s>Source : %s. %s</p></div>"%(q["id"],html.escape(q["theme"])," <b style='color:#c00'>À VALIDER</b>" if q["aValider"] else "",html.escape(q["cas"]),html.escape(q["q"]),html.escape(q["good"]),"".join("<li>%s</li>"%html.escape(b) for b in q["bad"]),html.escape(q["source"]),html.escape(q["explain"])))
open("Questions_niveau_militaire_lot3.html","w",encoding="utf-8").write("".join(h))
print(len(out),len(allq))
