// Application principale. Role : routeur (#/...), pages Sommaire, Partie, Categorie, Fiche, Recherche ;
// branche les autres modules (study.js, editor.js). Utilise : store.js. Charge par : index.html.
import { S, loadData, fiche, sorted, catOf, partOf, esc, norm, plain, slug, mark, status, setLast, progress, toast } from './store.js';
import { renderQuiz, renderCards, resetStudy } from './study.js';
import { renderEdit, renderAdmin, renderPdfPage } from './editor.js';

const view = document.getElementById('view');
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
      const cats = S.data.categories.filter(c => c.part === pt.id); const n = S.data.fiches.filter(f => f.part === pt.id).length;
      return `<div class="card"><a href="#/part/${pt.id}" style="text-decoration:none"><h3>${esc(pt.title)}</h3></a><div class="muted">${n} fiche${n > 1 ? 's' : ''}</div>
        <div class="chips">${pt.id === 'protocoles' ? cats.map(c => `<a class="chip" href="#/cat/${c.id}">${esc(c.title)}</a>`).join('') : ''}</div></div>`;
    }).join('')}</div>
    <div class="card" style="margin-top:.8rem"><b>Ma progression</b> <span class="muted">${ok} / ${total} fiches maîtrisées sur cet appareil</span>
      <div class="progress"><i style="width:${total ? ok / total * 100 : 0}%"></i></div>
      ${rev.length ? `<div class="muted">À revoir :</div><div class="chips">${rev.map(f => `<a class="chip rev" href="#/fiche/${f.id}">${esc(f.title)}</a>`).join('')}</div>` : ''}
      ${p.last && fiche(p.last) ? `<p class="muted">Dernière fiche consultée : <a href="#/fiche/${p.last}">${esc(fiche(p.last).title)}</a></p>` : ''}</div>`;
}
function partPage(id) {
  const pt = partOf(id); if (!pt) return notFound();
  const cats = S.data.categories.filter(c => c.part === id);
  view.innerHTML = `<div class="crumb"><a href="#/">Sommaire</a></div><h1 class="page">${esc(pt.title)}</h1>` +
    cats.map(c => { const fs = sorted().filter(f => f.category === c.id); if (!fs.length) return ''; return (cats.length > 1 ? `<h2 id="${c.id}">${esc(c.title)}</h2>` : '') + fList(fs); }).join('');
}
function catPage(id) {
  const c = catOf(id); if (!c) return notFound();
  const pt = partOf(c.part);
  view.innerHTML = `<div class="crumb"><a href="#/">Sommaire</a> › <a href="#/part/${pt.id}">${esc(pt.title)}</a></div><h1 class="page">${esc(c.title)}</h1>` + fList(sorted().filter(f => f.category === id));
}
function liensPage() {
  const L = S.data.custom.links || [];
  view.innerHTML = `<h1 class="page">Liens utiles</h1><p class="muted">Sites externes : ils s’ouvrent dans un nouvel onglet et demandent une connexion internet. Les liens se modifient dans Gestion.</p>` +
    (L.length ? L.map(l => `<a class="card" style="margin:.5rem 0" href="${esc(l.url)}" target="_blank" rel="noopener noreferrer"><h3>${esc(l.title)} ↗</h3><div class="muted">${esc(l.note || '')}</div><div class="muted">${esc(l.url)}</div></a>`).join('') : '<p>Aucun lien.</p>');
}
function notFound() { view.innerHTML = '<h1 class="page">Page introuvable</h1><p><a href="#/">Retour au sommaire</a></p>'; }

function fichePage(id) {
  const f = fiche(id); if (!f) return notFound();
  setLast(id);
  const pt = partOf(f.part), c = catOf(f.category);
  const sib = sorted().filter(x => x.part === f.part); const i = sib.findIndex(x => x.id === id);
  const st = status(id);
  view.innerHTML = `<div class="crumb"><a href="#/">Sommaire</a> › <a href="#/part/${pt.id}">${esc(pt.title)}</a> › <a href="#/cat/${c.id}">${esc(c.title)}</a></div>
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
  view.querySelector('#body').addEventListener('click', e => {
    const fp = e.target.closest('section.chap'); if (fp && view.querySelector('#art').classList.contains('veil')) { fp.classList.toggle('show'); return; }
    const a = e.target.closest('a'); if (!a) return;
    const h = a.getAttribute('href') || '';
    if (h.startsWith('#') && !h.startsWith('#/')) {
      e.preventDefault();
      const key = slug(decodeURIComponent(h.slice(1))); const key2 = slug(a.textContent);
      const t = S.data.fiches.find(x => x.id === key || slug(x.title) === key) || S.data.fiches.find(x => slug(x.title) === key2 || x.id === key2);
      if (t) location.hash = '#/fiche/' + t.id; else toast('Renvoi interne non résolu : ' + a.textContent.trim());
    } else if (/^https?:/.test(h)) { a.target = '_blank'; a.rel = 'noopener'; }
  });
  window.scrollTo(0, 0);
}
function searchPage(q) {
  const r = search(q);
  view.innerHTML = `<h1 class="page">Recherche : « ${esc(q)} »</h1><p class="muted">${r.length} résultat${r.length > 1 ? 's' : ''}</p>` +
    r.map(x => `<a class="card" style="margin:.4rem 0" href="#/fiche/${x.id}"><h3>${esc(x.title)}</h3><span class="chip">${esc(KIND_LABEL[fiche(x.id).kind] || '')}</span><div class="snip">${x.sn}</div></a>`).join('');
}

// ---------- Routeur ----------
function route() {
  const h = decodeURIComponent(location.hash.slice(1) || '/'); const [, r, a] = h.split('/');
  document.querySelectorAll('#nav a').forEach(n => n.classList.toggle('on', n.dataset.r === (r || 'home') || (n.dataset.r === 'home' && ['part', 'cat', 'fiche', 'search'].includes(r))));
  if (r !== 'quiz' && r !== 'cartes') resetStudy();
  switch (r) {
    case undefined: case '': return home();
    case 'part': return partPage(a);
    case 'cat': return catPage(a);
    case 'fiche': return fichePage(a);
    case 'search': return searchPage(h.slice('/search/'.length));
    case 'quiz': return renderQuiz(view);
    case 'cartes': return renderCards(view);
    case 'edit': return renderEdit(view, a);
    case 'admin': return renderAdmin(view);
    case 'pdf': return renderPdfPage(view);
    case 'liens': return liensPage();
    default: return notFound();
  }
}
const qi = document.getElementById('q');
document.getElementById('sform').addEventListener('submit', e => { e.preventDefault(); if (qi.value.trim()) location.hash = '#/search/' + encodeURIComponent(qi.value.trim()); });
let tm; qi.addEventListener('input', () => { clearTimeout(tm); tm = setTimeout(() => { if (qi.value.trim().length > 1) location.hash = '#/search/' + encodeURIComponent(qi.value.trim()); }, 350); });
window.addEventListener('hashchange', route);

(async () => {
  try {
    await loadData();
    if (S.data.meta.logo) document.getElementById('logo').src = S.data.meta.logo;
    route();
  } catch (e) { view.innerHTML = '<h1 class="page">Chargement impossible</h1><p>Le site doit être ouvert depuis un serveur web (pas en double-cliquant sur index.html). Détail : ' + esc(e.message) + '</p>'; }
  if ('serviceWorker' in navigator && location.protocol.startsWith('http')) navigator.serviceWorker.register('sw.js').catch(() => { });
})();
