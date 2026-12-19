"""PDF du cahier complet via Chrome (meme chemin que le bouton « Generer » du site). Usage : mkpdf.py URL_BASE SORTIE.pdf [querystring]"""
import asyncio, sys, time
from playwright.async_api import async_playwright
base, out = sys.argv[1], sys.argv[2]; qs = sys.argv[3] if len(sys.argv) > 3 else ''
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = await b.new_page(viewport={'width': 1100, 'height': 900}); t = time.time()
        pg.on('pageerror', lambda e: print('PAGEERR', e))
        await pg.goto(base + '/print.html?noprint=1&' + qs)
        await pg.wait_for_function('window.__pagedDone || window.__pagedError', timeout=1500000, polling=2000)
        print('pages', await pg.evaluate('window.__pagedDone'), 'err', await pg.evaluate('window.__pagedError'), round(time.time() - t), 's', flush=True)
        await pg.pdf(path=out, prefer_css_page_size=True, print_background=True)
        await b.close()
asyncio.run(main())
