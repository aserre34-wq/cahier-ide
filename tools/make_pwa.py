#!/usr/bin/env python3
"""Genere sw.js (precache complet pour usage hors ligne), manifest.webmanifest et les icones.
Role : derniere etape du build. Appele apres extract.py. Utilise : PIL."""
import os, sys, json
from PIL import Image
root = sys.argv[1]
d = json.load(open(os.path.join(root, 'data', 'cahier.json'), encoding='utf8'))
build = d['meta']['build']
logo = Image.open(os.path.join(root, d['meta']['logo'])).convert('RGBA')
crest = logo.crop((0, 0, int(logo.height * 0.80), logo.height))
for n in (192, 512):
    c = Image.new('RGBA', (n, n), (255, 255, 255, 255))
    k = (n * 0.8) / max(crest.size)
    r = crest.resize((int(crest.width * k), int(crest.height * k)), Image.LANCZOS)
    c.paste(r, ((n - r.width) // 2, (n - r.height) // 2), r)
    c.convert('RGB').save(os.path.join(root, 'img', 'icon-%d.png' % n))
files = []
for dp, dn, fn in os.walk(root):
    for f in fn:
        p = os.path.relpath(os.path.join(dp, f), root)
        if f.startswith('.') or p.startswith('_work') or p in ('sw.js',) or p.startswith('tools') or p.endswith('.md') or p == 'LISEZ-MOI.html' or p.startswith('pdf/'):
            continue
        files.append(p.replace(os.sep, '/'))
files.sort()
sw = """// Service worker : precache de tout le site pour un usage hors ligne. Genere par make_pwa.py.
const V = 'cahier-%s';
const FILES = %s;
self.addEventListener('install', e => { e.waitUntil(caches.open(V).then(c => c.addAll(FILES)).then(() => self.skipWaiting())); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== V).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
// Pages, scripts, styles et donnees : reseau d'abord (toujours a jour en ligne), cache en secours (hors ligne). Images et polices : cache d'abord.
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET') return;
  const u = new URL(e.request.url);
  const live = u.origin === location.origin && /(\\/|\\.html|\\.js|\\.css|\\.json|\\.webmanifest)$/.test(u.pathname);
  if (live) {
    e.respondWith(fetch(e.request, { cache: 'no-cache' }).then(x => { if (x.status === 200) { const c = x.clone(); caches.open(V).then(k => k.put(e.request, c)); } return x; }).catch(() => caches.match(e.request, { ignoreSearch: true })));
    return;
  }
  e.respondWith(caches.match(e.request, { ignoreSearch: true }).then(r => r || fetch(e.request).then(x => { if (x.status === 200 && /\\/pdf\\//.test(e.request.url)) { const c = x.clone(); caches.open(V).then(k => k.put(e.request, c)); } return x; })));
});
""" % (build, json.dumps(['./'] + files, ensure_ascii=False))
open(os.path.join(root, 'sw.js'), 'w', encoding='utf8').write(sw)
json.dump({"name": "Cahier IDE SMUR BMPM", "short_name": "Cahier IDE", "start_url": "./index.html", "scope": "./", "display": "standalone",
           "background_color": "#f4f7fb", "theme_color": "#2e74b5", "lang": "fr",
           "icons": [{"src": "img/icon-192.png", "sizes": "192x192", "type": "image/png"}, {"src": "img/icon-512.png", "sizes": "512x512", "type": "image/png"}]},
          open(os.path.join(root, 'manifest.webmanifest'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print('sw.js :', len(files), 'fichiers')
