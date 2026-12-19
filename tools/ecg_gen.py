# Role : genere des tracés ECG ORIGINAUX (simules, derivation II, 25 mm/s, 10 mm/mV) sur papier millimetre, vers img/ecg/*.png. Utilise : numpy, matplotlib. Appele a la main avant questions_mil_lot7.py ; les images sont ensuite referencees par le champ "img" des questions.
import numpy as np, os
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
OUT=os.path.join(os.path.dirname(__file__),'..','img','ecg'); os.makedirs(OUT,exist_ok=True)
FS=250; T=6.0; t=np.arange(0,T,1/FS); rng=np.random.default_rng(12)
g=lambda x,c,a,s: a*np.exp(-((x-c)**2)/(2*s*s))
def narrow(tb,tamp=0.30,pamp=0.12,pr=0.16):
    y=g(t,tb,1.1,0.011)+g(t,tb-0.03,-0.10,0.008)+g(t,tb+0.03,-0.22,0.010)+g(t,tb+0.26,tamp,0.05)
    if pamp: y=y+g(t,tb-pr,pamp,0.022)
    return y
def wide(tb,sign=1):
    return sign*(g(t,tb,1.3,0.055)+g(t,tb+0.13,-0.7,0.06))+g(t,tb+0.32,-0.25*sign,0.07)
def p_only(tp): return g(t,tp,0.12,0.022)
def series(rr,start=0.4): return np.arange(start,T+1,rr)
def render(name,y,lead='II'):
    y=y+rng.normal(0,0.012,len(t)); y=y+0.03*np.sin(2*np.pi*t/5.5)
    fig=plt.figure(figsize=(150/25.4,42/25.4),dpi=140); ax=fig.add_axes([0,0,1,1])
    ax.set_xlim(0,T); ax.set_ylim(-1.0,2.0)  # 3 mV sur 30 mm -> echelle 10 mm/mV
    for x in np.arange(0,T+1e-9,0.04): ax.axvline(x,color='#f6c9c9',lw=0.35,zorder=0)
    for yy in np.arange(-1.0,2.0+1e-9,0.1): ax.axhline(yy,color='#f6c9c9',lw=0.35,zorder=0)
    for x in np.arange(0,T+1e-9,0.2): ax.axvline(x,color='#e58a8a',lw=0.8,zorder=0)
    for yy in np.arange(-1.0,2.0+1e-9,0.5): ax.axhline(yy,color='#e58a8a',lw=0.8,zorder=0)
    ax.plot(t,y,color='#111',lw=1.05,zorder=2); ax.text(0.05,1.7,lead,fontsize=8,weight='bold'); ax.axis('off')
    fig.savefig(os.path.join(OUT,name+'.png'),facecolor='white'); plt.close(fig)
def sinus(rr,**k): return sum(narrow(b,**k) for b in series(rr))
render('rythme-sinusal-75',sinus(0.8))
render('tachycardie-sinusale-130',sinus(0.46,tamp=0.25))
render('bradycardie-sinusale-45',sinus(1.33))
# fibrillation atriale : R-R irreguliers, pas d'onde P, ligne de base fibrillatoire
b=[0.3]
while b[-1]<T+1: b.append(b[-1]+rng.uniform(0.35,0.95))
fw=0.05*np.sin(2*np.pi*(6.5+1.2*np.sin(0.9*t))*t)+0.03*np.sin(2*np.pi*8.3*t+1)
render('fibrillation-atriale',sum(narrow(x,pamp=0,tamp=0.2) for x in b)+fw)
# flutter 2:1 : dents de scie a 300/min, QRS un cycle sur deux
saw=-0.28*((t/0.2)%1.0)+0.14
render('flutter-2-1',sum(narrow(x,pamp=0,tamp=0.0) for x in series(0.4,0.25))*0.8+saw)
render('tachycardie-ventriculaire',sum(wide(x) for x in series(0.33,0.25)))
# fibrillation ventriculaire
amp=np.convolve(rng.normal(0,1,len(t)),np.ones(40)/40,'same'); amp=0.5+3*np.abs(amp)
vf=amp*(0.6*np.sin(2*np.pi*(4.5+1.5*np.sin(0.7*t))*t)+0.4*np.sin(2*np.pi*6.8*t+2))
render('fibrillation-ventriculaire',0.45*vf)
render('asystolie',0.02*np.sin(2*np.pi*t/3))
render('bav-1er-degre',sum(narrow(x,pr=0.30) for x in series(0.9,0.5)))
# Mobitz I
y=np.zeros_like(t)
for i in range(8):
    tp=0.3+i*0.85; y+=p_only(tp)
    if i%4<3: y+=narrow(tp+[0.16,0.25,0.34][i%4],pamp=0)
render('bav-2e-degre-mobitz-1',y)
# BAV 3
y=sum(p_only(x) for x in series(0.78,0.2))+sum(wide(x)*0.8 for x in series(1.7,0.9))
render('bav-complet',y)
# trigeminisme ventriculaire : N N V
y=np.zeros_like(t);tt=0.3
for k in range(10):
    if tt>T+0.5: break
    y+=narrow(tt) if k%3<2 else wide(tt)*0.9
    tt+=0.8 if k%3==0 else (0.55 if k%3==1 else 1.05)
render('trigeminisme-ventriculaire',y)
env=1.2*np.abs(np.sin(2*np.pi*t/2.4))+0.2
render('torsade-de-pointes',env*np.sin(2*np.pi*3.8*t)*0.9)
render('hyperkaliemie-ondes-t',sum(narrow(x,tamp=1.0,pamp=0.04) for x in series(0.85,0.4)))

# ---- Lot 9 : tracés supplementaires (generes apres les precedents pour ne pas modifier leur bruit) ----
# BAV 2e degre Mobitz II : PR constant, onde P bloquee de facon brutale, QRS un peu larges
y=np.zeros_like(t)
for i in range(8):
    tp=0.3+i*0.85; y+=p_only(tp)
    if i%3<2: y+=narrow(tp+0.20,pamp=0,tamp=0.25)*0.9+g(t,tp+0.20,0.2,0.04)
render('bav-2e-degre-mobitz-2',y)
# tachycardie jonctionnelle (Bouveret) : QRS fins tres reguliers a ~190/min, pas d'onde P visible
render('tachycardie-jonctionnelle',sum(narrow(x,pamp=0,tamp=0.12) for x in series(0.315,0.2)))
# bigeminisme ventriculaire : un QRS fin puis une ESV large, en alternance
y=np.zeros_like(t);tt=0.3;k=0
while tt<T+0.5:
    if k%2==0: y+=narrow(tt); tt+=0.62
    else: y+=wide(tt)*0.95; tt+=1.0
    k+=1
render('bigeminisme-ventriculaire',y)
# fibrillation atriale rapide (~150/min)
b=[0.2]
while b[-1]<T+1: b.append(b[-1]+rng.uniform(0.28,0.55))
fw=0.05*np.sin(2*np.pi*(6.5+1.2*np.sin(0.9*t))*t)+0.03*np.sin(2*np.pi*8.3*t+1)
render('fibrillation-atriale-rapide',sum(narrow(x,pamp=0,tamp=0.15) for x in b)+fw)
# preexcitation (WPW) : PR court et onde delta (pied du QRS empaté)
def wpw(tb): return g(t,tb-0.05,0.30,0.035)+g(t,tb,1.0,0.026)+g(t,tb+0.04,-0.15,0.02)+g(t,tb+0.27,0.30,0.055)+g(t,tb-0.11,0.12,0.020)
render('preexcitation-onde-delta',sum(wpw(x) for x in series(0.8,0.5)))
# sus-decalage du segment ST (aspect convexe vers le haut, englobant la T)
def stemi(tb): return g(t,tb,1.0,0.011)+g(t,tb-0.03,-0.06,0.008)+g(t,tb+0.18,0.55,0.075)+g(t,tb+0.33,0.25,0.06)+g(t,tb-0.16,0.12,0.022)+g(t,tb+0.08,0.25,0.05)
render('sus-decalage-st',sum(stemi(x) for x in series(0.8,0.5)))
# hypokaliemie : onde T aplatie, onde U apres la T
def hypok(tb): return g(t,tb,1.1,0.011)+g(t,tb-0.03,-0.10,0.008)+g(t,tb+0.03,-0.22,0.010)+g(t,tb+0.26,0.06,0.05)+g(t,tb+0.52,0.22,0.06)+g(t,tb-0.16,0.12,0.022)
render('hypokaliemie-onde-u',sum(hypok(x) for x in series(0.85,0.4)))
# hypothermie : bradycardie, onde J d'Osborn, tremblements de la ligne de base
def osborn(tb): return g(t,tb,1.0,0.012)+g(t,tb+0.06,0.38,0.035)+g(t,tb+0.40,0.18,0.07)+g(t,tb-0.17,0.12,0.022)
render('hypothermie-onde-j',sum(osborn(x) for x in series(1.5,0.6))+0.05*np.sin(2*np.pi*11*t)+0.02*np.sin(2*np.pi*13.7*t+1))
# stimulation ventriculaire par pacemaker : spike fin avant chaque QRS large, 70/min
def pace(tb): return g(t,tb-0.04,0.9,0.003)+wide(tb)*0.8
render('pacemaker-ventriculaire',sum(pace(x) for x in series(0.86,0.5)))
# extrasystole ventriculaire isolee avec repos compensateur
y=np.zeros_like(t); tt=0.4
for k,rr in enumerate([0.8,0.8,0.5,0.8,0.8,0.8,0.8,0.8]):
    y+=wide(tt)*0.95 if k==2 else narrow(tt)
    tt+=rr if k!=2 else 1.1
render('extrasystole-ventriculaire-isolee',y)


# ---- Lot 10 : tracés d'entrainement "choquable / non choquable" (ajoutes en dernier pour ne pas modifier les precedents) ----
def vfib(amp0,seed,f1=4.5,f2=6.8):
    r=np.random.default_rng(seed); a=np.convolve(r.normal(0,1,len(t)),np.ones(40)/40,'same'); a=amp0*(0.5+3*np.abs(a))
    return a*(0.6*np.sin(2*np.pi*(f1+1.5*np.sin(0.7*t))*t)+0.4*np.sin(2*np.pi*f2*t+2))
render('fv-fine',0.12*vfib(1,5)/0.5*0.5)
render('fv-grossiere-rapide',0.5*vfib(1.0,9,5.5,7.6))
render('tv-monomorphe-150',sum(wide(x) for x in series(0.40,0.25)))
render('tv-monomorphe-220',sum(wide(x)*0.9 for x in series(0.27,0.2)))
env2=1.0*np.abs(np.sin(2*np.pi*t/1.9+0.6))+0.25
render('torsade-de-pointes-2',env2*np.sin(2*np.pi*4.4*t)*0.95)
# sinusal puis ESV sur l'onde T (R/T) puis fibrillation ventriculaire
y=sum(narrow(x) for x in series(0.8,0.4) if x<2.6)+wide(3.0)*0.95
vf=vfib(1,3); ramp=np.clip((t-3.35)/0.5,0,1)
render('esv-sur-t-puis-fv',y*(t<3.4)+0.5*vf*ramp)
# asystolie avec ondes P isolees (asystolie ventriculaire), asystolie ligne ondulante
render('asystolie-ondes-p',sum(p_only(x) for x in series(0.9,0.5)))
render('asystolie-ligne-ondulante',0.07*np.sin(2*np.pi*t/4.0)+0.02*np.sin(2*np.pi*t/1.3))
# rythme idioventriculaire lent (QRS larges, pas d'onde P) et rythme agonique decelerant
render('rythme-idioventriculaire-35',sum(wide(x)*0.9 for x in series(1.7,0.6)))
b=[0.5,1.6,3.0,4.9]; render('rythme-agonique-qrs-larges',sum(wide(x)*0.8 for x in b))
# rythme jonctionnel lent sans onde P
render('rythme-jonctionnel-45',sum(narrow(x,pamp=0) for x in series(1.3,0.5)))
# artefacts : compressions thoraciques (RCP en cours) et mouvement (pseudo-FV sur sinusal)
render('artefact-compressions',0.55*np.sin(2*np.pi*t*1.85)+0.12*np.sin(2*np.pi*t*3.7+1)+sum(narrow(x)*0.5 for x in series(0.8,0.4)))
mv=np.zeros_like(t); win=(t>2.2)&(t<4.0); mv[win]=0.45*np.sin(2*np.pi*7.5*t[win]+3*np.sin(2*np.pi*1.3*t[win]))*np.hanning(win.sum())*1.6+rng.normal(0,0.18,win.sum())
render('artefact-mouvement',sum(narrow(x) for x in series(0.8,0.4))+mv)
# rythmes non choquables avec pouls
b=[0.3]
while b[-1]<T+1: b.append(b[-1]+rng.uniform(0.6,1.3))
render('fa-lente-70',sum(narrow(x,pamp=0,tamp=0.2) for x in b)+0.045*np.sin(2*np.pi*(6.5+1.2*np.sin(0.9*t))*t)+0.025*np.sin(2*np.pi*8.3*t+1))
render('flutter-4-1',sum(narrow(x,pamp=0,tamp=0.0) for x in series(0.8,0.25))*0.8-0.28*((t/0.2)%1.0)+0.14)
render('tachycardie-sinusale-160',sinus(0.375,tamp=0.2,pr=0.12))
y=sum(narrow(x) for x in series(0.6,0.4)); y+=wide(2.15)*0.9; y+=wide(2.85)*0.9
render('esv-doublet',sum(narrow(x) for x in series(0.6,0.4) if not (1.9<x<3.2))+wide(2.15)*0.9+wide(2.85)*0.9)
y=np.zeros_like(t)
for x in [0.4,1.2,2.0,2.8]: y+=narrow(x)
for x in [6.0-0.8,6.0-0.0]: pass
y+=narrow(5.3)
render('pause-sinusale',y)
render('rythme-sinusal-60',sinus(1.0))
render('hyperkaliemie-qrs-larges',sum(wide(x)*0.8+g(t,x+0.32,0.9,0.06) for x in series(1.1,0.5)))
render('bav-complet-qrs-fins-40',sum(p_only(x) for x in series(0.8,0.2))+sum(narrow(x,pamp=0) for x in series(1.5,0.7)))

print(sorted(os.listdir(OUT)))
