#!/usr/bin/env python3
"""SEO health check for chibuikeokafor.com. Read-only. Run from the repository root: python3 tools/seo_check.py
Exit code 0 = no errors, 1 = at least one error."""
import re, os, sys, glob, json, html, collections
import xml.etree.ElementTree as ET
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HOST = 'https://chibuikeokafor.com'
NOINDEX_OK = {'404.html', 'contact-skyview.html'}
errors, seen, inl = [], collections.defaultdict(list), collections.Counter()
files = sorted(glob.glob('*.html')); redir = {l.split()[0] for l in open('_redirects') if l.startswith('/')}
url = lambda f: '/' if f == 'index.html' else '/' + f[:-5]
paths = {url(f) for f in files}
def one(s, p):
    m = re.search(p, s, re.S); return html.unescape(m[1]).strip() if m else ''
for f in files:
    if f in NOINDEX_OK: continue
    s = open(f, encoding='utf-8').read(); E = lambda m: errors.append(f'{f}: {m}')
    t, d = one(s, r'<title>(.*?)</title>'), one(s, r'<meta name="description" content="([^"]*)"')
    if not t or len(t) > 65: E(f'title length {len(t)}')
    if not 70 <= len(d) <= 170: E(f'description length {len(d)}')
    seen[t].append(f); seen[d].append(f)
    if len(re.findall(r'<h1[\s>]', s)) != 1: E('needs exactly one h1')
    if one(s, r'<link rel="canonical" href="([^"]+)"') != HOST + url(f): E('wrong canonical')
    if 'noindex' in one(s, r'<meta name="robots" content="([^"]+)"'): E('noindex')
    for tag in ('property="og:title"', 'property="og:image"', 'property="og:url"', 'name="twitter:card"'):
        if s.count(tag) != 1: E(f'{tag} appears {s.count(tag)} times')
    blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S)
    if len(blocks) != 1: E(f'{len(blocks)} JSON-LD blocks')
    for b in blocks:
        try:
            g = json.loads(b)['@graph']; ids = {x.get('@id') for x in g}
            for r in re.findall(r'\{"@id": "([^"]+)"\}', b):
                if r not in ids: E(f'JSON-LD reference not defined: {r}')
        except Exception as e: E(f'JSON-LD: {e}')
    for i in re.findall(r'<img\b[^>]*>', s):
        if not re.search(r'alt="[^"]+"', i): E('image without alt: ' + i[:80])
        if 'src="http' not in i and 'width=' not in i: E('image without size: ' + i[:80])
    for a in re.findall(r'(?:src|poster)="((?:images|videos|/js)/?[^"]+)"', s):
        if not os.path.exists(a.lstrip('/')): E('missing file: ' + a)
    for h in re.findall(r'<a\b[^>]*?href="([^"]+)"', s):
        h = re.sub(r'^https://(www\.)?chibuikeokafor\.com', '', h) or '/'
        if re.match(r'(https?:|mailto:|tel:|#)', h): continue
        p = '/' + h.lstrip('/').split('#')[0].split('?')[0]
        if p not in paths and p not in redir: E('broken link: ' + h)
        elif p != url(f): inl[p] += 1
for v, fs in seen.items():
    if len(fs) > 1: errors.append(f'duplicate title/description on {fs}: {v[:60]}')
want = {HOST + url(f) for f in files if f not in NOINDEX_OK}
got = {e.text for e in ET.parse('sitemap.xml').iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')}
if want != got: errors.append(f'sitemap mismatch: {want ^ got}')
for p in want:
    if p != HOST + '/' and not inl[p[len(HOST):]]: errors.append('no internal links to ' + p)
if f'Sitemap: {HOST}/sitemap.xml' not in open('robots.txt').read(): errors.append('robots.txt: sitemap line missing')
for m in errors: print('ERROR', m)
print(f'{len(want)} pages, {len(errors)} errors'); sys.exit(bool(errors))
