"""Run after build_full_site.py. Check published HTML without sending requests."""
from pathlib import Path
from xml.etree import ElementTree
from urllib.parse import urljoin, urlsplit
from html.parser import HTMLParser
import json

ROOT = Path(__file__).resolve().parents[1]
BASE = 'https://moldtempsys.com/'
class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = []
        self.ld = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.tags.append((tag, attrs))
        if tag == 'script':
            self.ld = attrs.get('type') == 'application/ld+json'

    def handle_endtag(self, tag):
        if tag == 'script':
            self.ld = False

    def handle_data(self, data):
        if self.ld:
            json.loads(data)

def local(url):
    path = urlsplit(url).path.lstrip('/')
    return ROOT / path / 'index.html' if not path or path.endswith('/') else ROOT / path

urls = {node[0].text: {s.get('hreflang'):s.get('href') for s in node if s.get('hreflang')}
        for node in ElementTree.parse(ROOT / 'sitemap.xml').getroot()}
for url, alts in urls.items():
    parser = Page()
    parser.feed(local(url).read_text(encoding='utf-8'))
    tags = parser.tags
    links = [a for t,a in tags if t == 'link']
    assert [a['href'] for a in links if a.get('rel') == 'canonical'] == [url], url
    assert {a['hreflang']:a['href'] for a in links if 'hreflang' in a} == alts, url
    assert len(alts) == 12 and all(urls[v] == alts for v in alts.values()), url
    assert sum(t == 'h1' for t,a in tags) == 1, url
    for t,a in tags:
        if t == 'meta' and a.get('name') == 'robots':
            assert 'noindex' not in a['content'], url
        if t == 'a' and a.get('href'):
            dest = urljoin(url,a['href'])
            if dest.startswith(BASE):
                assert not urlsplit(dest).path.endswith('/index.html'), (url,dest)
                assert local(dest).is_file(), (url,dest)
print(f'Passed search checks for {len(urls)} pages')
