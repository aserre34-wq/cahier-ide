// Edition et gestion. Role : editeur de fiche (texte riche), creation/suppression, informations de page de garde,
// export/import JSON, synchronisation avec un export Drupal, questions et cartes perso, page de reglage du PDF.
// Utilise : store.js. Appele par : app.js (routes #/edit, #/admin, #/pdf).
import { EXPORT_SCRIPT } from './exportscript.js';
import { S, saveData, resetData, fiche, sorted, catOf, partOf, esc, norm, plain, slug, toast, download, today, parseDrugFields, kvDel } from './store.js';

const KIND_OF_PART = id => (S.data.parts.find(p => p.id === id) || {}).kind || 'protocole';

// ---------- Editeur de fiche ----------
export function renderEdit(el, arg) {
  const isNew = arg && arg.startsWith('new');
  const f = isNew ? { id: '', title: '', category: arg.split(':')[1] || S.data.categories[0].id, html: '<p></p>' } : fiche(arg);
  if (!f) { el.innerHTML = '<p>Fiche introuvable.</p>'; return; }
  const baseHas = !isNew && S.base.fiches.some(x => x.id === f.id);
  el.innerHTML = `<div class="crumb"><a href="#/">Sommaire</a> › ${isNew ? 'Nouvelle fiche' : `<a href="#/fiche/${f.id}">${esc(f.title)}</a> › Modification`}</div>
    <h1 class="page">${isNew ? 'Nouvelle fiche' : 'Modifier la fiche'}</h1>
    <label class="f">Titre<input type="text" id="e-t" value="${esc(f.title)}"></label>
    <label class="f">Catégorie<select id="e-c">${S.data.categories.map(c => `<option value="${c.id}" ${c.id === f.category ? 'selected' : ''}>${esc(partOf(c.part).title)} › ${esc(c.title)}</option>`).join('')}</select></label>
    <div class="tb" id="tb">
      <button data-c="bold" title="Gras"><b>G</b></button><button data-c="italic" title="Italique"><i>I</i></button><button data-c="underline" title="Souligné"><u>S</u></button>
      <button data-b="h3" title="Sous-titre">Titre</button><button data-b="p" title="Paragraphe">¶</button>
      <button data-c="insertUnorderedList" title="Liste à puces">• Liste</button><button data-c="insertOrderedList" title="Liste numérotée">1. Liste</button>
      <button data-c="hiliteColor" data-v="#fff3a3" title="Surligner">Surligner</button><button data-ins="⚠️ " title="Insérer ⚠️">⚠️</button><button data-ins="µ" title="Insérer µ">µ</button>
      <button data-c="undo">↶</button><button data-c="redo">↷</button><button id="img">Image…</button><button id="html">HTML</button>
      <input type="file" id="imgf" accept="image/*" hidden></div>
    <div class="edit-area fiche" id="ed" contenteditable="true">${f.html}</div>
    <textarea id="ht" hidden style="min-height:340px;font-family:monospace"></textarea>
    <p class="muted">Pour une fiche médicament, gardez les libellés (Présentation, Classe pharmaceutique, Indication(s)…) au début de leurs paragraphes : ils alimentent le quiz et les cartes.</p>
    <div class="bar"><button class="btn" id="sv">Enregistrer</button><a class="btn sec" href="${isNew ? '#/' : '#/fiche/' + f.id}">Annuler</a>
      ${!isNew ? '<button class="btn ko" id="del">Supprimer la fiche</button>' : ''}${baseHas ? '<button class="btn sec" id="rv">Revenir à la version du site</button>' : ''}</div>`;
  const ed = el.querySelector('#ed'), ht = el.querySelector('#ht');
  document.execCommand('styleWithCSS', false, true);
  el.querySelector('#tb').addEventListener('mousedown', e => { if (e.target.closest('button')) e.preventDefault(); });
  el.querySelector('#tb').addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    if (b.dataset.c) document.execCommand(b.dataset.c, false, b.dataset.v || null);
    else if (b.dataset.b) document.execCommand('formatBlock', false, b.dataset.b);
    else if (b.dataset.ins) document.execCommand('insertText', false, b.dataset.ins);
    else if (b.id === 'img') el.querySelector('#imgf').click();
    else if (b.id === 'html') { if (ht.hidden) { ht.value = ed.innerHTML; ht.hidden = false; ed.hidden = true; } else { ed.innerHTML = ht.value; ht.hidden = true; ed.hidden = false; } }
  });
  el.querySelector('#imgf').onchange = ev => {
    const file = ev.target.files[0]; if (!file) return;
    const im = new Image(); im.onload = () => {
      const k = Math.min(1, 1400 / im.width); const c = document.createElement('canvas'); c.width = im.width * k; c.height = im.height * k;
      c.getContext('2d').drawImage(im, 0, 0, c.width, c.height);
      ed.focus(); document.execCommand('insertImage', false, c.toDataURL('image/jpeg', 0.82));
    }; im.src = URL.createObjectURL(file);
  };
  el.querySelector('#sv').onclick = async () => {
    const title = el.querySelector('#e-t').value.trim(); if (!title) return toast('Le titre est obligatoire.');
    const html = (ht.hidden ? ed.innerHTML : ht.value).replace(/ contenteditable="[^"]*"/g, '');
    const cat = el.querySelector('#e-c').value; const part = catOf(cat).part;
    if (isNew) {
      let id = slug(title) || 'fiche'; let n = 1; while (fiche(id)) id = slug(title) + '-' + (++n);
      const inCat = S.data.fiches.filter(x => x.category === cat); const mx = inCat.length ? Math.max(...inCat.map(x => x.order)) + 0.5 : Math.max(0, ...S.data.fiches.map(x => x.order)) + 1;
      Object.assign(f, { id, order: mx, level: 2 }); S.data.fiches.push(f);
    }
    Object.assign(f, { title, category: cat, part, kind: KIND_OF_PART(part), html, edited: true });
    if (f.kind === 'therapeutique') f.fields = parseDrugFields(html); else delete f.fields;
    await saveData(); toast('Fiche enregistrée sur cet appareil.'); location.hash = '#/fiche/' + f.id;
  };
  const del = el.querySelector('#del');
  if (del) del.onclick = async () => { if (!confirm('Supprimer cette fiche de la copie locale ? (Exportez d’abord si besoin.)')) return; S.data.fiches = S.data.fiches.filter(x => x.id !== f.id); await saveData(); location.hash = '#/'; };
  const rv = el.querySelector('#rv');
  if (rv) rv.onclick = async () => { const b = S.base.fiches.find(x => x.id === f.id); Object.assign(f, JSON.parse(JSON.stringify(b))); delete f.edited; await saveData(); toast('Version du site restaurée.'); location.hash = '#/fiche/' + f.id; };
}

// ---------- Gestion ----------
export function renderAdmin(el) {
  const m = S.data.meta; const nEdited = S.data.fiches.filter(f => f.edited).length;
  el.innerHTML = `<h1 class="page">Gestion du cahier</h1>
  <p class="muted">Toutes les modifications sont enregistrées sur cet appareil (navigateur). Pour les partager ou les sauvegarder, exportez le fichier JSON. ${nEdited} fiche(s) modifiée(s) localement.</p>

  <div class="card"><h3>Page de garde et suivi des versions</h3>
    <div class="cols"><label class="f">Version<input type="text" id="m-v" value="${esc(m.version || '')}"></label>
    <label class="f">Mise à jour (JJ/MM/AAAA, vide = date du jour)<input type="text" id="m-u" value="${esc(m.updated || '')}" placeholder="${today()}"></label></div>
    <div id="tbl"></div><div class="bar"><button class="btn" id="m-s">Enregistrer</button></div></div>

  <div class="card" style="margin-top:.8rem"><h3>Fiches</h3>
    <div class="bar"><select id="n-c" style="max-width:340px">${S.data.categories.map(c => `<option value="${c.id}">${esc(partOf(c.part).title)} › ${esc(c.title)}</option>`).join('')}</select><button class="btn" id="n-b">Créer une fiche</button></div></div>

  <div class="card" style="margin-top:.8rem"><h3>Sauvegarde et partage</h3>
    <div class="bar"><button class="btn" id="x-b">Exporter tout le contenu (JSON)</button><label class="btn sec">Importer un fichier JSON<input type="file" id="i-f" accept=".json,application/json" hidden></label></div>
    <label class="f"><input type="checkbox" id="i-r"> Remplacer tout le contenu (sinon : fusion, les fiches du fichier écrasent celles du même identifiant)</label>
    <div class="bar"><button class="btn ko" id="r-b">Revenir à la version livrée avec le site (efface mes modifications)</button></div></div>

  <div class="card" style="margin-top:.8rem"><h3>Synchronisation avec le site Drupal</h3>
    <p class="muted">Le Drupal fait foi. Récupérez un export de ses fiches (JSON:API ou export de vue JSON), vérifiez les écarts, puis appliquez ceux que vous voulez. Seuls le titre et le corps (body) sont comparés.</p>
    <label class="f">Adresse du site Drupal (pour les images et liens relatifs)<input type="text" id="d-b" value="https://drupal.smurbmpm.fr"></label>
    <label class="f">Adresse JSON à récupérer (optionnel, ex : https://drupal.smurbmpm.fr/jsonapi/node/fiche_medicament)<input type="text" id="d-u" placeholder="https://…"></label>
    <div class="bar"><button class="btn sec" id="d-g">Récupérer depuis l’adresse</button><label class="btn sec">Ou charger un fichier JSON<input type="file" id="d-f" accept=".json,application/json" hidden></label></div>
    <details style="margin:.5rem 0"><summary><b>Méthode la plus fiable : exporter depuis le Drupal (lecture seule)</b></summary>
      <ol class="muted"><li>Connectez-vous à drupal.smurbmpm.fr dans votre navigateur.</li><li>Ouvrez la console (touche F12, onglet « Console »).</li><li>Collez le script ci-dessous puis validez avec Entrée. Si le navigateur demande d’autoriser le collage, tapez « autoriser le collage » d’abord.</li><li>Un fichier « drupal-export.json » se télécharge. Chargez-le avec le bouton plus bas.</li></ol>
      <textarea id="d-s" readonly rows="6" style="width:100%;font:12px monospace"></textarea>
      <div class="bar"><button class="btn sec" id="d-c">Copier le script</button></div></details>
    <div id="d-out"></div></div>

  <div class="card" style="margin-top:.8rem"><h3>Liens utiles</h3><div id="ln"></div></div>
  <div class="card" style="margin-top:.8rem"><h3>Mes questions de quiz</h3><div id="qs"></div></div>
  <div class="card" style="margin-top:.8rem"><h3>Mes cartes mémoire</h3><div id="cs"></div></div>`;

  // tableaux de la page de garde (cellules editables)
  const holder = el.querySelector('#tbl'); const tabs = {};
  for (const [k, lab] of [['version_table', 'Tableau des versions'], ['visa_table', 'Rédaction / vérification / validation / approbation']]) {
    const d = document.createElement('div'); d.innerHTML = (m.cover || {})[k] || ''; const t = d.querySelector('table'); if (!t) continue; tabs[k] = t;
    holder.insertAdjacentHTML('beforeend', `<h4 style="margin:.8rem 0 .2rem">${lab}</h4>`);
    t.querySelectorAll('tr').forEach((tr, r) => { const row = document.createElement('div'); row.className = 'cols'; row.style.gridTemplateColumns = `repeat(${tr.children.length},1fr)`;
      [...tr.children].forEach((td, c) => { const i = document.createElement(r === 0 ? 'input' : 'textarea'); i.value = td.textContent.trim(); i.dataset.k = k; i.dataset.r = r; i.dataset.c = c; if (r === 0) i.disabled = true; row.appendChild(i); });
      holder.appendChild(row); });
  }
  el.querySelector('#m-s').onclick = async () => {
    m.version = el.querySelector('#m-v').value.trim(); m.updated = el.querySelector('#m-u').value.trim();
    holder.querySelectorAll('[data-k]').forEach(i => { if (i.disabled) return; const td = tabs[i.dataset.k].querySelectorAll('tr')[+i.dataset.r].children[+i.dataset.c]; td.textContent = i.value; });
    m.cover = m.cover || {}; for (const k in tabs) m.cover[k] = tabs[k].outerHTML;
    await saveData(); toast('Enregistré.');
  };
  el.querySelector('#n-b').onclick = () => { location.hash = '#/edit/new:' + el.querySelector('#n-c').value; };
  el.querySelector('#x-b').onclick = () => download('cahier-ide-bmpm-' + new Date().toISOString().slice(0, 10) + '.json', JSON.stringify(S.data));
  el.querySelector('#i-f').onchange = async ev => {
    const file = ev.target.files[0]; if (!file) return;
    try {
      const j = JSON.parse(await file.text()); if (!j.fiches || !j.meta) throw new Error('fichier non reconnu (il doit venir de « Exporter »)');
      if (el.querySelector('#i-r').checked) S.data = j;
      else { for (const f of j.fiches) { const i = S.data.fiches.findIndex(x => x.id === f.id); if (i >= 0) S.data.fiches[i] = f; else S.data.fiches.push(f); } for (const c of j.categories || []) if (!catOf(c.id)) S.data.categories.push(c); S.data.meta = j.meta; if (j.custom) { S.data.custom.questions = (S.data.custom.questions || []).concat(j.custom.questions || []); S.data.custom.cards = (S.data.custom.cards || []).concat(j.custom.cards || []); } }
      S.data.custom = S.data.custom || { questions: [], cards: [] };
      await saveData(); toast('Import terminé.'); renderAdmin(el);
    } catch (e) { toast('Import impossible : ' + e.message); }
  };
  el.querySelector('#r-b').onclick = async () => { if (!confirm('Effacer toutes vos modifications locales ?')) return; await resetData(); await kvDel('working'); toast('Version du site restaurée.'); renderAdmin(el); };

  // Drupal
  const out = el.querySelector('#d-out');
  el.querySelector('#d-s').value = EXPORT_SCRIPT;
  el.querySelector('#d-c').onclick = async () => { const t = el.querySelector('#d-s'); t.select(); try { await navigator.clipboard.writeText(EXPORT_SCRIPT); toast('Script copié.'); } catch (e) { document.execCommand('copy'); toast('Script copié.'); } };
  el.querySelector('#d-f').onchange = async ev => { const file = ev.target.files[0]; if (file) try { showDiff(out, JSON.parse(await file.text()), el.querySelector('#d-b').value); } catch (e) { out.innerHTML = '<div class="banner">Fichier illisible : ' + esc(e.message) + '</div>'; } };
  el.querySelector('#d-g').onclick = async () => {
    const u = el.querySelector('#d-u').value.trim(); if (!u) return toast('Saisissez une adresse.');
    out.innerHTML = '<p class="muted">Récupération…</p>';
    try {
      let all = [], next = u;
      for (let i = 0; next && i < 30; i++) { const r = await fetch(next, { credentials: 'include', headers: { Accept: 'application/vnd.api+json, application/json' } }); if (!r.ok) throw new Error('HTTP ' + r.status); const j = await r.json(); if (Array.isArray(j)) { all = all.concat(j); next = null; } else { all = all.concat(j.data || []); next = j.links && j.links.next && (j.links.next.href || j.links.next); } }
      showDiff(out, all, el.querySelector('#d-b').value);
    } catch (e) { out.innerHTML = `<div class="banner">Récupération impossible (${esc(e.message)}). Le plus souvent le navigateur bloque la requête vers un autre site (CORS) ou la session n’est pas ouverte. Ouvrez l’adresse dans un onglet où vous êtes connecté au Drupal, enregistrez la réponse en .json, puis utilisez « charger un fichier JSON ».</div>`; }
  };

  // questions et cartes perso
  drawLinks(el.querySelector('#ln')); drawQs(el.querySelector('#qs')); drawCs(el.querySelector('#cs'));
}

// Chapitre Drupal -> chapitre de fiche medicament du cahier (cle, titre affiche, couleur). Role : import Drupal. Appele par : drupalItems.
const CHAP_DEF = { presentation: ['Présentation(s)', 1], classe: ['Classe pharmaceutique', 3], indication: ['Indication(s)', 2], posologie: ['Posologie et Préparation ADULTE', 2],
  posologie_ped: ['Posologie et Préparation PÉDIATRIQUE', 2], delai: ['Délai et durée d’action', 1], surveillance: ['Surveillance', 3], contre: ['Contre-indication(s)', 5],
  effets: ['Effets', 1], metabolisme: ['Métabolisme', 3], interactions: ['Interactions médicamenteuses', 4], indesirables: ['Effets secondaires et/ou indésirables', 4] };
function chapKey(t) {
  const n = norm(t);
  if (/^presentation/.test(n)) return 'presentation'; if (/^classe/.test(n)) return 'classe'; if (/^indication/.test(n)) return 'indication';
  if (/^posologie/.test(n)) return /pediatri|enfant/.test(n) ? 'posologie_ped' : 'posologie';
  if (/^delai|^duree/.test(n)) return 'delai'; if (/^surveillance/.test(n)) return 'surveillance'; if (/^contre/.test(n)) return 'contre';
  if (/^effets (secondaires|indesirables)|indesirables/.test(n)) return 'indesirables'; if (/^effets/.test(n)) return 'effets';
  if (/^metabolisme/.test(n)) return 'metabolisme'; if (/^interactions/.test(n)) return 'interactions';
  return null;
}
// Fiche exportee par tools/drupal-export.js -> html au format du cahier (fiches medicaments en chapitres colores).
function fromExport(x, abs) {
  const ch = x.chapitres || [];
  if (x.type !== 'fiche_medicament') return ch.map(c => `<h3>${esc(c.titre)}</h3>${abs(c.html)}`).join('');
  const nc = x.nom_commercial ? `<p class="nomco"><span class="lab">Nom commercial</span> ${esc(x.nom_commercial)}</p>` : '';
  const by = {}, autres = [];
  for (const c of ch) { const k = chapKey(c.titre); if (k) (by[k] = by[k] || []).push(abs(c.html)); else autres.push(c); }
  const sec = (k, t, ty, body, ti) => `<section class="chap c-${k} t${ty}" data-k="${k}"><h4 class="chap-title">${esc(ti || t)}</h4>${body}</section>`;
  const ped = !!by.posologie_ped;
  return nc + Object.keys(CHAP_DEF).filter(k => by[k]).map(k => sec(k, CHAP_DEF[k][0], CHAP_DEF[k][1], by[k].join(''), k === 'posologie' && !ped ? 'Posologie et Préparation' : null)).join('') +
    autres.map(c => sec('autre', c.titre, 1, abs(c.html))).join('');
}
function drupalItems(j, base) {
  if (j && j.format === 'cahier-drupal-1') {
    const abs = h => (h || '').replace(/(src|href)="\/(?!\/)/g, `$1="${(j.base || base || '').replace(/\/$/, '')}/`);
    return j.fiches.map(x => ({ title: String(x.title).trim(), html: fromExport(x, abs), extra: [], type: x.type })).filter(x => x.title);
  }
  const arr = Array.isArray(j) ? j : (j.data || []);
  const abs = h => (h || '').replace(/(src|href)="\/(?!\/)/g, `$1="${base.replace(/\/$/, '')}/`);
  return arr.map(x => {
    const a = x.attributes || x; const t = a.title || a.name || ''; let b = a.body != null ? a.body : '';
    if (b && typeof b === 'object') b = b.processed || b.value || '';
    const extra = Object.keys(a).filter(k => !['title', 'name', 'body'].includes(k) && /^field_/.test(k) && a[k] && (typeof a[k] === 'string' || (a[k].value || a[k].processed)));
    return { title: String(t).trim(), html: abs(String(b)), extra };
  }).filter(x => x.title);
}
function showDiff(out, j, base) {
  const all = drupalItems(j, base || ''); const items = all.filter(x => plain(x.html).length > 0); const vides = all.length - items.length;
  if (!items.length) { out.innerHTML = '<div class="banner">Aucune fiche reconnue dans ce fichier (titre introuvable).</div>'; return; }
  const rows = items.map((it, i) => {
    const f = S.data.fiches.find(x => norm(x.title) === norm(it.title));
    const st = !f ? 'new' : (norm(plain(it.html)) === norm(plain(f.html)) ? 'same' : 'chg');
    return { it, f, st, i };
  });
  const cnt = s => rows.filter(r => r.st === s).length;
  out.innerHTML = `<p><b>${rows.length}</b> fiche(s) lues : ${cnt('chg')} différente(s), ${cnt('new')} nouvelle(s), ${cnt('same')} identique(s).${vides ? ` ${vides} fiche(s) au corps vide ignorée(s).` : ''}</p>
    <label class="f">Catégorie des nouvelles fiches<select id="d-cat">${S.data.categories.map(c => `<option value="${c.id}">${esc(partOf(c.part).title)} › ${esc(c.title)}</option>`).join('')}</select></label>
    ${rows.filter(r => r.st !== 'same').map(r => `<div class="diff"><label><input type="checkbox" class="d-ck" data-i="${r.i}" checked> <span class="tag ${r.st}">${r.st === 'new' ? 'nouvelle' : 'différente'}</span><b>${esc(r.it.title)}</b>${r.it.type ? ` <span class="muted">(${esc(r.it.type.replace('fiche_', ''))})</span>` : ''}</label>
      ${r.it.extra.length ? `<div class="muted">Champs Drupal non comparés : ${esc(r.it.extra.join(', '))}</div>` : ''}</div>`).join('') || '<p>Rien à appliquer.</p>'}
    <div class="bar"><button class="btn" id="d-ap">Appliquer la sélection</button></div>
    <p class="muted">Appliquer remplace le contenu de la fiche par le corps Drupal. La mise en forme du cahier (schémas, cartouches) peut différer : exportez avant d’appliquer.</p>`;
  const ap = out.querySelector('#d-ap'); if (!ap) return;
  ap.onclick = async () => {
    let n = 0;
    out.querySelectorAll('.d-ck:checked').forEach(c => {
      const r = rows[+c.dataset.i];
      if (r.f) { r.f.html = r.it.html; r.f.edited = true; if (r.f.kind === 'therapeutique') r.f.fields = parseDrugFields(r.it.html); }
      else { const cat = out.querySelector('#d-cat').value; const part = catOf(cat).part; let id = slug(r.it.title); let k = 1; while (fiche(id)) id = slug(r.it.title) + '-' + (++k);
        const nf = { id, title: r.it.title, category: cat, part, kind: KIND_OF_PART(part), level: 2, order: Math.max(...S.data.fiches.map(x => x.order)) + 1 + n, html: r.it.html, edited: true };
        if (nf.kind === 'therapeutique') nf.fields = parseDrugFields(nf.html); S.data.fiches.push(nf); }
      n++;
    });
    await saveData(); toast(n + ' fiche(s) mise(s) à jour.'); out.innerHTML = `<p>${n} fiche(s) appliquée(s).</p>`;
  };
}

function drawLinks(box) {
  const L = S.data.custom.links = S.data.custom.links || [];
  box.innerHTML = L.map((l, i) => `<div class="diff"><b>${esc(l.title)}</b> <span class="muted">${esc(l.url)}</span><button class="btn sec" data-d="${i}" style="float:right;padding:.1rem .5rem">Supprimer</button></div>`).join('') +
    `<label class="f">Titre<input type="text" id="l-t"></label><label class="f">Adresse (https://…)<input type="text" id="l-u"></label><label class="f">Description (optionnel)<input type="text" id="l-n"></label>
     <div class="bar"><button class="btn" id="l-a">Ajouter le lien</button></div>`;
  box.querySelectorAll('[data-d]').forEach(b => b.onclick = async () => { L.splice(+b.dataset.d, 1); await saveData(); drawLinks(box); });
  box.querySelector('#l-a').onclick = async () => {
    const t = box.querySelector('#l-t').value.trim(), u = box.querySelector('#l-u').value.trim();
    if (!t || !/^https?:\/\//i.test(u)) return toast('Titre et adresse en https:// obligatoires.');
    L.push({ title: t, url: u, note: box.querySelector('#l-n').value.trim() }); await saveData(); drawLinks(box);
  };
}
function drawQs(box) {
  const qs = S.data.custom.questions;
  box.innerHTML = qs.map((q, i) => `<div class="diff"><b>${esc(q.q)}</b><br><span class="muted">Bonne réponse : ${esc(q.opts[q.ans || 0])}</span> <button class="btn sec" data-d="${i}" style="float:right;padding:.1rem .5rem">Supprimer</button></div>`).join('') +
    `<label class="f">Question<input type="text" id="q-q"></label><label class="f">Bonne réponse<input type="text" id="q-g"></label>
     <label class="f">Mauvaises réponses (une par ligne, 2 à 4)<textarea id="q-b"></textarea></label><label class="f">Explication (optionnel)<input type="text" id="q-e"></label>
     <label class="f">Fiche liée (optionnel)<select id="q-f"><option value="">—</option>${sorted().map(f => `<option value="${f.id}">${esc(f.title)}</option>`).join('')}</select></label>
     <div class="bar"><button class="btn" id="q-a">Ajouter la question</button></div>`;
  box.querySelectorAll('[data-d]').forEach(b => b.onclick = async () => { qs.splice(+b.dataset.d, 1); await saveData(); drawQs(box); });
  box.querySelector('#q-a').onclick = async () => {
    const q = box.querySelector('#q-q').value.trim(), g = box.querySelector('#q-g').value.trim(), bad = box.querySelector('#q-b').value.split('\n').map(x => x.trim()).filter(Boolean);
    if (!q || !g || bad.length < 2) return toast('Question, bonne réponse et au moins 2 mauvaises réponses.');
    qs.push({ q, opts: [g, ...bad.slice(0, 4)], ans: 0, explain: box.querySelector('#q-e').value.trim(), fid: box.querySelector('#q-f').value }); await saveData(); drawQs(box);
  };
}
function drawCs(box) {
  const cs = S.data.custom.cards;
  box.innerHTML = cs.map((c, i) => `<div class="diff"><b>${esc(c.front)}</b><button class="btn sec" data-d="${i}" style="float:right;padding:.1rem .5rem">Supprimer</button></div>`).join('') +
    `<label class="f">Recto<input type="text" id="c-f"></label><label class="f">Verso<textarea id="c-b"></textarea></label><div class="bar"><button class="btn" id="c-a">Ajouter la carte</button></div>`;
  box.querySelectorAll('[data-d]').forEach(b => b.onclick = async () => { cs.splice(+b.dataset.d, 1); await saveData(); drawCs(box); });
  box.querySelector('#c-a').onclick = async () => { const f = box.querySelector('#c-f').value.trim(); if (!f) return toast('Le recto est vide.'); cs.push({ id: Date.now().toString(36), front: f, back: box.querySelector('#c-b').value }); await saveData(); drawCs(box); };
}

// ---------- Reglages du PDF ----------
export function renderPdfPage(el) {
  const fs = sorted();
  el.innerHTML = `<h1 class="page">Générer le PDF</h1>
  <p>Le PDF reprend la mise en page du cahier : page de garde, tableaux de version, sommaire paginé, fiches, pied de page « Mis à jour le ». Il est créé à partir du contenu actuel du site, modifications comprises.</p>
  <div class="card"><label class="f">Contenu
    <select id="p-s"><option value="all">Tout le cahier</option>${S.data.parts.map(p => `<option value="part:${p.id}">${esc(p.title)} uniquement</option>`).join('')}<option value="pick">Choisir des fiches…</option></select></label>
    <div id="p-l" hidden style="max-height:260px;overflow:auto;border:1px solid var(--bord);border-radius:8px;padding:.5rem;margin:.5rem 0">${fs.map(f => `<label style="display:block"><input type="checkbox" value="${f.id}"> ${esc(f.title)} <span class="muted">${esc(partOf(f.part).title)}</span></label>`).join('')}</div>
    <label class="f">Date « Mis à jour le »<input type="text" id="p-d" value="${esc(S.data.meta.updated || today())}"></label>
    <label class="f"><input type="checkbox" id="p-c" checked> Page de garde, version et visas</label>
    <label class="f"><input type="checkbox" id="p-t" checked> Sommaire avec numéros de page</label>
    <div class="bar"><button class="btn" id="p-g">Générer</button></div></div>
  <div class="card" style="margin-top:.8rem"><b>Comment faire</b><ol><li>Cliquez sur « Générer » : une page s’ouvre et calcule la mise en page (environ 1 à 3 minutes pour tout le cahier).</li><li>La fenêtre d’impression s’ouvre seule. Choisissez « Enregistrer au format PDF ».</li><li>Réglages : papier A4, marges « Par défaut », échelle 100 %, sans « En-têtes et pieds de page ».</li></ol></div>`;
  const s = el.querySelector('#p-s'), l = el.querySelector('#p-l');
  s.onchange = () => { l.hidden = s.value !== 'pick'; };
  el.querySelector('#p-g').onclick = () => {
    const p = new URLSearchParams(); const v = s.value;
    if (v.startsWith('part:')) p.set('part', v.slice(5)); else if (v === 'pick') { const ids = [...l.querySelectorAll('input:checked')].map(x => x.value); if (!ids.length) return toast('Cochez au moins une fiche.'); p.set('ids', ids.join(',')); }
    p.set('date', el.querySelector('#p-d').value.trim()); p.set('cover', el.querySelector('#p-c').checked ? 1 : 0); p.set('toc', el.querySelector('#p-t').checked ? 1 : 0);
    window.open('print.html?' + p.toString(), '_blank');
  };
}
