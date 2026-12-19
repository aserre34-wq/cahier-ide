// Stockage et utilitaires communs. Role : charge cahier.json, garde la copie de travail (modifs de l'utilisateur)
// dans IndexedDB, gere la progression (localStorage) et les outils de texte. Utilise par : app.js, study.js, editor.js, printdoc.js.

const DB = 'cahier-bmpm';
function idb() {
  return new Promise((res, rej) => {
    const r = indexedDB.open(DB, 1);
    r.onupgradeneeded = () => r.result.createObjectStore('kv');
    r.onsuccess = () => res(r.result);
    r.onerror = () => rej(r.error);
  });
}
export async function kvGet(k) {
  try {
    const db = await idb();
    const v = await new Promise((res, rej) => { const q = db.transaction('kv').objectStore('kv').get(k); q.onsuccess = () => res(q.result); q.onerror = () => rej(q.error); });
    if (v !== undefined) return v;
  } catch (e) { /* IndexedDB indisponible */ }
  try { const j = localStorage.getItem('kv:' + k); return j ? JSON.parse(j) : undefined; } catch (e) { return undefined; }
}
export async function kvSet(k, v) {
  try {
    const db = await idb();
    return await new Promise((res, rej) => { const t = db.transaction('kv', 'readwrite'); t.objectStore('kv').put(v, k); t.oncomplete = res; t.onerror = () => rej(t.error); });
  } catch (e) { localStorage.setItem('kv:' + k, JSON.stringify(v)); } // repli si IndexedDB est indisponible
}
export async function kvDel(k) {
  try { localStorage.removeItem('kv:' + k); } catch (e) { /* ignore */ }
  const db = await idb();
  return new Promise((res, rej) => { const t = db.transaction('kv', 'readwrite'); t.objectStore('kv').delete(k); t.oncomplete = res; t.onerror = () => rej(t.error); });
}

const DEFAULT_LINKS = [
  { title: 'Shock or not : jeu d’interprétation d’ECG', url: 'https://aclscertification.org/shock-or-not-ecg-game/', note: 'En anglais. Reconnaître le rythme puis choisir « Shock » ou « Don’t Shock ».' },
  { title: 'Moral Machine', url: 'https://www.moralmachine.net/', note: 'Plateforme de dilemmes moraux (voitures autonomes), pour réfléchir à la décision sous contrainte.' },
  { title: 'EKG Academy : Essential EKGs for Nurses (25 questions)', url: 'https://ekg.academy/ekg-quiz/6004', note: 'En anglais. Questions d’interprétation de tracés ECG, 25 questions avec correction.' },
  { title: 'EKG Academy : EKG Quiz for ACLS (25 questions)', url: 'https://ekg.academy/ekg-quiz/6005', note: 'En anglais. Questions de type ACLS (conduite à tenir en arrêt cardiaque et en urgence cardiologique), 25 questions avec correction.' },
  { title: 'Simul Shock : choquer ou ne pas choquer', url: 'https://simul-shock.firebaseapp.com/', note: 'En anglais. Simulation d’arrêt cardiaque avec défibrillateur manuel : pour chaque rythme, choisir choc immédiat ou pas de choc. Le temps de réaction est mesuré.' }];
export const S = { data: null, base: null, stale: false };

// Charge le contenu : copie de travail si elle existe, sinon version livree avec le site.
export async function loadData() {
  // data/cahier.js (script classique) permet l'ouverture directe du fichier ; sinon on charge le JSON.
  const base = window.__CAHIER__ ? JSON.parse(JSON.stringify(window.__CAHIER__)) : await (await fetch('data/cahier.json', { cache: 'no-cache' })).json();
  S.base = base;
  const w = await kvGet('working');
  if (w && w.dirty) { S.data = w; S.stale = !!(w.meta && base.meta && w.meta.build !== base.meta.build); }
  else S.data = JSON.parse(JSON.stringify(base));
  S.data.custom = S.data.custom || { questions: [], cards: [] };
  if (!S.data.custom.links) S.data.custom.links = DEFAULT_LINKS.map(l => ({ ...l }));
  // Ajoute les liens livres avec le site qui manquent dans la copie de travail (les liens ajoutes ou modifies par la personne restent).
  DEFAULT_LINKS.forEach(l => { const x = S.data.custom.links.find(y => y.url === l.url); if (!x) S.data.custom.links.push({ ...l }); else { x.title = l.title; x.note = l.note; } });
  return S.data;
}
export async function saveData() { S.data.dirty = true; await kvSet('working', S.data); }
export async function resetData() { await kvDel('working'); S.data = JSON.parse(JSON.stringify(S.base)); S.data.custom = { questions: [], cards: [], links: DEFAULT_LINKS.map(l => ({ ...l })) }; S.stale = false; }

export const fiche = id => S.data.fiches.find(f => f.id === id);
export const sorted = () => S.data.fiches.slice().sort((a, b) => a.order - b.order);
export const catOf = id => S.data.categories.find(c => c.id === id);
export const partOf = id => S.data.parts.find(p => p.id === id);

// Progression (par appareil) : fiches vues / maitrisees / a revoir, boites de Leitner des cartes.
const P = 'cahier-progress';
export function progress() { try { return JSON.parse(localStorage.getItem(P) || '{}'); } catch (e) { return {}; } }
export function setProgress(p) { try { localStorage.setItem(P, JSON.stringify(p)); } catch (e) { /* stockage plein ou bloque */ } }
export function mark(id, st) { const p = progress(); p.fiches = p.fiches || {}; if (st) p.fiches[id] = { s: st, t: Date.now() }; else delete p.fiches[id]; setProgress(p); }
export function status(id) { const p = progress(); return p.fiches && p.fiches[id] ? p.fiches[id].s : ''; }
export function setLast(id) { const p = progress(); p.last = id; setProgress(p); }

// Texte
export const norm = s => (s || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[’']/g, "'").replace(/œ/g, 'oe');
export const esc = s => String(s == null ? '' : s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
// Indices et exposants : echappe le texte puis met en forme SpO2, EtCO2, CO2, O2, H2O, N2O, HCO3 et les ordinaux (4eme, 1ere, 1er).
// Utilise par : study.js (quiz et cartes). Les fiches ont les balises sub/sup ecrites dans leur HTML.
export const sc = s => esc(s)
  .replace(/(?<![A-Za-z0-9])(SpO|SaO|PaO|FiO|SvO|ScvO|EtCO|PetCO|PaCO|SpCO|NaHCO|HCO|CO|O)(2|3)(?![0-9A-Za-z])/g, '$1<sub>$2</sub>')
  .replace(/H2O/g, 'H<sub>2</sub>O').replace(/\bN2O\b/g, 'N<sub>2</sub>O')
  .replace(/(\d)\s?(ème|eme|ère|ere|er|nde|nd)(?![a-zà-ÿ])/g, '$1<sup>$2</sup>');
export function plain(html) { const d = document.createElement('div'); d.innerHTML = (html || '').replace(/<br\s*\/?>/gi, ' '); return (d.textContent || '').replace(/\s+/g, ' ').trim(); }
export function slug(s) { return norm(s).replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, ''); }
export function toast(msg) {
  const t = document.createElement('div'); t.className = 'toast'; t.textContent = msg; document.body.appendChild(t);
  setTimeout(() => t.remove(), 2600);
}
export const today = () => { const d = new Date(); return String(d.getDate()).padStart(2, '0') + '/' + String(d.getMonth() + 1).padStart(2, '0') + '/' + d.getFullYear(); };
export function download(name, text, type = 'application/json') {
  const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([text], { type })); a.download = name; document.body.appendChild(a); a.click();
  setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 500);
}

// Recalcule les champs d'une fiche medicament a partir de son HTML (paragraphes p.f-xxx puis suites).
export function parseDrugFields(html) {
  const d = document.createElement('div'); d.innerHTML = html;
  const fields = {}; let key = null;
  const push = (k, t) => { if (t) (fields[k] = fields[k] || []).push(t); };
  const clean = n => (n.textContent || '').replace(/\s+/g, ' ').trim();
  const secs = d.querySelectorAll(':scope > section.chap');
  if (secs.length) {
    for (const s of secs) {
      const base = (s.dataset.k || '').replace('_ped', '');
      key = base;
      for (const n of s.children) {
        if (n.tagName === 'H4') continue;
        const m = /(?:^|\s)f-([a-z]+)/.exec(n.className || '');
        if (n.tagName === 'P' && m && n.querySelector('.lab')) { key = m[1]; push(key, clean(n).replace(/^[^:]*:\s*/, '')); }
        else {
          const t = clean(n), dm = /^(Délai|Durée) d.action\s*:\s*/i.exec(t);
          if (base === 'delai' && dm) { key = /^Dur/i.test(dm[1]) ? 'duree' : 'delai'; push(key, t.slice(dm[0].length)); } else push(key, t);
        }
      }
    }
  } else {
    for (const n of d.children) {
      const m = /(?:^|\s)f-([a-z]+)/.exec(n.className || '');
      const txt = clean(n);
      if (n.tagName === 'P' && m && n.querySelector('.lab')) { key = m[1]; push(key, txt.replace(/^[^:]*:\s*/, '')); }
      else if (key && n.tagName !== 'H2') push(key, txt);
    }
  }
  const out = {}; for (const k in fields) out[k] = fields[k].join(' ; ');
  return out;
}
