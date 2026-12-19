// Outils de revision : quiz QCM et cartes memoire (medicaments, textes a trous sur les doses, cartes perso).
// Role : genere les questions a partir du contenu courant (donc a jour apres edition), affiche quiz et cartes,
// garde les boites de Leitner par appareil. Utilise : store.js. Appele par : app.js (routes #/quiz et #/cartes).
import { S, sorted, fiche, esc, sc, norm, plain, progress, setProgress, toast } from './store.js';

const rnd = n => Math.floor(Math.random() * n);
const shuffle = a => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = rnd(i + 1); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const clip = (s, n = 130) => s.length > n ? s.slice(0, n - 1).replace(/\s+\S*$/, '') + '…' : s;
const empty = v => !v || /^(\/|aucune?|non|-)\.?$/i.test(v.trim());
const drugs = () => sorted().filter(f => f.kind === 'therapeutique' && f.fields);

// ---------- Questions sur les medicaments ----------
const FIELD_Q = {
  classe: d => `Quelle est la classe pharmaceutique de <b>${esc(d.title)}</b> ?`,
  presentation: d => `Quelle est la présentation de <b>${esc(d.title)}</b> ?`,
  delai: d => `Quel est le délai d’action de <b>${esc(d.title)}</b> ?`,
  duree: d => `Quelle est la durée d’action de <b>${esc(d.title)}</b> ?`,
};
const LIST_Q = {
  indication: d => `Laquelle de ces situations est une indication de <b>${esc(d.title)}</b> ?`,
  contre: d => `Laquelle de ces situations est une contre-indication de <b>${esc(d.title)}</b> ?`,
};
const items = v => (v || '').split(' ; ').map(x => x.trim().replace(/\.$/, '')).filter(x => x.length > 6 && x.length < 150 && !empty(x));
const GENERIC = /hypersensibilit|allergie/i;

export function drugQuestions() {
  const D = drugs(); const out = [];
  for (const d of D) {
    for (const k in FIELD_Q) {
      const v = d.fields[k]; if (empty(v) || v.length > 140) continue;
      const pool = [...new Set(D.filter(o => o !== d).map(o => o.fields[k]).filter(x => !empty(x) && x.length <= 140 && norm(x) !== norm(v)))];
      if (pool.length < 3) continue;
      out.push({ src: 'med', cats: ['medicaments'], fid: d.id, q: FIELD_Q[k](d), good: v.replace(/\.$/, ''), bad: shuffle(pool).slice(0, 3).map(x => x.replace(/\.$/, '')), explain: clip(v, 200) });
    }
    for (const k in LIST_Q) {
      const own = items(d.fields[k]).filter(x => !GENERIC.test(x)); if (!own.length) continue;
      const ownText = norm(d.fields[k] || '');
      const good = own[rnd(own.length)];
      const pool = [];
      for (const o of D) if (o !== d) for (const x of items(o.fields[k])) if (!GENERIC.test(x) && !ownText.includes(norm(x).slice(0, 30))) pool.push(x);
      const uniq = [...new Set(pool)]; if (uniq.length < 3) continue;
      out.push({ src: 'med', cats: ['medicaments'], fid: d.id, q: LIST_Q[k](d), good, bad: shuffle(uniq).slice(0, 3), explain: 'Selon la fiche : ' + clip(d.fields[k], 220) });
    }
  }
  return out;
}

// ---------- Textes a trous sur les doses (protocoles, materiel, fiches techniques) ----------
const QTY = /(\d+(?:[.,]\d+)?(?:\s?(?:à|-|–)\s?\d+(?:[.,]\d+)?)?)\s?(mg\/kg\/h|mg\/kg|µg\/kg\/min|µg\/kg|mcg\/kg|mg\/h|mg|µg|mcg|g|mL\/kg|mL\/h|mL|ml|J\/kg|J|joules|min|minutes|secondes|sec|s|h|heures|kg|%|mmol\/L|mmHg|bpm|\/min|L\/min|cycles|fois|ans|mois|jours|cm|cmH2O)(?![A-Za-zµ0-9])/;
let clozeCache = null, clozeKey = '';
export function clozeItems() {
  const key = S.data.meta.build + ':' + S.data.fiches.reduce((a, f) => a + (f.html || '').length, 0);
  if (clozeCache && clozeKey === key) return clozeCache;
  const out = [];
  for (const f of sorted()) {
    if (f.kind === 'therapeutique') continue;
    const d = document.createElement('div'); d.innerHTML = (f.html || '').replace(/<br\s*\/?>/gi, ' ');
    d.querySelectorAll('.schema-t').forEach(e => e.remove());
    for (const el of d.querySelectorAll('li,p')) {
      if (el.querySelector('li,p,table')) continue;
      const t = (el.textContent || '').replace(/\s+/g, ' ').trim();
      if (t.length < 30 || t.length > 260) continue;
      const m = QTY.exec(t); if (!m) continue;
      if ((t.match(new RegExp(QTY.source, 'g')) || []).length !== 1) continue; // une seule valeur : pas d'ambiguite
      out.push({ fid: f.id, title: f.title, text: t, ans: m[0], val: m[1], unit: m[2], idx: m.index });
    }
  }
  clozeCache = out; clozeKey = key;
  return out;
}
export function clozeQuestions() {
  const C = clozeItems(); const out = [];
  for (const c of C) {
    const pool = [...new Set(C.filter(o => o.unit === c.unit && norm(o.ans) !== norm(c.ans)).map(o => o.ans))];
    if (pool.length < 3) continue;
    out.push({ src: 'dose', cats: [KIND_CAT[(fiche(c.fid) || {}).kind] || 'procedures'].concat(/p[ée]diatr|enfant|nourrisson/i.test(c.title + c.text) ? ['pediatrie'] : []), fid: c.fid, q: `<span class="muted">${esc(c.title)}</span><br>Complétez : ${sc(c.text.slice(0, c.idx))}<b>[ … ]</b>${sc(c.text.slice(c.idx + c.ans.length))}`, good: c.ans, bad: shuffle(pool).slice(0, 3), explain: c.text });
  }
  return out;
}
export function customQuestions() {
  return (S.data.custom.questions || []).filter(x => x.q && x.opts && x.opts.length > 1).map(x => ({ src: 'perso', cats: [], fid: x.fid || '', q: esc(x.q), good: x.opts[x.ans || 0], bad: x.opts.filter((_, i) => i !== (x.ans || 0)), explain: x.explain || '' }));
}

// ---------- Themes du quiz ----------
// Role : range chaque question dans un ou plusieurs themes (medicaments, pediatrie, materiels, procedures, ecg). Une question peut avoir un champ "cat" explicite (liste) ; sinon le theme est deduit de son libelle. Utilise par : milQuestions, clozeQuestions, drugQuestions. Appele par : renderQuiz.
export const THEMES = [['mixte', 'Mixte (tous les thèmes)'], ['medicaments', 'Médicaments et calculs de dose'], ['pediatrie', 'Pédiatrie'], ['materiels', 'Matériels'], ['procedures', 'Procédures et techniques'], ['ecg', 'ECG et rythmes']];
function milCats(x) {
  if (x.cat) return [].concat(x.cat);
  const t = x.theme || '', c = [];
  if (x.img || /^(ECG|Rythmes|Blocs|BAV|Extrasystoles|Préexcitation|Ischémie|FA )/.test(t)) c.push('ecg');
  if (/^Calcul|^(Amiodarone|Esmolol|Diltiazem|Kétamine|Curares|Électrolytes|Voie d.administration|Voies dédiées|Traçabilité)/.test(t)) c.push('medicaments');
  if (/enfant|pédiatr|Pédiatr|néonat/.test(t)) c.push('pediatrie');
  if (/^(MONNAL|Radio embarquée|Abords veineux)/.test(t) || /^modes-d-emploi/.test(x.fid || '')) c.push('materiels');
  if (!c.includes('ecg') && !/^Calcul/.test(t)) c.push('procedures');
  return c;
}
const KIND_CAT = { therapeutique: 'medicaments', materiel: 'materiels', technique: 'procedures', protocole: 'procedures' };

// ---------- Questions niveau militaire (cas cliniques sourcees, fichier data/questions-mil.js) ----------
// Role : fournit les questions redigees a la main, chacune avec sa source. Les questions marquees aValider restent exclues. Appele par : renderQuiz.
export function milQuestions() {
  return (window.__QMIL__ || []).filter(x => !x.aValider).map(x => ({ src: 'mil', cats: milCats(x), med: !!x.med, fid: x.fid || '', q: `<span class="chip">${esc(x.theme)}</span>${x.med ? '<span class="chip med">Question de niveau médical</span>' : ''}${x.cas ? `<br><i>${sc(x.cas)}</i>` : ''}${x.img ? `<p class="ecg"><img src="${x.img}" alt="Tracé ECG simulé"></p>` : ''}<b>${sc(x.q)}</b>`, good: x.good, bad: x.bad, explain: `${x.explain} Source : ${x.source}.` }));
}

// ---------- Quiz ----------
let run = null;
export function renderQuiz(el) {
  if (run && run.i < run.qs.length) return playQuiz(el);
  const mil = milQuestions(), med = drugQuestions(), dose = clozeQuestions(), perso = customQuestions();
  const pool = [...mil, ...med, ...dose];
  const count = t => t === 'mixte' ? pool.length + perso.length : pool.filter(q => q.cats.includes(t)).length;
  el.innerHTML = `<h1 class="page">Quiz</h1><div class="quiz">
    <p>Choisissez un thème. Les questions rédigées à la main portent leur source. Les autres sont générées à partir du contenu actuel du cahier.</p>
    <fieldset class="f"><legend>Thème</legend>${THEMES.map(([k, l], i) => `<label class="f"><input type="radio" name="theme" value="${k}" ${i ? '' : 'checked'}> ${l} <span class="muted">(${count(k)} questions)</span></label>`).join('')}</fieldset>
    <label class="f"><input type="checkbox" id="s-med" checked> Inclure les questions de niveau médical <span class="muted">(décisions et prescriptions du médecin : ${pool.filter(q => q.med).length} questions)</span></label>
    <label class="f"><input type="checkbox" id="s-perso" ${perso.length ? 'checked' : ''}> Ajouter mes questions <span class="muted">(${perso.length})</span></label>
    <label class="f">Nombre de questions
      <select id="n"><option>10</option><option selected>20</option><option>40</option></select></label>
    <p class="bar"><button class="btn" id="go">Démarrer</button></p>
    <p class="muted">Les questions sur les doses sont générées automatiquement à partir des phrases du cahier : relisez la phrase d’origine (affichée après la réponse) avant de vous fier à un chiffre.</p></div>`;
  el.querySelector('#go').onclick = () => {
    const th = el.querySelector('input[name=theme]:checked').value;
    let qs = th === 'mixte' ? pool : pool.filter(q => q.cats.includes(th));
    if (!el.querySelector('#s-med').checked) qs = qs.filter(q => !q.med);
    if (el.querySelector('#s-perso').checked) qs = qs.concat(perso);
    if (!qs.length) return toast('Aucune question disponible pour ce thème.');
    const n = +el.querySelector('#n').value;
    // Les questions redigees a la main (sourcees) passent en priorite : au moins la moitie du quiz quand il y en a assez.
    // Le diltiazem va bientot quitter les AR : au plus 1 question sur ce sujet par tranche de 20. Les questions avec trace ECG sont favorisees (au moins 20 % d'un quiz mixte).
    const DIL = /diltiazem|tildiem/i, isDil = q => DIL.test(q.q + q.good + q.bad.join(' ') + (q.explain || ''));
    const maxDil = Math.max(1, Math.round(n / 20));
    const hand = shuffle(qs.filter(q => q.src === 'mil')), auto = shuffle(qs.filter(q => q.src !== 'mil'));
    const ecgImg = hand.filter(q => q.q.includes('class="ecg"')), nEcg = th === 'mixte' ? Math.ceil(n / 5) : 0;
    const m = ecgImg.slice(0, nEcg).concat(hand.filter(q => !ecgImg.slice(0, nEcg).includes(q)));
    const first = m.slice(0, Math.ceil(n / 2));
    let nd = 0;
    const pick = first.concat(auto.slice(0, n - first.length), m.slice(first.length)).filter(q => !isDil(q) || ++nd <= maxDil).slice(0, n);
    run = { qs: shuffle(pick), i: 0, ok: 0, wrong: [], done: false };
    playQuiz(el);
  };
}
function playQuiz(el) {
  const r = run;
  if (r.i >= r.qs.length) {
    const pg = progress(); pg.wrong = pg.wrong || {}; r.wrong.forEach(w => { if (w.fid) pg.wrong[w.fid] = (pg.wrong[w.fid] || 0) + 1; }); setProgress(pg);
    el.innerHTML = `<h1 class="page">Résultat</h1><div class="quiz"><p style="font-size:1.4rem"><b>${r.ok} / ${r.qs.length}</b> bonnes réponses</p>
      ${r.wrong.length ? '<h3>À revoir</h3><ul>' + r.wrong.map(w => `<li>${w.fid && fiche(w.fid) ? `<a href="#/fiche/${w.fid}">${esc(fiche(w.fid).title)}</a> : ` : ''}${w.explain ? sc(w.explain) : ''}</li>`).join('') + '</ul>' : '<p>Aucune erreur.</p>'}
      <p class="bar"><button class="btn" id="again">Nouveau quiz</button></p></div>`;
    el.querySelector('#again').onclick = () => { run = null; renderQuiz(el); };
    return;
  }
  const q = r.qs[r.i];
  const opts = shuffle([q.good, ...q.bad]);
  el.innerHTML = `<h1 class="page">Quiz</h1><div class="quiz"><div class="progress"><i style="width:${(r.i / r.qs.length) * 100}%"></i></div>
    <div class="muted">Question ${r.i + 1} / ${r.qs.length}</div><div class="q">${q.q}</div>
    ${opts.map((o, i) => `<button class="opt" data-i="${i}">${sc(o)}</button>`).join('')}
    <div id="fb"></div></div>`;
  let answered = false;
  el.querySelectorAll('.opt').forEach(b => b.onclick = () => {
    if (answered) return; answered = true;
    const good = opts[+b.dataset.i] === q.good;
    el.querySelectorAll('.opt').forEach((x, i) => { if (opts[i] === q.good) x.classList.add('good'); else if (x === b) x.classList.add('bad'); });
    if (good) r.ok++; else r.wrong.push(q);
    el.querySelector('#fb').innerHTML = `<p><b>${good ? 'Correct.' : 'Incorrect.'}</b> ${sc(q.explain || '')} ${q.fid && fiche(q.fid) ? `<a href="#/fiche/${q.fid}">Voir la fiche</a>` : ''}</p><button class="btn" id="nx">${r.i + 1 < r.qs.length ? 'Suivant' : 'Voir le résultat'}</button>`;
    el.querySelector('#nx').onclick = () => { r.i++; playQuiz(el); };
  });
}

// ---------- Cartes memoire ----------
const DAYS = [0, 1, 3, 7, 21];
function leit() { const p = progress(); p.leitner = p.leitner || {}; return p; }
function drugCards() {
  return drugs().map(d => {
    const d0 = document.createElement('div'); d0.innerHTML = d.html;
    const first = d0.querySelector('p'); const brand = first && !first.querySelector('.lab') ? first.textContent.trim() : '';
    const F = d.fields;
    const ln = (l, k) => F[k] && !empty(F[k]) ? `<p><b>${l}</b> : ${esc(clip(F[k], 260))}</p>` : '';
    return { key: 'd:' + d.id, fid: d.id, front: `<div class="rec">${esc(d.title)}<div class="muted">${esc(brand)}</div></div>`,
      back: ln('Classe', 'classe') + ln('Présentation', 'presentation') + ln('Indications', 'indication') + ln('Contre-indications', 'contre') + ln('Délai d’action', 'delai') + ln('Durée d’action', 'duree') + ln('Effets', 'effets') };
  });
}
function clozeCards() {
  return clozeItems().map((c, i) => ({ key: 'c:' + c.fid + ':' + norm(c.text).slice(0, 40), fid: c.fid,
    front: `<div class="muted" style="text-align:center">${esc(c.title)}</div><div class="cloze">${sc(c.text.slice(0, c.idx))}<b>[ … ]</b>${sc(c.text.slice(c.idx + c.ans.length))}</div>`,
    back: `<div class="cloze">${sc(c.text.slice(0, c.idx))}<b>${sc(c.ans)}</b>${sc(c.text.slice(c.idx + c.ans.length))}</div>` }));
}
function persoCards() {
  return (S.data.custom.cards || []).filter(c => c.front).map((c, i) => ({ key: 'p:' + (c.id || i), fid: c.fid || '', front: `<div class="rec">${esc(c.front)}</div>`, back: `<div>${esc(c.back || '').replace(/\n/g, '<br>')}</div>` }));
}
let deck = null;
export function renderCards(el) {
  if (deck) return playCard(el);
  const p = leit();
  const sets = { med: drugCards(), dose: clozeCards(), perso: persoCards() };
  const due = c => { const s = p.leitner[c.key]; return !s || s.due <= Date.now(); };
  el.innerHTML = `<h1 class="page">Cartes mémoire</h1><div class="quiz">
    <p>Révision espacée : une carte réussie revient plus tard, une carte ratée revient vite.</p>
    <label class="f"><input type="checkbox" id="k-med" checked> Médicaments : nom au recto, fiche de synthèse au verso <span class="muted">(${sets.med.length})</span></label>
    <label class="f"><input type="checkbox" id="k-dose" checked> Doses des protocoles (texte à trous) <span class="muted">(${sets.dose.length})</span></label>
    <label class="f"><input type="checkbox" id="k-perso" ${sets.perso.length ? 'checked' : ''}> Mes cartes <span class="muted">(${sets.perso.length})</span></label>
    <label class="f"><input type="checkbox" id="k-all"> Réviser aussi les cartes pas encore dues</label>
    <label class="f">Cartes par séance <select id="k-n"><option>10</option><option selected>20</option><option>50</option></select></label>
    <p class="bar"><button class="btn" id="go">Démarrer</button></p></div>`;
  el.querySelector('#go').onclick = () => {
    let cs = [];
    for (const k of ['med', 'dose', 'perso']) if (el.querySelector('#k-' + k).checked) cs = cs.concat(sets[k]);
    if (!el.querySelector('#k-all').checked) cs = cs.filter(due);
    if (!cs.length) return toast('Aucune carte due. Cochez « Réviser aussi les cartes pas encore dues ».');
    cs.sort((a, b) => (p.leitner[a.key]?.box || 0) - (p.leitner[b.key]?.box || 0) + (Math.random() - .5));
    deck = { cs: cs.slice(0, +el.querySelector('#k-n').value), i: 0, flip: false, ok: 0 };
    playCard(el);
  };
}
function playCard(el) {
  const d = deck;
  if (d.i >= d.cs.length) {
    el.innerHTML = `<h1 class="page">Séance terminée</h1><div class="quiz"><p style="font-size:1.3rem"><b>${d.ok} / ${d.cs.length}</b> cartes sues</p><p class="bar"><button class="btn" id="again">Nouvelle séance</button></p></div>`;
    el.querySelector('#again').onclick = () => { deck = null; renderCards(el); }; return;
  }
  const c = d.cs[d.i];
  el.innerHTML = `<h1 class="page">Cartes mémoire</h1><div class="progress"><i style="width:${(d.i / d.cs.length) * 100}%"></i></div>
    <div class="muted">Carte ${d.i + 1} / ${d.cs.length} · cliquez pour retourner</div>
    <div class="flash" id="fl">${d.flip ? c.back : c.front}</div>
    ${d.flip ? `<div class="bar"><button class="btn ok" id="y">Je savais</button><button class="btn ko" id="n">À revoir</button>${c.fid && fiche(c.fid) ? `<a class="btn sec" href="#/fiche/${c.fid}">Voir la fiche</a>` : ''}</div>` : ''}`;
  el.querySelector('#fl').onclick = () => { if (!d.flip) { d.flip = true; playCard(el); } };
  if (d.flip) {
    const rate = good => {
      const p = leit(); const s = p.leitner[c.key] || { box: 0 };
      s.box = good ? Math.min(s.box + 1, DAYS.length - 1) : 0; s.due = Date.now() + DAYS[s.box] * 86400000;
      p.leitner[c.key] = s; setProgress(p); if (good) d.ok++; d.i++; d.flip = false; playCard(el);
    };
    el.querySelector('#y').onclick = () => rate(true); el.querySelector('#n').onclick = () => rate(false);
  }
}

// ---------- Entrainement ECG : choquable ou non ? ----------
// Role : page d'entrainement a la lecture rapide de tracés en arret cardiaque (choquable / non choquable / artefact), a partir de data/ecg-drill.js (cree par tools/make_ecg_drill.py). Appelee par : route (#/rythmes).
let drill = null;
export function renderRythmes(el) {
  const all = window.__ECGDRILL__ || [];
  if (drill && drill.i < drill.qs.length) return playDrill(el);
  if (drill && drill.done) return endDrill(el);
  el.innerHTML = `<h1 class="page">Rythmes : choquable ou non ?</h1><div class="quiz">
    <p>Un tracé s’affiche. Le patient est décrit. Choisissez : <b>choquable</b>, <b>non choquable</b> ou <b>artéfact</b>. L’explication s’affiche ensuite.</p>
    <p class="muted">Tracés simulés en dérivation II, 25 mm/s (1 gros carreau = 0,2 s). ${all.length} tracés disponibles, tirés au hasard. Règle de la fiche « Arrêt cardiaque de l’adulte » de l’Application SMURBMPM : FV et TV sans pouls = choquables ; asystolie et activité électrique sans pouls = non choquables.</p>
    <label>Nombre de tracés <select id="dn"><option>10</option><option selected>15</option><option>${all.length}</option></select></label>
    <p class="bar"><button class="btn" id="dgo">Démarrer</button></p></div>`;
  el.querySelector('#dgo').onclick = () => {
    const n = +el.querySelector('#dn').value;
    drill = { qs: shuffle(all).slice(0, n), i: 0, ok: 0, wrong: [], done: false };
    playDrill(el);
  };
}
function playDrill(el) {
  const r = drill, q = r.qs[r.i];
  if (!q) { r.done = true; return endDrill(el); }
  el.innerHTML = `<h1 class="page">Rythmes : choquable ou non ?</h1><div class="quiz"><div class="progress"><i style="width:${(r.i / r.qs.length) * 100}%"></i></div>
    <div class="muted">Tracé ${r.i + 1} / ${r.qs.length}</div><p><i>${sc(q.cas)}</i></p><p class="ecg"><img src="${q.img}" alt="Tracé ECG simulé"></p>
    <button class="opt" data-c="choc">Choquable</button><button class="opt" data-c="nonchoc">Non choquable</button><button class="opt" data-c="artefact">Artéfact : ne pas choquer</button><div id="fb"></div></div>`;
  let answered = false;
  el.querySelectorAll('.opt').forEach(b => b.onclick = () => {
    if (answered) return; answered = true;
    const good = b.dataset.c === q.cat;
    el.querySelectorAll('.opt').forEach(x => { if (x.dataset.c === q.cat) x.classList.add('good'); else if (x === b) x.classList.add('bad'); });
    if (good) r.ok++; else r.wrong.push(q);
    el.querySelector('#fb').innerHTML = `<p><b>${good ? 'Correct.' : 'Incorrect.'}</b> ${esc(q.rythme)}. ${sc(q.expl)}</p><button class="btn" id="nx">${r.i + 1 >= r.qs.length ? 'Voir le résultat' : 'Suivant'}</button>`;
    el.querySelector('#nx').onclick = () => { r.i++; playDrill(el); };
  });
}
function endDrill(el) {
  const r = drill;
  el.innerHTML = `<h1 class="page">Résultat</h1><div class="quiz"><p style="font-size:1.4rem"><b>${r.ok} / ${r.qs.length}</b> tracés bien classés</p>
    ${r.wrong.length ? '<h3>À revoir</h3>' + r.wrong.map(w => `<p class="ecg"><img src="${w.img}" alt=""><br><b>${esc(w.rythme)}</b></p>`).join('') : '<p>Aucune erreur.</p>'}
    <p class="bar"><button class="btn" id="again">Nouvel entraînement</button> <a class="btn" href="#/fiche/lire-un-ecg-pas-a-pas">Revoir la fiche « Lire un ECG »</a></p></div>`;
  el.querySelector('#again').onclick = () => { drill = null; renderRythmes(el); };
}

export const resetStudy = () => { run = null; deck = null; drill = null; };
