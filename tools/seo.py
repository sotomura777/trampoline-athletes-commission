"""Search engines, sharing and visitor metrics for the static site.

Called by split_site.py. Everything that depends on the address of the site is read from
tools/site_config.json, so buying a domain means changing one line there:

- site_url                    address used in canonical links, the sitemap and sharing previews
- indexable                   false keeps the whole site out of search engines (X-Robots-Tag: noindex)
- cloudflare_analytics_token  token of Cloudflare Web Analytics (public); empty = no metrics script

What it does
- every page gets a real address (/ranking instead of #ranking); the browser moves between them
  without reloading (History API) and old #links are redirected
- title, description and canonical link per page, and one address per athlete (/athlete?id=...)
- pages marked "standalone" in site_pages.json have their own file in site/ (eras.html) and are not routed by the browser
- sitemap.xml, robots.txt, sharing tags (Open Graph), organisation data (JSON-LD)
"""
import json, os, re
from urllib.parse import quote

HERE = os.path.dirname(os.path.abspath(__file__))
CONFIG = json.load(open(os.path.join(HERE, 'site_config.json'), encoding='utf-8'))
PAGES = json.load(open(os.path.join(HERE, 'site_pages.json'), encoding='utf-8'))
ROUTER = open(os.path.join(HERE, 'router.js'), encoding='utf-8').read()
BEACON = 'https://static.cloudflareinsights.com/beacon.min.js'


def path_of(route):
    return '/' if route == 'home' else '/' + route


def full_title(route):
    name = CONFIG['site_name']
    return name if route == 'home' else f"{PAGES[route]['title']} · {name}"


def rewrite_html(html):
    """Real addresses for links and absolute addresses for files, so pages work at any path."""
    def link(m):
        route = m.group(1)
        return f'href="{path_of(route)}"' if route in PAGES else m.group(0)
    html = re.sub(r'href="#([a-z]+)"', link, html)
    html = re.sub(r'(href|src)="(assets|data)/', r'\1="/\2/', html)
    return html


def rewrite_js(js):
    """The prototype routes with location.hash; the site routes with the path."""
    swaps = [("(location.hash||'#home').slice(1)", 'TAC_ROUTE()', 2),
             ("location.hash='#athlete'", "TAC_GO('athlete')", 2),
             ("addEventListener('hashchange',", "addEventListener('tac:route',", 3),
             ("cur=i}", "cur=i;TAC_ATHLETE(a)}", 1),
             ("const aq=/[?&]a=([^&#]+)/.exec(location.search);if(aq)",
              "const iq=/[?&]id=(\\d+)/.exec(location.search),ii=iq?A.findIndex(a=>a[0]==iq[1]):-1;"
              "addEventListener('popstate',()=>{const q=/[?&]id=(\\d+)/.exec(location.search),k=q?A.findIndex(a=>a[0]==q[1]):-1;"
              "if(q&&k!==cur)openId(q[1])});"
              "const aq=/[?&]a=([^&#]+)/.exec(location.search);if(ii>=0)show(ii);"
              "else if(iq)openId(iq[1]).then(ok=>{if(!ok&&sug.length)show(sug[0])});else if(aq)", 1)]
    for old, new, count in swaps:
        assert js.count(old) == count, (old, js.count(old))
        js = js.replace(old, new)
    meta = {r: [full_title(r), p['description']] for r, p in PAGES.items() if not p.get('standalone')}
    head = ROUTER.replace('__PAGES__', json.dumps(meta, ensure_ascii=False, separators=(',', ':')))
    head = head.replace('__SITE_URL__', CONFIG['site_url']).replace('__SITE_NAME__', CONFIG['site_name'].replace("'", "\\'"))
    return head + '\n' + js


def head_tags():
    url, name, desc = CONFIG['site_url'], CONFIG['site_name'], PAGES['home']['description']
    image = url + '/assets/img/share-group.jpg'
    org = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'SportsOrganization', '@id': url + '/#organization', 'name': name, 'url': url + '/',
         'logo': url + '/assets/logo/icon-512.png', 'sport': ['Trampoline', 'Double mini-trampoline', 'Tumbling']},
        {'@type': 'WebSite', '@id': url + '/#website', 'name': name, 'url': url + '/', 'inLanguage': 'en',
         'publisher': {'@id': url + '/#organization'}}]}
    # no canonical link here: index.html is served at every address and router.js writes the right one
    tags = [f'<meta property="og:site_name" content="{name}">', f'<meta property="og:url" content="{url}/">',
            f'<meta property="og:image" content="{image}">', '<meta property="og:image:width" content="1200">',
            '<meta property="og:image:height" content="630">', '<meta property="og:locale" content="en_GB">',
            '<meta name="twitter:card" content="summary_large_image">', f'<meta name="twitter:title" content="{name}">',
            f'<meta name="twitter:description" content="{desc}">', f'<meta name="twitter:image" content="{image}">',
            '<script type="application/ld+json">' + json.dumps(org, separators=(',', ':')) + '</script>']
    if not CONFIG['indexable']:
        tags.append('<meta name="robots" content="noindex">')
    return ''.join(tags)


def body_tags():
    token = CONFIG['cloudflare_analytics_token']
    if not token:
        return ''
    return f'<script defer src="{BEACON}" data-cf-beacon=\'{{"token":"{token}"}}\'></script>'


def csp_extra():
    """Hosts the metrics script needs, only when metrics are on."""
    if not CONFIG['cloudflare_analytics_token']:
        return '', ''
    return ' https://static.cloudflareinsights.com', ' https://cloudflareinsights.com'


def robots_header():
    return '' if CONFIG['indexable'] else '  X-Robots-Tag: noindex\n'


def hidden_pages_headers():
    """Pages that still hold examples ("hidden" in site_pages.json) stay out of search engines."""
    hidden = [route for route, page in PAGES.items() if page.get('hidden')]
    return ''.join(f'\n{path_of(route)}\n  X-Robots-Tag: noindex\n' for route in hidden)


def redirects():
    """Addresses that changed name: the links already shared keep working."""
    return ''.join(f'{old} {new} 301\n' for old, new in CONFIG['old_addresses'].items())


def robots_txt():
    return f"User-agent: *\nAllow: /\n\nSitemap: {CONFIG['site_url']}/sitemap.xml\n"


def sitemap(athletes, texts=()):
    """athletes: rows of the data file, [wg_id, name, ...]. texts: addresses of the texts of /vision."""
    url = CONFIG['site_url']
    rows = [f'<url><loc>{url}{path_of(r)}</loc><priority>{"1.0" if r == "home" else "0.8"}</priority></url>'
            for r, p in PAGES.items() if p.get('sitemap', True) and not p.get('hidden')]
    rows += [f'<url><loc>{url}/{address}</loc><priority>0.7</priority></url>' for address in texts]
    rows += [f'<url><loc>{url}/athlete?a={quote(a[1])}&amp;id={a[0]}</loc><priority>0.5</priority></url>' for a in athletes]
    return '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + '\n'.join(rows) + '\n</urlset>\n'
