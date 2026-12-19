// Composition du PDF. Role : assemble page de garde, version/visas, sommaire et fiches a partir du contenu courant,
// puis laisse paged.js paginer (numeros de page du sommaire, en-tete/pied) avant d'ouvrir l'impression.
// Utilise : store.js, vendor/paged.polyfill.min.js, css/print.css. Ouvert par : #/pdf et le bouton « PDF de la fiche ».
import { loadData, S, esc, today, sorted } from './store.js';

const q = new URLSearchParams(location.search);
const st = document.getElementById('status');
const say = t => { st.firstChild.textContent = t; };

// Renvois internes du site (#/fiche/ID, #/part/ID, #/cat/ID) -> ancres du PDF (#p-ID, #pt-ID, #ct-ID) pour que les liens fonctionnent dans le PDF.
const links = h => h.replace(/href="#\/fiche\/([^\/"]+)[^"]*"/g, 'href="#p-$1"').replace(/href="#\/part\/([^\/"]+)[^"]*"/g, 'href="#pt-$1"').replace(/href="#\/cat\/([^\/"]+)[^"]*"/g, 'href="#ct-$1"');
function section(f) {
  return `<section class="fiche k-${f.kind}" id="p-${f.id}"><h2 class="ft">${esc(f.title)}</h2>${links(f.html)}</section>`;
}
function compose(D) {
  const m = D.meta; const date = q.get('date') || m.updated || today();
  const only = q.get('fiche') ? [q.get('fiche')] : (q.get('ids') ? q.get('ids').split(',') : null);
  const part = q.get('part');
  let fs = sorted();
  if (only) fs = fs.filter(f => only.includes(f.id)); else if (part) fs = fs.filter(f => f.part === part);
  const full = !only && !part;
  const wantCover = q.get('cover') !== '0' && !q.get('fiche');
  const wantToc = q.get('toc') !== '0' && !q.get('fiche');

  let html = '';
  if (wantCover) {
    html += `<section class="cover"><img class="logo" src="${esc(m.logo)}" alt=""><div class="ctitle"><span>${esc(m.title)}</span></div><p class="cmention">${esc(m.subtitle)}</p></section>`;
    html += `<section class="front"><h1 class="nb">${esc(m.title)}</h1>${(m.cover || {}).version_table || ''}${(m.cover || {}).visa_table || ''}${m.front || ''}</section>`;
  }
  // regroupement parties > categories > fiches
  const byPart = D.parts.map(p => ({ p, cats: D.categories.filter(c => c.part === p.id).map(c => ({ c, fs: fs.filter(f => f.category === c.id) })).filter(x => x.fs.length) })).filter(x => x.cats.length);
  if (wantToc) {
    html += `<section class="toc" id="toc"><h1 class="nb">Table des matières</h1>`;
    for (const { p, cats } of byPart) {
      html += `<div class="t0"><a href="#pt-${p.id}">${esc(p.title)}</a></div>`;
      for (const { c, fs: cf } of cats) {
        const intro = cf.find(f => f.level === 1);
        if (!(cats.length === 1 && c.title === p.title)) html += `<div class="t1"><a href="#ct-${c.id}">${esc(c.title)}</a></div>`;
        for (const f of cf) if (f !== intro) html += `<div class="t2"><a href="#p-${f.id}">${esc(f.title)}</a></div>`;
      }
    }
    html += '</section>';
  } else html += '<div id="toc"></div>';
  for (const { p, cats } of byPart) {
    if (!only) html += `<section class="parttitle" id="pt-${p.id}"><h1 class="nb">${esc(p.title)}</h1></section>`;
    for (const { c, fs: cf } of cats) {
      const showCat = !only && !(cats.length === 1 && c.title === p.title);
      if (showCat) html += `<section class="cattitle" id="ct-${c.id}"><h1 class="nb">${esc(c.title)}</h1></section>`;
      for (const f of cf) html += section(f);
    }
  }
  return { html, date, full };
}

(async () => {
  try {
    await loadData();
    const { html, date } = compose(S.data);
    document.getElementById('doc').innerHTML = html;
    document.querySelector('#doc > section').classList.add('first');
    const dateCss = '@page{size:A4}';
    say('Chargement des images…');
    await Promise.all([...document.images].map(i => i.complete ? 0 : new Promise(r => { i.onload = i.onerror = r; })));
    await document.fonts.ready;
    say('Mise en page en cours (patientez)…');
    const prev = new Paged.Previewer();
    let n = 0; prev.on('page', () => { n++; if (n % 5 === 0) say('Mise en page : ' + n + ' pages…'); });
    const flow = await prev.preview(document.getElementById('doc').innerHTML, [window.__PRINT_CSS__ ? { 'print.css': window.__PRINT_CSS__ } : 'css/print.css', { 'date.css': dateCss }], document.body);
    // onglet lateral « Retour sommaire » (lien vers #toc) sur toutes les pages sauf couverture, page de garde et sommaire
    const pages = document.querySelectorAll('.pagedjs_page');
    // pied de page a droite sur deux lignes (date de mise a jour, numero de page), comme le cahier
    pages.forEach((pg, i) => { if (i === 0) return; const f = document.createElement('div'); f.className = 'pfoot'; f.innerHTML = 'Mis à jour le ' + esc(date) + '<br>Page ' + (i + 1) + ' sur ' + pages.length; pg.style.position = 'relative'; pg.appendChild(f); });
    pages.forEach((pg, i) => {
      if (i === 0 || pg.querySelector('.cover,.front,.toc')) return;
      const a = document.createElement('a'); a.className = 'sidetab'; a.href = '#toc'; a.textContent = 'Retour sommaire'; pg.style.position = 'relative'; pg.appendChild(a);
    });
    document.getElementById('doc').remove();
    window.__pagedDone = flow.total;
    st.innerHTML = 'Document prêt : ' + flow.total + ' pages. <button onclick="print()">Imprimer / Enregistrer en PDF</button>';
    if (!q.get('noprint')) setTimeout(() => window.print(), 400);
  } catch (e) { st.textContent = 'Erreur : ' + e.message; window.__pagedError = String(e.stack || e); }
})();
