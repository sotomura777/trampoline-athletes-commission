#!/usr/bin/env python3
"""Turn the single-file prototype into the organised static site in site/.

    python3 tools/split_site.py path/to/prototype.html

What it does
- styles      -> site/assets/css/site.css
- scripts     -> site/assets/js/site.js   (no inline scripts or handlers left, so a strict CSP is possible)
- athlete data-> site/data/athletes.js    (window.TAC_DATA; built from the database)
- images      -> site/assets/img/         (were embedded as base64)
- fonts       -> site/assets/fonts/       (self-hosted, subset; no request to Google)
- site/_headers with the security and cache rules for Cloudflare Pages
"""
import base64, hashlib, json, os, re, shutil, sys
import page_shell
import seo
from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, 'site')
SRC = sys.argv[1]
html = open(SRC, encoding='utf-8').read()

for d in ('assets/css', 'assets/js', 'assets/img', 'assets/fonts', 'assets/logo', 'data'):
    os.makedirs(os.path.join(SITE, d), exist_ok=True)

def write(rel, data):
    mode = 'wb' if isinstance(data, bytes) else 'w'
    with open(os.path.join(SITE, rel), mode, **({} if mode == 'wb' else {'encoding': 'utf-8'})) as f:
        f.write(data)

# ---- provenance blobs that tools append to SVG files: not part of the site
html = re.sub(r'<metadata>.*?</metadata>', '', html, flags=re.S)
html = re.sub(r'\s+xmlns:c2pa="[^"]*"', '', html)

# ---- embedded raster images -> files (named by content, so repeats are stored once)
EXT = {'image/webp': 'webp', 'image/jpeg': 'jpg', 'image/png': 'png'}
def image(m):
    data = base64.b64decode(m.group(2)); name = 'img-' + hashlib.sha256(data).hexdigest()[:10] + '.' + EXT[m.group(1)]
    write('assets/img/' + name, data)
    return '@@IMG@@' + name
html = re.sub(r'data:(image/(?:webp|jpeg|png));base64,([A-Za-z0-9+/=]+)', image, html)

# ---- styles
m = re.search(r'<style[^>]*>(.*?)</style>', html, flags=re.S)
css = m.group(1).replace('@@IMG@@', '../img/')
# the two fonts of the first screen are asked for at once, so the text does not jump when they arrive
PRELOAD = ''.join(f'<link rel="preload" href="/assets/fonts/{name}.woff2" as="font" type="font/woff2" crossorigin>'
                  for name in ('BarlowCondensed-BlackItalic', 'InterTight'))
html = html[:m.start()] + PRELOAD + '<link rel="stylesheet" href="assets/css/fonts.css"><link rel="stylesheet" href="assets/css/site.css"><link rel="stylesheet" href="assets/css/contribute.css"><link rel="stylesheet" href="assets/css/photos.css"><link rel="stylesheet" href="assets/css/polish.css"><link rel="stylesheet" href="assets/css/world.css"><link rel="stylesheet" href="assets/css/anim.css"><link rel="stylesheet" href="assets/css/icons.css"><link rel="stylesheet" href="assets/css/springs.css"><link rel="stylesheet" href="assets/css/apparatus.css"><link rel="stylesheet" href="assets/css/leaders.css"><link rel="stylesheet" href="assets/css/rule-changes.css"><link rel="stylesheet" href="assets/css/sport-numbers.css"><link rel="stylesheet" href="assets/css/calendar.css"><link rel="stylesheet" href="assets/css/bests.css"><link rel="stylesheet" href="assets/css/mobile.css"><link rel="stylesheet" href="assets/css/mobile-tables.css">' + html[m.end():]
html = html.replace('@@IMG@@', 'assets/img/')
write('assets/css/site.css', css.strip() + '\n')

# ---- data and scripts
m = re.search(r'<script type="application/json" id="axdata">(.*?)</script>', html, flags=re.S)
data = json.loads(m.group(1))
write('data/athletes.js', '/* Built from the database. Do not edit by hand. */\nwindow.TAC_DATA=' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n')
html = html[:m.start()] + html[m.end():]
m = re.search(r'<script>(.*?)</script>\s*</body>', html, flags=re.S)
js = m.group(1)
assert "JSON.parse(document.getElementById('axdata').textContent)" in js
js = js.replace("JSON.parse(document.getElementById('axdata').textContent)", 'window.TAC_DATA')
# inline handlers become listeners. The proposal form is NOT connected yet: it must never pretend it sent something.
n = len(re.findall(r'\son[a-z]+="', html))
html = re.sub(r'\sonsubmit="[^"]*"', '', html)
assert not re.search(r'\son[a-z]+="', html), 'inline handler left'
js += r'''
/* forms (were inline handlers) */
document.querySelectorAll('form.tsearch').forEach(f=>f.addEventListener('submit',e=>e.preventDefault()));
{const f=document.getElementById('pform');if(f)f.addEventListener('submit',e=>{e.preventDefault();f.classList.add('sent');scrollTo({top:0,behavior:'smooth'})})}
'''
html = html.replace('<h3>Thank you!</h3><p style="color:#3b4570">Your proposal reached us. We review every proposal at our next meeting.</p>',
                    '<h3>Not sent yet</h3><p style="color:#3b4570">The proposal form is not connected yet, so nothing was sent. It goes live with the next step of the site.</p>')
assert 'Not sent yet' in html
js = seo.rewrite_js(js)
write('assets/js/site.js', js.strip() + '\n')
m = re.search(r'<script>(.*?)</script>\s*</body>', html, flags=re.S)
html = html[:m.start()] + '<script src="data/athletes.js"></script><script src="assets/js/site.js"></script><script src="assets/js/photos.js"></script><script type="module" src="assets/js/country-medals.js"></script><script type="module" src="assets/js/legends.js"></script><script type="module" src="assets/js/record-book.js"></script><script type="module" src="assets/js/leaders.js"></script><script type="module" src="assets/js/rule-changes.js"></script><script type="module" src="assets/js/numbers/page.js"></script><script type="module" src="assets/js/calendar.js"></script><script type="module" src="assets/js/result-notes.js"></script><script type="module" src="assets/js/bests/athlete.js"></script><script type="module" src="assets/js/bests/country.js"></script><script type="module" src="assets/js/bests/compare.js"></script><script src="assets/js/contribute.js"></script><script src="assets/js/motion.js"></script><script src="assets/js/eras/draw.js"></script><script src="assets/js/eras/bed.js"></script><script src="assets/js/mobile.js"></script><script type="module" src="assets/js/anim/floor-line.js"></script><script type="module" src="assets/js/anim/page-end.js"></script><script type="module" src="assets/js/anim/athlete-page.js"></script><script type="module" src="assets/js/anim/page-change.js"></script><script type="module" src="assets/js/anim/icons.js"></script>' + seo.body_tags() + '</body>' + html[m.end():]
assert '<script>' not in html

# ---- share cards: a module, so its place in the page does not matter
SHARE_CARDS = '<script type="module" src="/assets/js/share-cards/button.js"></script>\n'
assert html.count('<template id="sxfig">') == 1
html = html.replace('<template id="sxfig">', SHARE_CARDS + '<template id="sxfig">')

# ---- head: fonts, icons, description
html = re.sub(r'<link href="https://fonts\.googleapis\.com[^>]*>', '', html)
html = re.sub(r'<link rel="preconnect"[^>]*>', '', html)
html = re.sub(r'<link rel="icon"[^>]*>', '', html)
html = re.sub(r'<meta name="claude:search"[^>]*>', '', html)
DESC = "The European Trampoline Athletes' Group: the voice of European trampoline, double mini-trampoline and tumbling athletes. Results, records and statistics."
html = html.replace('</head>', f'<meta name="description" content="{DESC}"><meta property="og:title" content="European Trampoline Athletes\' Group"><meta property="og:description" content="{DESC}"><meta property="og:type" content="website"><meta name="theme-color" content="#0f23a0"><link rel="icon" type="image/svg+xml" href="assets/logo/symbol.svg"><link rel="apple-touch-icon" href="assets/logo/icon-180.png"></head>', 1)
html = seo.rewrite_html(html).replace('</head>', seo.head_tags() + '</head>')
write('index.html', html.strip() + '\n')
sprite = open(os.path.join(ROOT, 'generator/prototype/flags/sprite.svg.html'), encoding='utf-8').read()
write('assets/img/flags.svg', sprite.replace('<svg ', '<svg xmlns="http://www.w3.org/2000/svg" ', 1).strip() + '\n')
for route in page_shell.routes():
    write(route + '.html', page_shell.build(route, html))
write('sitemap.xml', seo.sitemap(data['A']))
for f in ('share-group.jpg', 'icon-512.png'):
    shutil.copy(os.path.join(ROOT, 'assets/logo', f), os.path.join(SITE, 'assets/img' if f == 'share-group.jpg' else 'assets/logo', f))

# ---- logo files used by the page
strip = lambda s: re.sub(r'\s+xmlns:c2pa="[^"]*"', '', re.sub(r'<metadata>.*?</metadata>', '', s, flags=re.S))
for source, name in (('symbol-colour', 'symbol'), ('symbol-white', 'symbol-white')):
    write(f'assets/logo/{name}.svg', strip(open(os.path.join(ROOT, f'assets/logo/svg/{source}.svg'), encoding='utf-8').read()))
shutil.copy(os.path.join(ROOT, 'assets/logo/icon-180.png'), os.path.join(SITE, 'assets/logo/icon-180.png'))

# ---- fonts: subset (Latin incl. the accents in athletes' names) and convert to woff2
UNI = 'U+0020-007E,U+00A0-024F,U+02C6-02DD,U+2010-2027,U+2030-203A,U+20AC,U+2122,U+2190-2193,U+2212,U+00D7'
FONTS = [('BarlowCondensed-SemiBold', 'Barlow Condensed', '600', 'normal'), ('BarlowCondensed-Bold', 'Barlow Condensed', '700', 'normal'),
         ('BarlowCondensed-ExtraBold', 'Barlow Condensed', '800', 'normal'), ('BarlowCondensed-Black', 'Barlow Condensed', '900', 'normal'),
         ('BarlowCondensed-ExtraBoldItalic', 'Barlow Condensed', '800', 'italic'), ('BarlowCondensed-BlackItalic', 'Barlow Condensed', '900', 'italic'),
         ('InterTight', 'Inter Tight', '100 900', 'normal')]
face = ''
for f, fam, w, st in FONTS:
    out = os.path.join(SITE, 'assets/fonts', f + '.woff2')
    if not os.path.exists(out):   # delete a .woff2 to make it again: each version of fonttools writes different bytes
        subset.main([os.path.join(ROOT, 'tools/fonts-src', f + '.ttf'), '--unicodes=' + UNI, '--flavor=woff2', '--layout-features=*', '--output-file=' + out])
    face += f"@font-face{{font-family:'{fam}';font-style:{st};font-weight:{w};font-display:swap;src:url(../fonts/{f}.woff2) format('woff2')}}\n"
write('assets/css/fonts.css', face)
for lic in ('OFL-BarlowCondensed.txt', 'OFL-InterTight.txt'):
    shutil.copy(os.path.join(ROOT, 'tools/fonts-src', lic), os.path.join(SITE, 'assets/fonts', lic))

# ---- hosting rules (Cloudflare Pages)
# Styles, scripts and data keep their names after a change, so the browser asks each time whether its copy is still good.
# Holding them, even for minutes, mixes old and new scripts after a publication and whole parts of a page stay empty.
SCRIPT_SRC, CONNECT_SRC = seo.csp_extra()
write('_headers', """/*
  Content-Security-Policy: default-src 'self'; script-src 'self'""" + SCRIPT_SRC + """; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; connect-src 'self'""" + CONNECT_SRC + """; object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'
  X-Content-Type-Options: nosniff
  X-Frame-Options: DENY
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=()
  Cross-Origin-Opener-Policy: same-origin
""" + seo.robots_header() + seo.hidden_pages_headers() + """
/assets/fonts/*
  Cache-Control: public, max-age=31536000, immutable

/assets/img/*
  Cache-Control: public, max-age=31536000, immutable

/assets/css/*
  Cache-Control: public, max-age=0, must-revalidate

/assets/js/*
  Cache-Control: public, max-age=0, must-revalidate

/data/*
  Cache-Control: public, max-age=0, must-revalidate
""")
write('_redirects', seo.redirects())
write('robots.txt', seo.robots_txt())
write('404.html', '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Page not found · European Trampoline Athletes\' Group</title><link rel="stylesheet" href="/assets/css/fonts.css"><body style="margin:0;min-height:100vh;display:grid;place-items:center;background:#0f23a0;color:#fff;font-family:\'Inter Tight\',system-ui,sans-serif;text-align:center"><div><img src="/assets/logo/symbol.svg" alt="" width="96" height="96"><h1 style="font:italic 900 64px/1 \'Barlow Condensed\',sans-serif;text-transform:uppercase;margin:18px 0 8px">Out of bounds</h1><p>This page does not exist.</p><p><a href="/" style="color:#fff;font-weight:700">Back to the home page</a></p></div></body></html>\n')
sizes = {os.path.relpath(os.path.join(dp, f), SITE): os.path.getsize(os.path.join(dp, f)) for dp, _, fs in os.walk(SITE) for f in fs}
for k in sorted(sizes): print(f'{sizes[k]:>9,}  {k}')
print('inline handlers moved:', n)
