/* Export des fiches du Drupal SMUR BMPM vers un fichier JSON (lecture seule).
   A coller dans la console du navigateur (F12, onglet Console) sur une page de drupal.smurbmpm.fr, une fois connecte. */
(async () => {
  const INLINE_IMAGES = true;            // true : images integrees au fichier (lecture hors ligne), fichier plus lourd
  const TYPES = ['fiche_technique', 'fiche_protocole'];   // materiels + techniques, et protocoles (les medicaments sont deja importes)
  const base = location.origin;
  const out = { format: 'cahier-drupal-1', base, date: new Date().toISOString(), fiches: [], titres: [], ignores: {} };
  const log = m => console.log('[export Drupal] ' + m);
  const getJson = async u => { const r = await fetch(u, { credentials: 'include', headers: { Accept: 'application/vnd.api+json' } }); if (!r.ok) throw new Error(r.status + ' ' + u); return r.json(); };
  async function inline(html) {
    if (!INLINE_IMAGES || !html) return html;
    const d = document.createElement('div'); d.innerHTML = html;
    for (const img of d.querySelectorAll('img')) {
      try {
        const src = new URL(img.getAttribute('src'), base).href;
        const blob = await (await fetch(src, { credentials: 'include' })).blob();
        const bmp = await createImageBitmap(blob);
        const k = Math.min(1, 1000 / bmp.width), c = document.createElement('canvas');
        c.width = Math.round(bmp.width * k); c.height = Math.round(bmp.height * k);
        const g = c.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, c.width, c.height); g.drawImage(bmp, 0, 0, c.width, c.height);
        img.setAttribute('src', c.toDataURL('image/jpeg', 0.82)); img.removeAttribute('srcset'); img.removeAttribute('loading');
      } catch (e) { img.setAttribute('src', new URL(img.getAttribute('src'), base).href); }
    }
    return d.innerHTML;
  }
  for (const type of TYPES) {
    let url = base + '/fr/jsonapi/node/' + type + '?include=field_chapitres&page[limit]=50';
    let n = 0;
    while (url) {
      let j; try { j = await getJson(url); } catch (e) { log('type ' + type + ' ignore : ' + e.message); break; }
      const inc = {}; (j.included || []).forEach(p => inc[p.id] = p);
      for (const nd of j.data) {
        const a = nd.attributes; const chaps = [];
        for (const ref of ((nd.relationships.field_chapitres || {}).data || [])) {
          const p = inc[ref.id]; if (!p) continue;
          if (p.type === 'paragraph--encadre') { const e = p.attributes.field_contenu_encadre || {}; chaps.push({ encadre: true, sous_type: p.attributes.field_type_encadre || '', titre: p.attributes.field_titre_encadre || '', type: null, html: await inline(e.processed || e.value || '') }); continue; }
          if (p.type !== 'paragraph--section_texte') { out.ignores[p.type] = (out.ignores[p.type] || 0) + 1; continue; }
          const c = p.attributes.field_contenu_section || {};
          const ty = ((p.relationships.field_type_section || {}).data || {}).meta;
          chaps.push({ titre: p.attributes.field_titre_section || '', type: ty ? ty.drupal_internal__target_id : null, html: await inline(c.processed || c.value || '') });
        }
        out.fiches.push({ nid: a.drupal_internal__nid, type, title: a.title, publie: a.status, nom_commercial: a.field_nom_commercial || '', modifie: a.changed, chapitres: chaps });
        n++;
      }
      url = (j.links.next || {}).href || null;
      log(type + ' : ' + n + ' fiches lues');
    }
  }
  for (const type of ['fiche_medicament', 'fiche_pisu', 'fiche_gosuap']) {
    let url = base + '/fr/jsonapi/node/' + type + '?fields[node--' + type + ']=title,drupal_internal__nid&page[limit]=50';
    while (url) {
      let j; try { j = await getJson(url); } catch (e) { log('titres ' + type + ' ignores : ' + e.message); break; }
      j.data.forEach(nd => out.titres.push({ nid: nd.attributes.drupal_internal__nid, type, title: nd.attributes.title }));
      url = (j.links.next || {}).href || null;
    }
  }
  log('titres lus : ' + out.titres.length);
  const blob = new Blob([JSON.stringify(out)], { type: 'application/json' });
  const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = 'drupal-export.json'; a.click();
  log('termine : ' + out.fiches.length + ' fiches. Ignores : ' + JSON.stringify(out.ignores));
})();
