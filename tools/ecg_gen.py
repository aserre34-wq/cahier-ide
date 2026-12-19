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
print(sorted(os.listdir(OUT)))
