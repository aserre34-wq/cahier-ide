#!/usr/bin/env python3
"""Prepare la version « page web standard » : data/cahier.js, data/print-css.js et scripts regroupes
(js/app.bundle.js, js/printdoc.bundle.js) qui s'ouvrent par double-clic comme sur un serveur.
Role : etape du build apres extract.py. Utilise : esbuild (ESBUILD=chemin). Usage : bundle.py DOSSIER_SITE"""
import os, sys, json, subprocess
root = sys.argv[1]
esb = os.environ.get('ESBUILD', 'esbuild')
d = json.load(open(os.path.join(root, 'data', 'cahier.json'), encoding='utf8'))
open(os.path.join(root, 'data', 'cahier.js'), 'w', encoding='utf8').write('window.__CAHIER__=' + json.dumps(d, ensure_ascii=False) + ';')
css = open(os.path.join(root, 'css', 'print.css'), encoding='utf8').read().replace('../fonts/', 'fonts/')
open(os.path.join(root, 'data', 'print-css.js'), 'w', encoding='utf8').write('window.__PRINT_CSS__=' + json.dumps(css, ensure_ascii=False) + ';')
for src, out in (('js/app.js', 'js/app.bundle.js'), ('js/printdoc.js', 'js/printdoc.bundle.js')):
    subprocess.run([esb, src, '--bundle', '--format=iife', '--minify', '--target=es2019', '--outfile=' + out], cwd=root, check=True)
print('bundles OK')
