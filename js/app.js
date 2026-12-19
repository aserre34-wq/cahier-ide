// Application principale. Role : routeur (#/...), pages Sommaire, Partie, Categorie, Fiche, Recherche ;
// branche les autres modules (study.js, editor.js). Utilise : store.js. Charge par : index.html.
import { S, loadData, fiche, sorted, catOf, partOf, esc, norm, plain, slug, mark, status, setLast, progress, toast } from './store.js';
import { renderQuiz, renderCards, renderRythmes, resetStudy } from './study.js';
import { renderEdit, renderAdmin, renderPdfPage } from './editor.js';

const view = document.getElementById('view');

// Role : affiche sous chaque lien PDF un apercu en images (3 premieres pages), lisible sur tout navigateur sans lecteur PDF integre. Utilise : window.__PDFPREV__ (data/pdfprev.js) et img/pdfprev/. Appele par : l'observateur ci-dessous.
function decoratePdf(root) {
  const man = window.__PDFPREV__ || {};
  root.querySelectorAll('.pdfobj:not([data-done])').forEach(o => {
    o.dataset.done = '1';
    const stem = (o.dataset.src || '').replace(/^.*\//, '').replace(/\.pdf$/i, ''), m = man[stem], b = o.querySelector('.pdfshow');
    if (!m) { if (b) b.remove(); return; }
    const pv = document.createElement('div'); pv.className = 'pdfprev';
    const cap = o.closest('.mode') ? Math.min(m.n, 3) : m.n; // page des modes d'emploi : 3 pages d'apercu au maximum
    for (let i = 1; i <= cap; i++) { const im = document.createElement('img'); im.src = 'img/pdfprev/' + stem + '-' + i + '.jpg'; im.alt = 'Aperçu du PDF, page ' + i; im.loading = 'lazy'; pv.appendChild(im); }
    if (m.total > cap) { const p = document.createElement('p'); p.className = 'muted'; p.textContent = 'Aperçu des ' + cap + ' premières pages sur ' + m.total + '. Utilisez « Ouvrir le PDF » pour lire la suite.'; pv.appendChild(p); }
    o.appendChild(pv); if (b) b.textContent = 'Masquer l’aperçu';
  });
}
new MutationObserver(() => decoratePdf(view)).observe(view, { childList: true, subtree: true });
const KIND_LABEL = { protocole: 'Protocole', materiel: 'Matériel', technique: 'Fiche technique', therapeutique: 'Médicament', intro: 'Introduction' };

// ---------- Recherche plein texte (hors ligne, insensible aux accents) ----------
let idx = null, idxKey = '';
function buildIndex() {
  const key = S.data.meta.build + ':' + S.data.fiches.reduce((a, f) => a + (f.html || '').length, 0) + ':' + S.data.fiches.length;
  if (idx && idxKey === key) return idx;
  idx = S.data.fiches.map(f => { const t = plain(f.html); return { id: f.id, title: f.title, tn: norm(f.title), text: t, xn: norm(t) }; });
  idxKey = key; return idx;
}
const accent = t => t.replace(/[aeiouycn]/g, c => ({ a: '[aàâä]', e: '[eéèêë]', i: '[iîï]', o: '[oôö]', u: '[uùûü]', y: '[yÿ]', c: '[cç]', n: 'n' }[c])).replace(/oe/g, '(?:oe|œ)');
export function search(q) {
  const toks = norm(q).split(/\s+/).filter(Boolean); if (!toks.length) return [];
  const res = [];
  for (const d of buildIndex()) {
    if (!toks.every(t => d.tn.includes(t) || d.xn.includes(t))) continue;
    let sc = 0;
    for (const t of toks) {
      if (d.tn.startsWith(t)) sc += 60; else if (d.tn.includes(t)) sc += 40;
      let n = 0, p = -1; while (n < 10 && (p = d.xn.indexOf(t, p + 1)) >= 0) n++; sc += n;
    }
    res.push({ d, sc });
  }
  res.sort((a, b) => b.sc - a.sc);
  return res.slice(0, 60).map(r => {
    const segs = r.d.text.split(/(?<=[.;:!?])\s+/);
    const seg = segs.find(s => toks.every(t => norm(s).includes(t))) || segs.find(s => toks.some(t => norm(s).includes(t))) || '';
    let sn = esc(seg.length > 220 ? seg.slice(0, 220) + '…' : seg);
    for (const t of toks) sn = sn.replace(new RegExp('(' + accent(t) + ')', 'gi'), '<mark>$1</mark>');
    return { id: r.d.id, title: r.d.title, sn };
  });
}

// ---------- Pages ----------
const fList = fs => `<ul class="liste">${fs.map(f => { const st = status(f.id); return `<li><a href="#/fiche/${f.id}"><span>${esc(f.title)}</span><span class="muted">${st === 'ok' ? '✓ ' : st === 'revoir' ? '↻ ' : ''}${f.kind === 'therapeutique' && f.fields && f.fields.classe ? esc(f.fields.classe.replace(/\.$/, '')) : ''}</span></a></li>`; }).join('')}</ul>`;

function home() {
  const p = progress(); const rev = Object.entries(p.fiches || {}).filter(([id, v]) => v.s === 'revoir' && fiche(id)).map(([id]) => fiche(id));
  const ok = Object.entries(p.fiches || {}).filter(([id, v]) => v.s === 'ok' && fiche(id)).length;
  const total = S.data.fiches.length;
  view.innerHTML = `<h1 class="page">${esc(S.data.meta.title)}</h1>
    ${S.stale ? '<div class="banner">Une nouvelle version du cahier est livrée avec le site, mais vous avez des modifications locales. Gestion → « Revenir à la version du site » pour la récupérer.</div>' : ''}
    <div class="grid">${S.data.parts.map(pt => {
      const cats = S.data.categories.filter(c => c.part === pt.id);
      // Liens de la carte : categories pour les protocoles, fiches pour les autres parties (sans les introductions).
      const links = pt.id === 'protocoles' ? cats.map(c => `<a class="chip" href="#/cat/${c.id}">${esc(c.title)}</a>`) : sorted().filter(f => f.part === pt.id && (f.kind !== 'intro' || f.id === 'intro-materiel-ar')).map(f => `<a class="chip" href="#/fiche/${f.id}">${esc(f.title)}</a>`);
      return `<div class="card${pt.id === 'therapeutique' ? ' wide' : ''}"><a href="#/part/${pt.id}" style="text-decoration:none"><h3>${esc(pt.title)}</h3></a>
        <div class="chips${links.length > 20 ? ' sm' : ''}">${links.join('')}</div></div>`;
    }).join('')}</div>
    <div class="card" style="margin-top:.8rem"><b>Ma progression</b> <span class="muted">${ok} / ${total} fiches maîtrisées sur cet appareil</span>
      <div class="progress"><i style="width:${total ? ok / total * 100 : 0}%"></i></div>
      ${rev.length ? `<div class="muted">À revoir :</div><div class="chips">${rev.map(f => `<a class="chip rev" href="#/fiche/${f.id}">${esc(f.title)}</a>`).join('')}</div>` : ''}
      ${p.last && fiche(p.last) ? `<p class="muted">Dernière fiche consultée : <a href="#/fiche/${p.last}">${esc(fiche(p.last).title)}</a></p>` : ''}</div>`;
  view.insertAdjacentHTML('beforeend', '<p class="muted" style="text-align:center;margin-top:1.2rem">Conception du site : ISG 1G (MP) Arnaud SERRE</p>');
}
function partPage(id) {
  const pt = partOf(id); if (!pt) return notFound();
  const cats = S.data.categories.filter(c => c.part === id);
  view.innerHTML = `<div class="crumb"><a href="#/">Sommaire</a> › <span>${esc(pt.title)}</span></div><h1 class="page">${esc(pt.title)}</h1>` +
    cats.map(c => { const fs = sorted().filter(f => f.category === c.id); if (!fs.length) return ''; return (cats.length > 1 ? `<h2 id="${c.id}">${esc(c.title)}</h2>` : '') + fList(fs); }).join('');
}
function catPage(id) {
  const c = catOf(id); if (!c) return notFound();
  const pt = partOf(c.part);
  view.innerHTML = `<div class="crumb"><a href="#/">Sommaire</a> › <a href="#/part/${pt.id}">${esc(pt.title)}</a> › <span>${esc(c.title)}</span></div><h1 class="page">${esc(c.title)}</h1>` + fList(sorted().filter(f => f.category === id));
}
function liensPage() {
  const L = S.data.custom.links || [];
  view.innerHTML = `<h1 class="page">Liens utiles</h1><p class="muted">Sites externes : ils s’ouvrent dans un nouvel onglet et demandent une connexion internet. Les liens se modifient dans Gestion.</p>` +
    (L.length ? L.map(l => `<a class="card" style="margin:.5rem 0" href="${esc(l.url)}" target="_blank" rel="noopener noreferrer"><h3>${esc(l.title)} ↗</h3><div class="muted">${esc(l.note || '')}</div><div class="muted">${esc(l.url)}</div></a>`).join('') : '<p>Aucun lien.</p>');
}
// Page Credits. Role : affiche les redacteurs du cahier (liste et visas lus dans les donnees du Word) et le credit du site. Appelee par : route (#/credits).
// Role : transforme le tableau de visas du Word en liste propre (etape, fonction, noms), sans dates ni cases visa vides. Utilise par : creditsPage.
function visaList(tbl) {
  const d = document.createElement('div'); d.innerHTML = tbl;
  const heads = [...d.querySelectorAll('th')].map(t => t.textContent.trim());
  const cells = [...d.querySelectorAll('tbody td')];
  const rows = cells.slice(0, 1).map((c, i) => {
    let fn = '', names = [];
    c.querySelectorAll('p').forEach(p => { const t = p.textContent.replace(/\u00a0/g, ' ').trim(); if (/^Fonction/.test(t)) fn = t.replace(/^Fonction\s*:\s*/, ''); else if (/^Nom/.test(t)) names.push(t.replace(/^Nom\s*:\s*/, '')); else if (t && !/^(Date|Visa)/.test(t)) names.push(t); });
    return `<li><b>${esc(heads[i] || '')}</b> : ${names.map(esc).join(', ')}${fn ? ` <span class="muted">(${esc(fn)})</span>` : ''}</li>`;
  });
  return `<ul>${rows.join('')}</ul>`;
}
function creditsPage() {
  const m = S.data.meta, fr = m.front || '';
  const li = (fr.match(/<ul>[\s\S]*?<\/ul>/) || [''])[0];
  view.innerHTML = `<h1 class="page">Crédits</h1><article class="fiche">
    <h3>Cahier de bonnes pratiques et recommandations IDE du BMPM</h3>
    <p><b>Infirmiers ayant participé à la rédaction du cahier d’intervention</b></p>${li}
    ${visaList((m.cover || {}).visa_table || '')}
    <p class="muted">${esc(m.unit || '')} · ${esc(m.service || '')}</p></article>`;
}
function notFound() { view.innerHTML = '<h1 class="page">Page introuvable</h1><p><a href="#/">Retour au sommaire</a></p>'; }

// Page fiche. Role : affiche une fiche ; 'anchor' (optionnel, 3e segment de la route) fait defiler jusqu'au sous-titre voulu. Appelee par : route (#/fiche/<id>[/<ancre>]).
function fichePage(id, anchor) {
  const f = fiche(id); if (!f) return notFound();
  setLast(id);
  const pt = partOf(f.part), c = catOf(f.category);
  const sib = sorted().filter(x => x.part === f.part); const i = sib.findIndex(x => x.id === id);
  const st = status(id);
  // Fil d'Ariane : Sommaire > Partie > (Categorie si differente de la partie) > Fiche.
  view.innerHTML = `<div class="crumb"><a href="#/">Sommaire</a> › <a href="#/part/${pt.id}">${esc(pt.title)}</a>${slug(c.title) !== slug(pt.title) ? ` › <a href="#/cat/${c.id}">${esc(c.title)}</a>` : ''} › <span>${esc(f.title)}</span></div>
    <div class="bar"><span class="status"><button class="btn ${st === 'ok' ? 'ok' : 'sec'}" id="b-ok">✓ Maîtrisée</button><button class="btn ${st === 'revoir' ? 'ko' : 'sec'}" id="b-rev">↻ À revoir</button></span>
      ${f.kind === 'therapeutique' ? '<button class="btn sec" id="b-veil">Masquer pour réviser</button>' : ''}
      <a class="btn sec" href="print.html?fiche=${encodeURIComponent(id)}" target="_blank" rel="noopener">PDF de la fiche</a>
      <a class="btn sec" href="#/edit/${id}">Modifier</a></div>
    <article class="fiche" id="art"><h2 class="ft">${esc(f.title)}</h2><div id="body">${f.html}</div></article>
    <div class="pn"><a class="btn sec" href="${i > 0 ? '#/fiche/' + sib[i - 1].id : '#/part/' + pt.id}">‹ ${i > 0 ? esc(sib[i - 1].title) : 'Liste'}</a><a class="btn sec" href="#/part/${pt.id}">Liste</a><a class="btn sec" href="${i < sib.length - 1 ? '#/fiche/' + sib[i + 1].id : '#/part/' + pt.id}">${i < sib.length - 1 ? esc(sib[i + 1].title) : 'Liste'} ›</a></div>`;
  const set = s => { mark(id, status(id) === s ? '' : s); fichePage(id); };
  view.querySelector('#b-ok').onclick = () => set('ok'); view.querySelector('#b-rev').onclick = () => set('revoir');
  const vb = view.querySelector('#b-veil');
  if (vb) vb.onclick = () => { const a = view.querySelector('#art'); a.classList.toggle('veil'); vb.textContent = a.classList.contains('veil') ? 'Afficher tout' : 'Masquer pour réviser'; };
  // mini-sommaire des sous-titres (fiches longues)
  const hs = [...view.querySelectorAll('#body h3')];
  if (hs.length >= 3) {
    const nav = document.createElement('nav'); nav.className = 'toc'; nav.innerHTML = '<b>Dans cette fiche</b>' + hs.map((h, k) => `<a data-h="${k}">${esc(h.textContent.trim())}</a>`).join('');
    nav.onclick = e => { const a = e.target.closest('a[data-h]'); if (a) hs[+a.dataset.h].scrollIntoView({ behavior: 'smooth', block: 'start' }); };
    view.querySelector('#body').before(nav);
  }
  view.querySelector('#body').addEventListener('click', e => {
    // PDF integres : afficher / masquer le lecteur
    const pb = e.target.closest('.pdfshow');
    if (pb) { const o = pb.closest('.pdfobj'), pv = o.querySelector('.pdfprev'); if (pv) { pv.hidden = !pv.hidden; pb.textContent = pv.hidden ? 'Afficher l’aperçu' : 'Masquer l’aperçu'; } return; }
    // agrandissement des images
    const im = e.target.closest('img');
    if (im && !im.closest('a, td, th, li, .sc, .lab') && !view.querySelector('#body[contenteditable]')) {
      const lb = document.createElement('div'); lb.className = 'lb'; lb.innerHTML = '<img alt="">'; lb.firstChild.src = im.src;
      const close = () => { lb.remove(); document.removeEventListener('keydown', esc2); }; const esc2 = ev => { if (ev.key === 'Escape') close(); };
      lb.onclick = close; document.addEventListener('keydown', esc2); document.body.appendChild(lb); return;
    }
    const fp = e.target.closest('section.chap'); if (fp && view.querySelector('#art').classList.contains('veil')) { fp.classList.toggle('show'); return; }
    const a = e.target.closest('a'); if (!a) return;
    const h = a.getAttribute('href') || '';
    // Appel de note : on affiche une bulle avec le texte complet de la note (au lieu de sauter en bas de page).
    if (a.classList.contains('footnote-ref') && !view.querySelector('#body[contenteditable]')) { e.preventDefault(); noteBubble(a, !matchMedia('(hover:hover)').matches); return; }
    if (h.startsWith('#') && !h.startsWith('#/')) {
      e.preventDefault();
      // Ancre locale (notes de bas de page fn3/fnref3...) : on reste dans la fiche affichee, avant toute recherche dans les autres fiches.
      const loc = [...view.querySelectorAll('[id]')].find(x => x.id === decodeURIComponent(h.slice(1)));
      if (loc) { loc.scrollIntoView({ block: 'center' }); return; }
      const key = slug(decodeURIComponent(h.slice(1))); const key2 = slug(a.textContent);
      const t = S.data.fiches.find(x => x.id === key || slug(x.title) === key) || S.data.fiches.find(x => slug(x.title) === key2 || x.id === key2);
      // Repli : on cherche aussi un sous-titre (h2/h3 id) portant ce nom dans toutes les fiches.
      let hd = null; if (!t) { for (const x of S.data.fiches) { const m = x.html.match(new RegExp('id="(' + key.replace(/[^a-z0-9-]/g, '') + ')"')); if (m) { hd = [x.id, m[1]]; break; } } }
      if (t) location.hash = '#/fiche/' + t.id; else if (hd) location.hash = '#/fiche/' + hd[0] + '/' + hd[1]; else toast('Renvoi interne non résolu : ' + a.textContent.trim());
    } else if (/^https?:/.test(h)) { a.target = '_blank'; a.rel = 'noopener'; }
  });
  window.scrollTo({ top: 0, behavior: 'instant' });
  if (anchor) { const go = () => { const t = [...view.querySelectorAll('#body [id]')].find(x => x.id === anchor); if (t) t.scrollIntoView({ block: 'start', behavior: 'instant' }); }; setTimeout(go, 60); setTimeout(go, 700); }
}

// Role : bulle d'explication d'une note de bas de page (survol sur ordinateur, clic ou toucher sur mobile).
// Utilise : la note <li id=...> de la fiche affichee. Appelee par : les gestionnaires de clic et de survol de la fiche.
function noteBubble(a, toggle) {
  const old = document.querySelector('.fnbub'); const same = old && old._a === a; if (old) old.remove();
  if (toggle && same) return;
  const li = document.getElementById(decodeURIComponent((a.getAttribute('href') || '').slice(1))); if (!li) return;
  const b = document.createElement('div'); b.className = 'fnbub'; b.setAttribute('role', 'tooltip'); b._a = a;
  b.innerHTML = li.innerHTML.replace(/<a[^>]*footnote-back[^>]*>.*?<\/a>/g, '');
  document.body.appendChild(b);
  const r = a.getBoundingClientRect(), w = b.offsetWidth;
  b.style.left = Math.max(8, Math.min(window.scrollX + r.left - 10, window.scrollX + document.documentElement.clientWidth - w - 8)) + 'px';
  b.style.top = (window.scrollY + r.bottom + 6) + 'px';
}
document.addEventListener('click', e => { if (!e.target.closest('.footnote-ref, .fnbub')) document.querySelector('.fnbub')?.remove(); });
document.addEventListener('keydown', e => { if (e.key === 'Escape') document.querySelector('.fnbub')?.remove(); });
document.addEventListener('mouseover', e => { const a = e.target.closest && e.target.closest('a.footnote-ref'); if (a && matchMedia('(hover:hover)').matches) noteBubble(a, false); });
document.addEventListener('mouseout', e => { const a = e.target.closest && e.target.closest('a.footnote-ref'); if (a && matchMedia('(hover:hover)').matches && !(e.relatedTarget && e.relatedTarget.closest && e.relatedTarget.closest('.fnbub'))) document.querySelector('.fnbub')?.remove(); });
window.addEventListener('hashchange', () => document.querySelector('.fnbub')?.remove());
function searchPage(q) {
  const r = search(q);
  view.innerHTML = `<h1 class="page">Recherche : « ${esc(q)} »</h1><p class="muted">${r.length} résultat${r.length > 1 ? 's' : ''}</p>` +
    r.map(x => `<a class="card" style="margin:.4rem 0" href="#/fiche/${x.id}"><h3>${esc(x.title)}</h3><span class="chip">${esc(KIND_LABEL[fiche(x.id).kind] || '')}</span><div class="snip">${x.sn}</div></a>`).join('');
}

// ---------- Routeur ----------
function route() {
  const h = decodeURIComponent(location.hash.slice(1) || '/'); const [, r, a, b] = h.split('/');
  document.querySelectorAll('#nav a').forEach(n => n.classList.toggle('on', n.dataset.r === (r || 'home') || (n.dataset.r === 'home' && ['part', 'cat', 'fiche', 'search'].includes(r))));
  if (r !== 'quiz' && r !== 'cartes' && r !== 'rythmes') resetStudy();
  switch (r) {
    case undefined: case '': return home();
    case 'part': return partPage(a);
    case 'cat': return catPage(a);
    case 'fiche': return fichePage(a, b);
    case 'search': return searchPage(h.slice('/search/'.length));
    case 'quiz': return renderQuiz(view);
    case 'rythmes': return renderRythmes(view);
    case 'cartes': return renderCards(view);
    case 'edit': return renderEdit(view, a);
    case 'admin': return renderAdmin(view);
    case 'pdf': return renderPdfPage(view);
    case 'liens': return liensPage();
    case 'credits': return creditsPage();
    default: return notFound();
  }
}
const qi = document.getElementById('q');
document.getElementById('sform').addEventListener('submit', e => { e.preventDefault(); if (qi.value.trim()) location.hash = '#/search/' + encodeURIComponent(qi.value.trim()); });
let tm; qi.addEventListener('input', () => { clearTimeout(tm); tm = setTimeout(() => { if (qi.value.trim().length > 1) location.hash = '#/search/' + encodeURIComponent(qi.value.trim()); }, 350); });
// Fil d'Ariane des pages annexes. Role : ajoute "Sommaire > Nom de la page" en tete des pages qui n'en ont pas (quiz, cartes, liens, credits, PDF, gestion, modification, recherche). Appele par : route (via routeCrumb).
const CRUMB_NAMES = { quiz: 'Quiz', rythmes: 'Rythmes ECG', cartes: 'Cartes mémoire', liens: 'Liens utiles', credits: 'Crédits', pdf: 'PDF', admin: 'Gestion', edit: 'Modification', search: 'Recherche' };
function routeCrumb() {
  const r = decodeURIComponent(location.hash.slice(1) || '/').split('/')[1];
  if (CRUMB_NAMES[r] && !view.querySelector('.crumb')) view.insertAdjacentHTML('afterbegin', `<div class="crumb"><a href="#/">Sommaire</a> › <span>${CRUMB_NAMES[r]}</span></div>`);
}
window.addEventListener('hashchange', () => { route(); routeCrumb(); });

(async () => {
  try {
    await loadData();
    if (S.data.meta.logo) document.getElementById('logo').src = S.data.meta.logo;
    route(); routeCrumb();
  } catch (e) { view.innerHTML = '<h1 class="page">Chargement impossible</h1><p>Le site doit être ouvert depuis un serveur web (pas en double-cliquant sur index.html). Détail : ' + esc(e.message) + '</p>'; }
// Sommaire des motifs de depart : defile jusqu'a l'encadre choisi (les ancres # sont deja prises par le routage).
// Utilise : fiche cat-motifs-de-depart (data-go). Appele par : clic dans la vue.
document.addEventListener('click', ev => { const a = ev.target.closest && ev.target.closest('[data-go]'); if (!a) return; ev.preventDefault(); const t = document.getElementById(a.dataset.go); if (t) t.scrollIntoView({ behavior: 'smooth', block: 'start' }); });
  if ('serviceWorker' in navigator && location.protocol.startsWith('http')) { const had = !!navigator.serviceWorker.controller; navigator.serviceWorker.addEventListener('controllerchange', () => { if (had && !window.__rl) { window.__rl = 1; location.reload(); } }); navigator.serviceWorker.register('sw.js', { updateViaCache: 'none' }).then(r => r.update()).catch(() => { }); }
})();
