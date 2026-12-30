"""Run after build_full_site.py."""
import json, re, html
from pathlib import Path
from xml.etree import ElementTree as ET
from urllib.parse import urlsplit

root = Path(__file__).resolve().parents[1]
urls = ET.parse(root / "sitemap.xml").findall("{*}url")
# 68 non-guide pages and the standalone water/oil guide per locale.
catalog = json.loads((root / "_builder/batch1/master_batch1_en.json").read_text(encoding="utf-8"))
assert len(urls) == (69 + len(catalog["guides"])) * 11
assert len({u.findtext("{*}loc") for u in urls}) == len(urls)
guides = 0
for url in urls:
    loc = url.findtext("{*}loc")
    path = urlsplit(loc).path
    page = root / (path[1:] + ("index.html" if path.endswith("/") else ""))
    source = page.read_text(encoding="utf-8")
    assert f'rel="canonical" href="{loc}"' in source, loc
    assert len(re.findall(r'<link [^>]*hreflang=', source)) == 12, loc
    assert 'main.js?v=' in source, loc
    if path.startswith("/ko/"):
        assert source.count("locales/ko.js") == 1, loc
    if path.count("/") == 1 or path.split("/")[1] in ("resources","products","markets","tools"):
        assert "wa.me/" not in source and "lead-form" not in source, loc
    blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', source, re.S)
    assert blocks, loc
    graphs = [json.loads(b) for b in blocks]
    if path.endswith("/resources/water-vs-oil-mtc-guide.html"):
        guides += 1
        body = html.unescape(source.split("<main",1)[1].split("</main>")[0])
        faq = [n for g in graphs for n in g.get("@graph",[g]) if n.get("@type") == "FAQPage"]
        assert len(faq) == 1, loc
        for item in faq[0]["mainEntity"]:
            assert item["name"] in body and item["acceptedAnswer"]["text"] in body, loc
assert guides == 11
print(f"{len(urls)} pages and 11 guide FAQs passed")
