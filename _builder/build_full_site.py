#!/usr/bin/env python3
"""
KronTherm Unified 10-Language Full-Site SEO Builder (Batch 1 + Batch 2)
Builds:
  - 13 existing core/LP pages (upgraded with flagship FAQs, 20-model catalog, 16-guide KB, internal links)
  - 20 specialized sub-model product pages (products/<slug>.html) with Product + FAQPage JSON-LD
  - 15 engineering selection & troubleshooting articles (resources/<slug>.html) with Article + FAQPage JSON-LD
  - 2 standalone interactive engineering calculators (tools/<slug>.html) when Batch 2 data is ready
  - 5 regional export market pages (markets/<slug>.html) when Batch 2 data is ready
  - Full 11-tag hreflang cluster, canonical URLs, OG/Twitter cards, <picture> WebP + explicit dimensions,
    multilingual sitemap.xml with xhtml:link alternates, and updated robots.txt.
"""
import os
import re
import json
import posixpath
import mtc_sizing as sizing
from guide_actions import (CONTACT_ONLY, GUIDE_ACTIONS, LEAD_FORM, PILOT, UPDATED,
                           TH_SELECTION, TH_SELECTION_DATE, english_contact_choice, pilot_forms, render_action)
import html as html_mod
from html.parser import HTMLParser
try:
    from PIL import Image
except ImportError:
    Image = None

SCRATCH = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(SCRATCH)
SNAPSHOT_DIR = os.path.join(SCRATCH, "src_snapshot")
LOCALES_JSON_DIR = os.path.join(SCRATCH, "locales_json")
B1_DIR = os.path.join(SCRATCH, "batch1")
B2_DIR = os.path.join(SCRATCH, "batch2")

# Single constant to switch when binding a custom domain (e.g. "https://www.yourcompany.com")
BASE_URL = "https://moldtempsys.com"
ROOT_LANG = "zh"
LASTMOD = "2026-12-15"

LANGUAGES = [
    {"code": "zh", "hreflang": "zh-CN", "og_locale": "zh_CN", "dir": "ltr", "font": None, "label": "简体中文"},
    {"code": "en", "hreflang": "en",    "og_locale": "en_US", "dir": "ltr", "font": None, "label": "English"},
    {"code": "ko", "hreflang": "ko",    "og_locale": "ko_KR", "dir": "ltr", "font": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;600;700&display=swap", "label": "한국어"},
    {"code": "es", "hreflang": "es",    "og_locale": "es_MX", "dir": "ltr", "font": None, "label": "Español"},
    {"code": "vi", "hreflang": "vi",    "og_locale": "vi_VN", "dir": "ltr", "font": None, "label": "Tiếng Việt"},
    {"code": "th", "hreflang": "th",    "og_locale": "th_TH", "dir": "ltr", "font": "https://fonts.googleapis.com/css2?family=Noto+Sans+Thai:wght@400;500;600;700&display=swap", "label": "ไทย"},
    {"code": "id", "hreflang": "id",    "og_locale": "id_ID", "dir": "ltr", "font": None, "label": "Bahasa Indonesia"},
    {"code": "ms", "hreflang": "ms",    "og_locale": "ms_MY", "dir": "ltr", "font": None, "label": "Bahasa Melayu"},
    {"code": "hi", "hreflang": "hi",    "og_locale": "hi_IN", "dir": "ltr", "font": "https://fonts.googleapis.com/css2?family=Noto+Sans+Devanagari:wght@400;500;600;700&display=swap", "label": "हिन्दी"},
    {"code": "ar", "hreflang": "ar",    "og_locale": "ar_SA", "dir": "rtl", "font": "https://fonts.googleapis.com/css2?family=Noto+Sans+Arabic:wght@400;500;600;700&display=swap", "label": "العربية"},
    {"code": "tr", "hreflang": "tr",    "og_locale": "tr_TR", "dir": "ltr", "font": None, "label": "Türkçe"},
]

CORE_PAGES = [
    "index.html",
    "applications.html",
    "factory.html",
    "contact.html",
    "products/index.html",
    "products/mold-temperature-controller.html",
    "products/industrial-chiller.html",
    "products/plastic-granulator.html",
    "resources/index.html",
    "resources/water-vs-oil-mtc-guide.html",
    "lp/mold-temperature-controller.html",
    "lp/industrial-chiller.html",
    "lp/plastic-granulator.html",
]

EN_SEO_OVERRIDES = {
    "index.html": (
        "BoYuan | Mold Temp Controller, Chiller & Granulator OEM",
        "Huizhou manufacturer of mold temp controllers (up to 350°C), 1–280HP industrial chillers & plastic granulators. 3,600 units in stock, 24h ship, CE & ISO."
    ),
    "products/index.html": (
        "Plastics Auxiliary Equipment Catalog | 20+ Models | BoYuan",
        "Explore 20+ mold temperature controllers (120–350°C), air & water chillers (1–280HP), plastic granulators (50–1500 kg/h), dryers & robots. Factory direct."
    ),
    "products/mold-temperature-controller.html": (
        "Mold Temperature Controller (180°C Water / 350°C Oil)",
        "Factory direct water & oil mold temperature controllers (6–48kW, ±0.1°C PID, SUS 304 piping, CE). Explore 8 MTC models & get factory quotes."
    ),
    "products/industrial-chiller.html": (
        "Industrial Process Chiller (Air & Water, 1–280HP) | BoYuan",
        "Factory direct air, water, Hanbell screw & 48°C tropicalized industrial chillers (1–280HP) for injection & blow molding. CE certified, 24h stock dispatch."
    ),
    "products/plastic-granulator.html": (
        "Plastic Granulator & Crusher (50–1500 kg/h) | BoYuan",
        "Factory direct beside-press, 65dB silent, central & heavy-duty plastic granulators (50–1500 kg/h). SKD-11 hardened alloy blades, low-dust regrind, CE."
    ),
    "applications.html": (
        "Plastics Industry Applications & Turnkey Auxiliary Systems",
        "Complete mold temperature control, process cooling & granulator systems for injection molding, extrusion, blow molding, die casting, rubber & PCB plants."
    ),
    "factory.html": (
        "35,000 m² Huizhou Source Factory & QA | BoYuan Machinery",
        "Tour BoYuan's 35,000 m² Huizhou plant: 15,000+ units/yr, 3,600 units in stock, 24h full-load QA testing, CE & ISO9001, OEM support & global plant cases."
    ),
    "resources/index.html": (
        "16 MTC, Chiller & Granulator Engineering Guides | BoYuan",
        "Engineering selection guides, kW & HP sizing formulas, water vs. oil MTC comparisons, and alarm troubleshooting checklists for plastics molding plants."
    ),
    "resources/water-vs-oil-mtc-guide.html": (
        "Water vs. Oil Mold Temperature Controller: Selection Guide",
        "Water type (180°C) vs. oil type (350°C) mold temperature controller: compare heat transfer, operating cost, cleanliness & best plastics molding uses."
    ),
    "contact.html": (
        "Contact BoYuan | 2026 Factory Price List & Sizing Quote",
        "Request factory direct pricing, PDF catalogs, custom voltage quotes or distributor terms for BoYuan mold temp controllers, chillers & granulators."
    ),
}

CORE_PAGE_META = {
    "index.html":                                 {"img": "workshop-hero.jpg",   "priority": "1.0", "og_type": "website"},
    "products/index.html":                        {"img": "mtc-studio.jpg",      "priority": "0.9", "og_type": "website"},
    "products/mold-temperature-controller.html":  {"img": "mtc-water.jpg",       "priority": "0.9", "og_type": "website"},
    "products/industrial-chiller.html":           {"img": "chiller-air.jpg",     "priority": "0.9", "og_type": "website"},
    "products/plastic-granulator.html":           {"img": "granulator-main.jpg", "priority": "0.9", "og_type": "website"},
    "applications.html":                          {"img": "app-injection.jpg",   "priority": "0.8", "og_type": "website"},
    "factory.html":                               {"img": "factory-line.jpg",    "priority": "0.8", "og_type": "website"},
    "resources/index.html":                       {"img": "mtc-studio.jpg",      "priority": "0.8", "og_type": "website"},
    "resources/water-vs-oil-mtc-guide.html":      {"img": "mtc-water.jpg",       "priority": "0.7", "og_type": "article"},
    "contact.html":                               {"img": "workshop-hero.jpg",   "priority": "0.8", "og_type": "website"},
}

FLAGSHIP_SPECS = {
    "products/mold-temperature-controller.html": {
        "sku": "BY-MT-SERIES",
        "price_key": "mtc",
        "category_key": "mtc",
        "category": "Mold Temperature Controllers",
        "images": ["mtc-water.jpg", "mtc-dual.jpg", "mtc-studio.jpg", "factory-line.jpg"],
        "related_guides": ["water-vs-oil-mtc-guide", "mtc-heating-power-calculation-guide", "mtc-common-alarms-troubleshooting"],
        "props": [
            ("Max Operating Temperature", "120–180°C Water / 180–350°C Thermal Oil"),
            ("Temperature Accuracy", "±0.1°C PID"),
            ("Heating Power", "6 kW – 48 kW"),
            ("Piping Material", "SUS 304 Stainless Steel"),
            ("Certifications", "CE, ISO 9001:2015, RoHS"),
        ],
    },
    "products/industrial-chiller.html": {
        "sku": "BY-CH-SERIES",
        "price_key": "chiller",
        "category_key": "chiller",
        "category": "Industrial Process Chillers",
        "images": ["chiller-air.jpg", "chiller-blue.jpg", "chiller-screw-water.jpg", "chiller-screw-air.jpg"],
        "related_guides": ["injection-molding-chiller-sizing-formula", "air-cooled-vs-water-cooled-chiller-guide", "high-ambient-48c-chiller-guide"],
        "props": [
            ("Cooling Capacity", "1 HP – 280 HP (up to 924 kW)"),
            ("Outlet Water Temperature", "5°C – 35°C"),
            ("Compressor Brand", "Copeland / Danfoss / Hanbell / Fusheng"),
            ("Ambient Rating", "Up to 48°C Tropicalized Option"),
            ("Certifications", "CE, ISO 9001:2015, RoHS"),
        ],
    },
    "products/plastic-granulator.html": {
        "sku": "BY-GR-SERIES",
        "price_key": "granulator",
        "category_key": "granulator",
        "category": "Plastic Granulators & Crushers",
        "images": ["granulator-heavy.jpg", "granulator-main.jpg", "granulator-silent.jpg", "granulator-blades.jpg"],
        "related_guides": ["plastic-granulator-rotor-blade-selection", "granulator-blade-sharpening-gap-maintenance", "central-auxiliary-plant-layout-guide"],
        "props": [
            ("Crushing Capacity", "50 – 1,500 kg/h"),
            ("Motor Power", "2.2 kW – 75 kW"),
            ("Blade Material", "SKD-11 / 9CrSi Hardened Alloy Steel"),
            ("Acoustic Option", "Low-Speed Silent Series (65 dB)"),
            ("Certifications", "CE, ISO 9001:2015, RoHS"),
        ],
    },
}

IMG_V = "?v=20261210"

STUDIO_WHITE_IMGS = {
    "mtc-studio.jpg", "mtc-water.jpg", "mtc-dual.jpg",
    "chiller-air.jpg", "chiller-blue.jpg", "chiller-screw-water.jpg", "chiller-screw-air.jpg", "chiller-laser.jpg",
    "granulator-main.jpg", "granulator-heavy.jpg", "granulator-medium.jpg", "granulator-silent.jpg",
    "aux-dehumidifier.jpg", "aux-hopper-dryer.jpg", "aux-vacuum-loader.jpg", "aux-color-doser.jpg",
    "aux-mixer-blender.jpg", "aux-industrial-ac.jpg", "aux-servo-robot.jpg"
}

PRICE_I18N = {
    "en": {"label": "Factory Ref. Price", "prefix": "From ", "suffix": " USD", "note": "* Price varies depending on configuration"},
    "ko": {"label": "공장 참고가", "prefix": "", "suffix": " USD~", "note": "* 구성 및 사양에 따라 가격이 달라질 수 있습니다"},
    "zh": {"label": "出厂参考价", "prefix": "", "suffix": " 美元起", "note": "* 价格会因配置不同调整"},
    "es": {"label": "Precio ref. de fábrica", "prefix": "Desde ", "suffix": " USD", "note": "* El precio varía según la configuración"},
    "vi": {"label": "Giá tham khảo tại xưởng", "prefix": "Từ ", "suffix": " USD", "note": "* Giá có thể thay đổi tùy theo cấu hình"},
    "th": {"label": "ราคาอ้างอิงจากโรงงาน", "prefix": "เริ่มต้น ", "suffix": " USD", "note": "* ราคาอาจปรับเปลี่ยนตามสเปกและการตั้งค่า"},
    "id": {"label": "Harga ref. pabrik", "prefix": "Mulai ", "suffix": " USD", "note": "* Harga dapat berubah sesuai konfigurasi"},
    "ms": {"label": "Harga rujukan kilang", "prefix": "Bermula ", "suffix": " USD", "note": "* Harga tertakluk kepada perubahan mengikut konfigurasi"},
    "hi": {"label": "फ़ैक्टरी संदर्भ मूल्य", "prefix": "", "suffix": " USD से शुरू", "note": "* कीमत कॉन्फ़िगरेशन के अनुसार बदल सकती है"},
    "ar": {"label": "السعر المرجعي من المصنع", "prefix": "يبدأ من ", "suffix": " USD", "note": "* يتغير السعر حسب المواصفات والتجهيزات"},
    "tr": {"label": "Fabrika Referans Fiyatı", "prefix": "", "suffix": " USD'den başlayan", "note": "* Fiyat konfigürasyona göre değişiklik gösterebilir"},
}

def load_prices_from_config():
    raw = open(os.path.join(REPO_ROOT, "assets/js/site-config.js"), encoding="utf-8").read()
    prices = {"mtc": 400, "chiller": 350, "granulator": 300, "highEnd": 800, "currency": "USD", "symbol": "$"}
    m_block = re.search(r"prices\s*:\s*\{([^}]+)\}", raw, re.S)
    if m_block:
        blk = m_block.group(1)
        for k in ("mtc", "chiller", "granulator", "highEnd"):
            mk = re.search(rf"\b{k}\s*:\s*([0-9]+(?:\.[0-9]+)?)", blk)
            if mk:
                v = float(mk.group(1))
                prices[k] = int(v) if v.is_integer() else v
        mc = re.search(r'currency\s*:\s*"([^"]+)"', blk)
        if mc: prices["currency"] = mc.group(1)
        ms = re.search(r'symbol\s*:\s*"([^"]+)"', blk)
        if ms: prices["symbol"] = ms.group(1)
    return prices

PRICES = load_prices_from_config()
SEO_11 = json.load(open(os.path.join(SCRATCH, "seo_overrides_11lang.json"), encoding="utf-8"))

_BRAND_TAIL_RE = re.compile(
    r"\s*[\|｜]\s*(?:BoYuan(?:\s+(?:Machinery|OEM|Üretici|निर्माता|源头厂家))?|"
    r"Fabricante BoYuan|Nhà sản xuất BoYuan|โรงงานผู้ผลิต BoYuan|Produsen BoYuan|"
    r"Pengilang BoYuan|الشركة المصنعة BoYuan|제조사 BoYuan|博远制冷|博远)\s*$",
    re.I,
)

_DANGLING_TAIL_RE = re.compile(
    r"\s+(?:to|with|for|of|and|&|in|on|at|by|the|a|an|that|which|from|using|plus|para|con|de|del|en|y|cho|với|và|untuk|dengan|dan|ve|ile|için)\s*$",
    re.I,
)

def _clean_trim(text, max_len):
    text = re.sub(r"\s+", " ", (text or "")).strip()
    if len(text) <= max_len:
        return text
    cut = text[:max_len]
    res = None
    # Prefer cutting at clean sentence/clause/word boundary when possible
    for sep in (". ", "。", " | ", "｜", " – ", " - ", ", ", "، ", " "):
        idx = cut.rfind(sep)
        if idx >= int(max_len * 0.56):
            res = cut[:idx].rstrip(" ,;:|–—-·،")
            break
    if res is None:
        res = cut.rstrip(" ,;:|–—-·،")
    # Strip trailing dangling prepositions/conjunctions cleanly
    for _ in range(3):
        cleaned = _DANGLING_TAIL_RE.sub("", res).rstrip(" ,;:|–—-·،&")
        if cleaned == res:
            break
        res = cleaned
    return res

def fit_meta_title(title, lang_code):
    limit = 32 if lang_code == "zh" else (36 if lang_code == "ko" else 60)
    t = re.sub(r"\s+", " ", (title or "")).strip()
    if len(t) <= limit:
        return t
    # First strip redundant trailing brand tail before trimming keywords
    t_nb = _BRAND_TAIL_RE.sub("", t).strip()
    if len(t_nb) <= limit:
        return t_nb
    return _clean_trim(t_nb, limit)

def fit_meta_desc(desc, lang_code):
    limit = 88 if lang_code == "zh" else (96 if lang_code == "ko" else 158)
    d = re.sub(r"\s+", " ", (desc or "")).strip()
    if len(d) <= limit:
        return d
    return _clean_trim(d, limit)

def optimize_submodel_seo(p, lang_code, raw_title, raw_desc):
    pkey = p["price_key"]
    price_str = fmt_price_str(pkey)
    if lang_code == "zh":
        base_t = _BRAND_TAIL_RE.sub("", raw_title).strip()
        if len(base_t) + 3 <= 32:
            title = f"{base_t}｜博远"
        else:
            title = fit_meta_title(base_t, "zh")
        hook = SEO_11.get("submodel_zh_hook", "惠州源头工厂直供，3600台现货。")
        if "惠州" not in raw_desc and "博远" not in raw_desc:
            desc = fit_meta_desc(f"{hook}{raw_desc}", "zh")
        else:
            desc = fit_meta_desc(raw_desc, "zh")
        return title, desc

    # Non-Chinese: sync China factory-direct + exact starting price ($400/$350/$300/$800) with SERP budget
    t_lim = 36 if lang_code == "ko" else 60
    d_lim = 96 if lang_code == "ko" else 158
    price_tag = f" | {price_str}+"
    base_t = _BRAND_TAIL_RE.sub("", raw_title).strip()
    if price_str not in base_t:
        if len(base_t) + len(price_tag) <= t_lim:
            title = base_t + price_tag
        else:
            title = _clean_trim(base_t, t_lim - len(price_tag)) + price_tag
    else:
        title = fit_meta_title(base_t, lang_code)

    hook_tpl = SEO_11.get("submodel_price_hook", {}).get(lang_code, "China factory-direct from {price} USD.")
    hook = hook_tpl.replace("{price}", price_str)
    clean_body = re.sub(r"^(?:Factory-direct|Factory direct)\s+", "", (raw_desc or "").strip(), flags=re.I)
    if price_str not in clean_body:
        avail = d_lim - len(hook) - 2
        body = _clean_trim(clean_body, max(40, avail))
        if lang_code == "en" and body and body[-1] not in ".!?":
            # Avoid partial phrase ending like "with 42CrMo claw" or "produce uniform"
            if re.search(r"\b(?:with\s+\w+\s+\w+)$", body, re.I) and "," in body:
                cand = body.rsplit(",", 1)[0].strip()
                if len(cand) >= 48:
                    body = cand
            body = re.sub(r"\s+produce\s+uniform$", " for low-dust regrind", body, flags=re.I)
            body = body.rstrip(" ,;:") + "."
        sep = "" if lang_code == "th" else " "
        desc = f"{hook}{sep}{body}".strip()
        if lang_code == "en" and "quote" not in desc.lower():
            cta_tail = " 1h quote." if re.search(r"\bCE\b", desc) else " CE, 1h quote."
            if len(desc) + len(cta_tail) <= d_lim:
                desc += cta_tail
        if len(desc) > d_lim:
            desc = _clean_trim(desc, d_lim)
    else:
        desc = fit_meta_desc(clean_body, lang_code)
    return title, desc

# Load image dimensions from disk (with stdlib JSON cache fallback when Pillow is not installed)
IMG_DIMS = {}
_dims_cache_fp = os.path.join(SCRATCH, "img_dims_cache.json")
if os.path.isfile(_dims_cache_fp):
    for _k, _v in json.load(open(_dims_cache_fp, encoding="utf-8")).items():
        IMG_DIMS[_k] = tuple(_v)
for fn in os.listdir(os.path.join(REPO_ROOT, "assets/images")):
    fp = os.path.join(REPO_ROOT, "assets/images", fn)
    if fn.endswith(".jpg") and Image is not None:
        IMG_DIMS[fn] = Image.open(fp).size
    elif fn == "favicon.svg":
        IMG_DIMS[fn] = (36, 36)

# Load base 9 non-en/zh locale JSON packs
BASE_LOCALES = {}
for lang in ("ko", "es", "vi", "th", "id", "ms", "hi", "ar", "tr"):
    BASE_LOCALES[lang] = json.load(open(os.path.join(LOCALES_JSON_DIR, f"{lang}.json"), encoding="utf-8"))

# Load Batch 1 master + translations
B1_MASTER = json.load(open(os.path.join(B1_DIR, "master_batch1_en.json"), encoding="utf-8"))
B1_CATALOG = json.load(open(os.path.join(B1_DIR, "catalog_batch1.json"), encoding="utf-8"))
B1_TRANS = {}
for lang in ("zh", "ko", "es", "vi", "th", "id", "ms", "hi", "ar", "tr"):
    tfp = os.path.join(B1_DIR, "translations", f"{lang}.json")
    if os.path.isfile(tfp):
        raw_map = json.load(open(tfp, encoding="utf-8"))
        # Build English -> Translated map
        e2t = {}
        for sid, en_str in B1_CATALOG.items():
            if sid in raw_map and raw_map[sid]:
                e2t[en_str] = raw_map[sid]
        B1_TRANS[lang] = e2t

# Optionally load Batch 2 master + translations when ready
B2_MASTER = None
B2_TRANS = {}
b2_master_fp = os.path.join(B2_DIR, "tools_and_markets_en.json")
b2_cat_fp = os.path.join(B2_DIR, "catalog_batch2.json")
if os.path.isfile(b2_master_fp) and os.path.isfile(b2_cat_fp):
    all_b2_ready = all(os.path.isfile(os.path.join(B2_DIR, "translations", f"{l}.json")) for l in ("zh","ko","es","vi","th","id","ms","hi","ar","tr"))
    if all_b2_ready:
        B2_MASTER = json.load(open(b2_master_fp, encoding="utf-8"))
        b2_cat = json.load(open(b2_cat_fp, encoding="utf-8"))
        for lang in ("zh", "ko", "es", "vi", "th", "id", "ms", "hi", "ar", "tr"):
            raw_map = json.load(open(os.path.join(B2_DIR, "translations", f"{lang}.json"), encoding="utf-8"))
            e2t = {}
            for sid, en_str in b2_cat.items():
                if sid in raw_map and raw_map[sid]:
                    e2t[en_str] = raw_map[sid]
            B2_TRANS[lang] = e2t

B3_DIR = os.path.join(SCRATCH, "batch3")
B3_MASTER = None
B3_TRANS = {}
b3_master_fp = os.path.join(B3_DIR, "lp_upgrade_en.json")
b3_cat_fp = os.path.join(B3_DIR, "catalog_batch3.json")
if os.path.isfile(b3_master_fp) and os.path.isfile(b3_cat_fp):
    all_b3_ready = all(os.path.isfile(os.path.join(B3_DIR, "translations", f"{l}.json")) for l in ("zh","ko","es","vi","th","id","ms","hi","ar","tr"))
    if all_b3_ready:
        B3_MASTER = json.load(open(b3_master_fp, encoding="utf-8"))
        b3_cat = json.load(open(b3_cat_fp, encoding="utf-8"))
        for lang in ("zh", "ko", "es", "vi", "th", "id", "ms", "hi", "ar", "tr"):
            raw_map = json.load(open(os.path.join(B3_DIR, "translations", f"{lang}.json"), encoding="utf-8"))
            e2t = {}
            for sid, en_str in b3_cat.items():
                if sid in raw_map and raw_map[sid]:
                    e2t[en_str] = raw_map[sid]
            B3_TRANS[lang] = e2t

MC_I18N = json.load(open(os.path.join(SCRATCH, "multichannel_i18n.json"), encoding="utf-8"))

def mc(key, lang_code):
    return MC_I18N.get(lang_code, MC_I18N["en"]).get(key, MC_I18N["en"][key])

def wechat_contact_card_html(site_root, lang_code):
    if lang_code != "zh":
        return ""
    return f'''<div class="wechat-contact-card">
          <div class="wechat-contact-qr">
            <picture><source srcset="{site_root}assets/images/wechat-qr.webp" type="image/webp"><img src="{site_root}assets/images/wechat-qr.jpg" alt="{esc_attr(mc('wechat_title', lang_code))}" width="640" height="816" loading="lazy" decoding="async"></picture>
          </div>
          <div class="wechat-contact-info">
            <span class="wechat-badge">{esc_text(mc("wechat_badge", lang_code))}</span>
            <strong>{esc_text(mc("wechat_title", lang_code))}</strong>
            <p>{esc_text(mc("wechat_sub", lang_code))}</p>
          </div>
        </div>'''

def zh_wechat_panel_html(site_root, heading="微信扫一扫 · 博远源头工厂直连报价", sub="无需填表，打开微信扫一扫（手机端长按识别二维码），直接联系惠州工厂工程师选型报价。"):
    return f'''<div class="wechat-panel-card">
          <span class="wechat-badge">微信扫码直连 · 惠州源头工厂</span>
          <h3 class="h3" style="margin-top:4px;color:var(--navy);">{esc_text(heading)}</h3>
          <p class="text-xs muted" style="margin-top:8px;line-height:1.6;">{esc_text(sub)}</p>
          <div class="wechat-panel-qr">
            <picture><source srcset="{site_root}assets/images/wechat-qr.webp" type="image/webp"><img src="{site_root}assets/images/wechat-qr.jpg" alt="微信扫码联系博远模温机源头工厂" width="640" height="816" loading="lazy" decoding="async"></picture>
          </div>
          <ul class="wechat-panel-steps">
            <li>1. 打开微信扫一扫（手机可长按保存/识别二维码）</li>
            <li>2. 发送您的工艺温度、注塑机吨位或所需机型</li>
            <li>3. 工程师免费为您核算选型、发工厂直供价并支持视频验厂</li>
          </ul>
          <div class="wechat-panel-tel">工厂服务热线：<a href="tel:+8615818313531">158-1831-3531</a></div>
        </div>'''

def zh_wechat_quote_modal_html(site_root):
    return f'''  <div id="quoteModal" class="modal-backdrop" role="dialog" aria-modal="true" aria-labelledby="quoteModalTitle">
    <div class="modal-dialog" style="max-width:440px;text-align:center;">
      <button type="button" class="modal-close" aria-label="关闭">×</button>
      <div id="quoteModalBody">
        <span class="wechat-badge">博远惠州源头工厂 · 微信直连</span>
        <h3 id="quoteModalTitle" class="h3" style="margin-top:6px;">微信扫码获取出厂报价与选型</h3>
        <p class="text-xs muted" style="margin:6px 0 8px;"><strong id="modalProductName" style="color:var(--navy);"></strong></p>
        <p class="text-xs muted" style="line-height:1.6;">打开微信扫一扫（手机端长按识别二维码），直接联系惠州源头工厂工程师获取实时出厂价、技术参数与车间视频验厂。</p>
        <div class="wechat-panel-qr" style="width:210px;margin:14px auto;">
          <picture><source srcset="{site_root}assets/images/wechat-qr.webp" type="image/webp"><img src="{site_root}assets/images/wechat-qr.jpg" alt="微信扫码联系博远模温机源头工厂" width="640" height="816" decoding="async"></picture>
        </div>
        <div class="wechat-panel-tel">工厂服务热线：<a href="tel:+8615818313531">158-1831-3531</a></div>
      </div>
    </div>
  </div>'''

WA_NUMBER = "8613527924231"
WA_DISPLAY = "+86 135 2792 4231"
WA_URL = "https://wa.me/8613527924231?s=p"
LINE_URL = "https://line.me/ti/p/ZYuceMzYcw"
LINE_ID = "ZYuceMzYcw"
ZALO_URL = "https://zaloapp.com/qr/p/1nq85luob3xya?src=qr"
ZALO_NAME = "Lý Ngọc Linh"
ZALO_ID = "1nq85luob3xya"
FB_URL = "https://www.facebook.com/share/1Px76ThkbB/?mibextid=wwXIfr"
SITE_EMAIL = "lyl312849@gmail.com"

def intl_social_showcase_html(site_root, lang_code):
    if lang_code == "zh":
        return ""
    fb_svg = '<svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M22 12a10 10 0 1 0-11.6 9.9v-7H7.9V12h2.5V9.8c0-2.5 1.5-3.9 3.8-3.9 1.1 0 2.2.2 2.2.2v2.5h-1.3c-1.2 0-1.6.8-1.6 1.6V12h2.8l-.4 2.9h-2.4v7A10 10 0 0 0 22 12Z"/></svg>'
    wa_card_msg = tr("Hi, I would like to talk to a BoYuan engineer about equipment sizing and pricing.", lang_code)
    return f'''<div class="intl-social-showcase">
          <span class="kicker" style="font-size:0.7rem;">{esc_text(mc("social_kicker", lang_code))}</span>
          <h3 class="h3" style="margin-top:4px;font-size:1.02rem;">{esc_text(mc("social_h3", lang_code))}</h3>
          <div class="intl-social-grid">
            <div class="intl-qr-card intl-qr-card--wa">
              <div class="intl-qr-card-img qr-zoom-wrap" tabindex="0" role="button" data-qr-zoom="whatsapp" aria-label="Zoom WhatsApp QR Code">
                <picture><source srcset="{site_root}assets/images/whatsapp-qr.webp" type="image/webp"><img src="{site_root}assets/images/whatsapp-qr.jpg" alt="BoYuan WhatsApp QR Code" width="640" height="640" loading="lazy" decoding="async"></picture>
                <div class="qr-hover-pop" aria-hidden="true">
                  <picture><source srcset="{site_root}assets/images/whatsapp-qr.webp" type="image/webp"><img src="{site_root}assets/images/whatsapp-qr.jpg" alt="BoYuan WhatsApp QR Code" width="640" height="640" loading="lazy" decoding="async"></picture>
                  <div class="qr-hover-pop-title">{esc_text(mc("wa_scan", lang_code))}</div>
                  <div class="qr-hover-pop-sub"><span data-wa-display>{WA_DISPLAY}</span></div>
                </div>
              </div>
              <div class="intl-qr-card--wa-body">
                <span class="intl-qr-card-badge intl-qr-card-badge--wa">WhatsApp QR</span>
                <div class="intl-qr-card-meta">
                  <strong>{esc_text(mc("wa_scan", lang_code))}</strong>
                  <span class="mono"><span data-wa-display>{WA_DISPLAY}</span></span>
                </div>
                <a data-wa-msg="{esc_attr(wa_card_msg)}" href="{WA_URL}" target="_blank" rel="noopener noreferrer" class="btn btn-wa btn-sm">{esc_text(mc("wa_btn", lang_code))}</a>
              </div>
            </div>
            <div class="intl-qr-card">
              <span class="intl-qr-card-badge intl-qr-card-badge--line">LINE QR</span>
              <div class="intl-qr-card-img qr-zoom-wrap" tabindex="0" role="button" data-qr-zoom="line" aria-label="Zoom LINE QR Code">
                <picture><source srcset="{site_root}assets/images/line-qr.webp" type="image/webp"><img src="{site_root}assets/images/line-qr.jpg" alt="BoYuan LINE QR Code" width="640" height="640" loading="lazy" decoding="async"></picture>
                <div class="qr-hover-pop" aria-hidden="true">
                  <picture><source srcset="{site_root}assets/images/line-qr.webp" type="image/webp"><img src="{site_root}assets/images/line-qr.jpg" alt="BoYuan LINE QR Code" width="640" height="640" loading="lazy" decoding="async"></picture>
                  <div class="qr-hover-pop-title">{esc_text(mc("line_scan", lang_code))}</div>
                  <div class="qr-hover-pop-sub">ID: <span data-line-id>{LINE_ID}</span></div>
                </div>
              </div>
              <div class="intl-qr-card-meta">
                <strong>{esc_text(mc("line_scan", lang_code))}</strong>
                <span class="mono">ID: <span data-line-id>{LINE_ID}</span></span>
              </div>
              <button type="button" data-qr-zoom="line" class="btn btn-line btn-sm btn-block">{esc_text(mc("line_btn", lang_code))}</button>
            </div>
            <div class="intl-qr-card">
              <span class="intl-qr-card-badge intl-qr-card-badge--zalo">Zalo QR</span>
              <div class="intl-qr-card-img qr-zoom-wrap" tabindex="0" role="button" data-qr-zoom="zalo" aria-label="Zoom Zalo QR Code">
                <picture><source srcset="{site_root}assets/images/zalo-qr.webp?v=2" type="image/webp"><img src="{site_root}assets/images/zalo-qr.jpg?v=2" alt="BoYuan Zalo QR Code - {ZALO_NAME}" width="640" height="640" loading="lazy" decoding="async"></picture>
                <div class="qr-hover-pop" aria-hidden="true">
                  <picture><source srcset="{site_root}assets/images/zalo-qr.webp?v=2" type="image/webp"><img src="{site_root}assets/images/zalo-qr.jpg?v=2" alt="BoYuan Zalo QR Code - {ZALO_NAME}" width="640" height="640" loading="lazy" decoding="async"></picture>
                  <div class="qr-hover-pop-title">Zalo · <span data-zalo-name>{ZALO_NAME}</span></div>
                  <div class="qr-hover-pop-sub">ID: <span data-zalo-id>{ZALO_ID}</span></div>
                </div>
              </div>
              <div class="intl-qr-card-meta">
                <strong><span data-zalo-name>{ZALO_NAME}</span></strong>
                <span class="mono">{esc_text(mc("zalo_id_label", lang_code))}: <span data-zalo-id>{ZALO_ID}</span></span>
              </div>
              <button type="button" data-qr-zoom="zalo" class="btn btn-zalo btn-sm btn-block">{esc_text(mc("zalo_btn", lang_code))}</button>
            </div>
          </div>
          <div class="intl-fb-strip">
            <div class="intl-fb-strip-label">{fb_svg}<span>{esc_text(mc("fb_label", lang_code))}</span></div>
            <a data-fb-link href="{FB_URL}" target="_blank" rel="noopener noreferrer" class="btn btn-fb btn-sm">{esc_text(mc("fb_btn", lang_code))} →</a>
          </div>
        </div>'''

def intl_modal_social_html(site_root, lang_code):
    if lang_code == "zh":
        return ""
    return f'''<div class="modal-social-row">
          <a id="modalWaLink" href="{WA_URL}" target="_blank" rel="noopener noreferrer" class="btn btn-wa btn-sm">WhatsApp</a>
          <a data-fb-link href="{FB_URL}" target="_blank" rel="noopener noreferrer" class="btn btn-fb btn-sm">Facebook</a>
        </div>
        <div class="modal-qr-strip">
          <button type="button" data-qr-zoom="whatsapp" class="modal-qr-mini modal-qr-mini--wa qr-zoom-wrap" aria-label="Zoom WhatsApp QR Code">
            <picture><source srcset="{site_root}assets/images/whatsapp-qr.webp" type="image/webp"><img src="{site_root}assets/images/whatsapp-qr.jpg" alt="WhatsApp QR" width="640" height="640" loading="lazy" decoding="async"></picture>
            <div class="modal-qr-mini-txt"><strong>WhatsApp QR · {esc_text(mc("wa_scan", lang_code))}</strong><span><span data-wa-display>{WA_DISPLAY}</span></span></div>
            <div class="qr-hover-pop" aria-hidden="true">
              <picture><source srcset="{site_root}assets/images/whatsapp-qr.webp" type="image/webp"><img src="{site_root}assets/images/whatsapp-qr.jpg" alt="BoYuan WhatsApp QR Code" width="640" height="640" loading="lazy" decoding="async"></picture>
              <div class="qr-hover-pop-title">{esc_text(mc("wa_scan", lang_code))}</div>
              <div class="qr-hover-pop-sub"><span data-wa-display>{WA_DISPLAY}</span></div>
            </div>
          </button>
          <button type="button" data-qr-zoom="line" class="modal-qr-mini qr-zoom-wrap" aria-label="Zoom LINE QR Code">
            <picture><source srcset="{site_root}assets/images/line-qr.webp" type="image/webp"><img src="{site_root}assets/images/line-qr.jpg" alt="LINE QR" width="640" height="640" loading="lazy" decoding="async"></picture>
            <div class="modal-qr-mini-txt"><strong>LINE QR</strong><span>ID: <span data-line-id>{LINE_ID}</span></span></div>
            <div class="qr-hover-pop" aria-hidden="true">
              <picture><source srcset="{site_root}assets/images/line-qr.webp" type="image/webp"><img src="{site_root}assets/images/line-qr.jpg" alt="BoYuan LINE QR Code" width="640" height="640" loading="lazy" decoding="async"></picture>
              <div class="qr-hover-pop-title">{esc_text(mc("line_scan", lang_code))}</div>
              <div class="qr-hover-pop-sub">ID: <span data-line-id>{LINE_ID}</span></div>
            </div>
          </button>
          <button type="button" data-qr-zoom="zalo" class="modal-qr-mini qr-zoom-wrap" aria-label="Zoom Zalo QR Code">
            <picture><source srcset="{site_root}assets/images/zalo-qr.webp?v=2" type="image/webp"><img src="{site_root}assets/images/zalo-qr.jpg?v=2" alt="Zalo QR" width="640" height="640" loading="lazy" decoding="async"></picture>
            <div class="modal-qr-mini-txt"><strong>Zalo · <span data-zalo-name>{ZALO_NAME}</span></strong><span>ID: <span data-zalo-id>{ZALO_ID}</span></span></div>
            <div class="qr-hover-pop" aria-hidden="true">
              <picture><source srcset="{site_root}assets/images/zalo-qr.webp?v=2" type="image/webp"><img src="{site_root}assets/images/zalo-qr.jpg?v=2" alt="BoYuan Zalo QR Code - {ZALO_NAME}" width="640" height="640" loading="lazy" decoding="async"></picture>
              <div class="qr-hover-pop-title">Zalo · <span data-zalo-name>{ZALO_NAME}</span></div>
              <div class="qr-hover-pop-sub">ID: <span data-zalo-id>{ZALO_ID}</span></div>
            </div>
          </button>
        </div>'''

def pc_float_dock_html(site_root, lang_code, wa_msg, is_lp=False):
    wa_svg = '<svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm5.3 14.1c-.2.6-1.3 1.2-1.8 1.2-.5.1-1 .2-3.3-.7-2.8-1.1-4.5-3.9-4.7-4.1-.1-.2-1.1-1.5-1.1-2.9s.7-2 1-2.3c.2-.3.5-.3.7-.3h.5c.2 0 .4 0 .6.5l.8 2c.1.2.1.4 0 .5l-.4.6-.4.4c-.1.1-.3.3-.1.6.2.3.8 1.3 1.7 2.1 1.2 1 2.1 1.3 2.4 1.5.3.1.5.1.6-.1l.9-1c.2-.3.4-.2.7-.1l1.9.9c.3.1.5.2.5.3.1.2.1.7-.1 1.3Z"/></svg>'
    line_svg = '<svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M19.4 10.6C19.4 6.9 15.8 4 11.4 4S3.4 6.9 3.4 10.6c0 3.3 2.9 6 6.8 6.5.3.1.6.2.7.5.1.2 0 .6 0 .8l-.1.7c0 .2-.2.8.7.4 1-.4 5.2-3 7.1-5.2 1.3-1.4 1.8-2.6 1.8-3.7Z"/></svg>'
    zalo_svg = '<svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2C6.5 2 2 6.1 2 11.2c0 2.9 1.5 5.5 3.8 7.2L4.9 22l3.8-1.6c1 .3 2.1.5 3.3.5 5.5 0 10-4.1 10-9.2S17.5 2 12 2Zm-3.6 7.5h4.3v1.1l-2.7 3.3h2.8V15H8.3v-1.1l2.7-3.3H8.4V9.5Zm7.2 5.5c-1.5 0-2.6-1-2.6-2.6s1.1-2.6 2.6-2.6 2.6 1 2.6 2.6-1.1 2.6-2.6 2.6Z"/></svg>'
    fb_svg = '<svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M22 12a10 10 0 1 0-11.6 9.9v-7H7.9V12h2.5V9.8c0-2.5 1.5-3.9 3.8-3.9 1.1 0 2.2.2 2.2.2v2.5h-1.3c-1.2 0-1.6.8-1.6 1.6V12h2.8l-.4 2.9h-2.4v7A10 10 0 0 0 22 12Z"/></svg>'

    if lang_code != "zh":
        return f'''  <aside class="intl-float-dock" aria-label="Direct Instant Messaging & Facebook">
    <div class="intl-float-item">
      <a data-wa-msg="{esc_attr(wa_msg)}" href="{WA_URL}" target="_blank" rel="noopener noreferrer" class="intl-float-btn intl-float-btn--wa" aria-label="Chat on WhatsApp or Hover for QR">{wa_svg}<span>WhatsApp</span></a>
      <div class="intl-qr-pop" role="region" aria-label="WhatsApp QR Code">
        <picture><source srcset="{site_root}assets/images/whatsapp-qr.webp" type="image/webp"><img src="{site_root}assets/images/whatsapp-qr.jpg" alt="BoYuan WhatsApp QR Code" width="640" height="640" loading="lazy" decoding="async"></picture>
        <div class="intl-qr-pop-title">{esc_text(mc("wa_scan", lang_code))}</div>
        <div class="intl-qr-pop-sub"><span data-wa-display>{WA_DISPLAY}</span></div>
      </div>
    </div>
    <div class="intl-float-item">
      <button type="button" data-qr-zoom="line" class="intl-float-btn intl-float-btn--line" aria-label="Hover or Click to Zoom LINE QR">{line_svg}<span>LINE QR</span></button>
      <div class="intl-qr-pop" role="region" aria-label="LINE QR Code">
        <picture><source srcset="{site_root}assets/images/line-qr.webp" type="image/webp"><img src="{site_root}assets/images/line-qr.jpg" alt="BoYuan LINE QR Code" width="640" height="640" loading="lazy" decoding="async"></picture>
        <div class="intl-qr-pop-title">{esc_text(mc("line_scan", lang_code))}</div>
        <div class="intl-qr-pop-sub">ID: <span data-line-id>{LINE_ID}</span></div>
      </div>
    </div>
    <div class="intl-float-item">
      <button type="button" data-qr-zoom="zalo" class="intl-float-btn intl-float-btn--zalo" aria-label="Hover or Click to Zoom Zalo QR">{zalo_svg}<span>Zalo QR</span></button>
      <div class="intl-qr-pop" role="region" aria-label="Zalo QR Code">
        <picture><source srcset="{site_root}assets/images/zalo-qr.webp?v=2" type="image/webp"><img src="{site_root}assets/images/zalo-qr.jpg?v=2" alt="BoYuan Zalo QR Code - {ZALO_NAME}" width="640" height="640" loading="lazy" decoding="async"></picture>
        <div class="intl-qr-pop-title">Zalo · <span data-zalo-name>{ZALO_NAME}</span></div>
        <div class="intl-qr-pop-sub">ID: <span data-zalo-id>{ZALO_ID}</span></div>
      </div>
    </div>
    <div class="intl-float-item">
      <a data-fb-link href="{FB_URL}" target="_blank" rel="noopener noreferrer" class="intl-float-btn intl-float-btn--fb" aria-label="Visit Official Facebook Page">{fb_svg}<span>Facebook</span></a>
    </div>
  </aside>'''

    wechat_svg = '<svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M8.7 4C4.9 4 2 6.6 2 9.8c0 1.8 1 3.5 2.6 4.6l-.7 2.2 2.4-1.2c.8.2 1.6.4 2.4.4.3 0 .6 0 .9-.1-.2-.6-.3-1.2-.3-1.9 0-3.2 2.9-5.8 6.6-5.8.3 0 .6 0 .9.1C16.1 5.7 12.7 4 8.7 4Zm-2.2 4.7a1 1 0 1 1 0-2 1 1 0 0 1 0 2Zm4.4 0a1 1 0 1 1 0-2 1 1 0 0 1 0 2Zm5 1.1c-3.1 0-5.7 2.1-5.7 4.8s2.6 4.8 5.7 4.8c.7 0 1.4-.1 2-.3l2 1-.6-1.9c1.3-.9 2.2-2.2 2.2-3.6 0-2.7-2.5-4.8-5.6-4.8Zm-1.9 3.9a.85.85 0 1 1 0-1.7.85.85 0 0 1 0 1.7Zm3.8 0a.85.85 0 1 1 0-1.7.85.85 0 0 1 0 1.7Z"/></svg>'
    return f'''  <aside class="pc-float-qr-card" aria-label="微信扫码联系博远源头工厂">
    <div class="pc-float-qr-head">{wechat_svg}<span>微信扫码咨询</span></div>
    <div class="pc-float-qr-body">
      <button type="button" class="pc-float-qr-imgbtn" data-quote="微信扫码获取博远出厂报价" aria-label="点击放大微信二维码">
        <picture><source srcset="{site_root}assets/images/wechat-qr.webp" type="image/webp"><img src="{site_root}assets/images/wechat-qr.jpg" alt="微信扫码 · 博远模温机源头工厂" width="640" height="816" decoding="async"></picture>
      </button>
      <div class="pc-float-qr-label">博远源头工厂</div>
      <a href="tel:+8615818313531" class="pc-float-qr-phone">158-1831-3531</a>
    </div>
  </aside>'''

BROCHURE_CAT = json.load(open(os.path.join(SCRATCH, "brochure_catalog_i18n.json"), encoding="utf-8"))

def render_boyuan_brochure_aux_section(site_root, lang_code, section_cls="section"):
    meta = BROCHURE_CAT["section_meta"].get(lang_code, BROCHURE_CAT["section_meta"]["en"])
    cards_html = []
    for item in BROCHURE_CAT["aux_cards"]:
        loc = item["zh"] if lang_code == "zh" else (item["ko"] if lang_code == "ko" and "ko" in item else item["en"])
        cards_html.append(f'''          <article class="submodel-card">
            <div class="submodel-stage">
              {picture_html(site_root, item["img"], loc["title"])}
            </div>
            <div class="submodel-body">
              <div class="product-code">{esc_text(item["code"])}</div>
              <h3>{esc_text(loc["title"])}</h3>
              <p>{esc_text(loc["desc"])}</p>
              <div class="submodel-meta">
                <span class="submodel-chip">{esc_text(loc["m1"])}</span>
                <span class="submodel-chip">{esc_text(loc["m2"])}</span>
              </div>
              <div class="submodel-foot">
                <button type="button" data-quote="{esc_attr(loc['title'] + ' (' + item['code'] + ')')}" class="text-link" style="background:none;border:0;padding:0;cursor:pointer;">{esc_text(meta["cta"])}</button>
              </div>
            </div>
          </article>''')
    sec = Node("section", [("id", "boyuan-auxiliary-lineup"), ("class", section_cls)])
    sec.raw_html = f'''
      <div class="container">
        <div class="section-head">
          <div>
            <span class="kicker">{esc_text(meta["kicker"])}</span>
            <h2 class="h2">{esc_text(meta["h2"])}</h2>
            <p class="muted" style="margin-top:8px;max-width:820px;">{esc_text(meta["sub"])}</p>
          </div>
        </div>
        <div class="submodel-grid submodel-grid--4">
{chr(10).join(cards_html)}
        </div>
      </div>
    '''
    return sec

def build_brochure_flagship_table_html(page, lang_code):
    is_zh = (lang_code == "zh")
    if page == "products/mold-temperature-controller.html":
        return (
            '''<thead><tr><th>参数项 / 型号</th><th>BY-6KW-W</th><th>BY-9KW-W</th><th>BY-12KW-W</th><th>BY-6KW-O</th><th>BY-9KW-O</th><th>BY-12KW-O</th></tr></thead>
            <tbody>
              <tr><td>传热媒体</td><td>水</td><td>水</td><td>水</td><td>导热油</td><td>导热油</td><td>导热油</td></tr>
              <tr><td>最高温度（支持非标定制 48kW/350℃）</td><td>120℃</td><td>120℃</td><td>120℃</td><td>180℃</td><td>180℃</td><td>180℃</td></tr>
              <tr><td>发热功率 (kW)</td><td>6 kW</td><td>9 kW</td><td>12 kW</td><td>6 kW</td><td>9 kW</td><td>12 kW</td></tr>
              <tr><td>泵浦功率 (kW)</td><td>0.37 kW</td><td>0.37 kW</td><td>0.75 kW</td><td>0.37 kW</td><td>0.37 kW</td><td>0.75 kW</td></tr>
              <tr><td>最大流量 / 扬程</td><td>42 L/min · 28m</td><td>42 L/min · 28m</td><td>56 L/min · 38m</td><td>42 L/min · 28m</td><td>42 L/min · 28m</td><td>56 L/min · 38m</td></tr>
              <tr><td>模具接口 / 口径</td><td>两进两出 · 3/8"×4</td><td>四进四出 · 3/8"×8</td><td>四进四出 · 3/8"×8</td><td>两进两出 · 3/8"×4</td><td>四进四出 · 3/8"×8</td><td>四进四出 · 3/8"×8</td></tr>
              <tr><td>外形尺寸 H×W×D (cm)</td><td>67×30×66</td><td>67×30×66</td><td>67×30×66</td><td>67×30×66</td><td>67×30×66</td><td>67×30×66</td></tr>
              <tr><td>净重 (kg)</td><td>50 kg</td><td>54 kg</td><td>58 kg</td><td>48 kg</td><td>50 kg</td><td>60 kg</td></tr>
              <tr><td>双温模温机（双泵双回路）</td><td colspan="6">可选双机一体机 6×2 / 9×2 / 12×2 kW（水式 120℃ / 油式 180℃，尺寸 90×40×98 cm，节省 50% 占地）</td></tr>
            </tbody>'''
            if is_zh else
            '''<thead><tr><th>Parameter / Model</th><th>BY-6KW-W</th><th>BY-9KW-W</th><th>BY-12KW-W</th><th>BY-6KW-O</th><th>BY-9KW-O</th><th>BY-12KW-O</th></tr></thead>
            <tbody>
              <tr><td>Heat Transfer Medium</td><td>Water</td><td>Water</td><td>Water</td><td>Thermal Oil</td><td>Thermal Oil</td><td>Thermal Oil</td></tr>
              <tr><td>Max Temp (Custom up to 48kW / 350°C)</td><td>120°C</td><td>120°C</td><td>120°C</td><td>180°C</td><td>180°C</td><td>180°C</td></tr>
              <tr><td>Heating Power (kW)</td><td>6 kW</td><td>9 kW</td><td>12 kW</td><td>6 kW</td><td>9 kW</td><td>12 kW</td></tr>
              <tr><td>Pump Power (kW)</td><td>0.37 kW</td><td>0.37 kW</td><td>0.75 kW</td><td>0.37 kW</td><td>0.37 kW</td><td>0.75 kW</td></tr>
              <tr><td>Max Flow / Pump Head</td><td>42 L/min · 28m</td><td>42 L/min · 28m</td><td>56 L/min · 38m</td><td>42 L/min · 28m</td><td>42 L/min · 28m</td><td>56 L/min · 38m</td></tr>
              <tr><td>Mold Connections</td><td>2-in/2-out · 3/8"×4</td><td>4-in/4-out · 3/8"×8</td><td>4-in/4-out · 3/8"×8</td><td>2-in/2-out · 3/8"×4</td><td>4-in/4-out · 3/8"×8</td><td>4-in/4-out · 3/8"×8</td></tr>
              <tr><td>Dimensions H×W×D (cm)</td><td>67×30×66</td><td>67×30×66</td><td>67×30×66</td><td>67×30×66</td><td>67×30×66</td><td>67×30×66</td></tr>
              <tr><td>Net Weight (kg)</td><td>50 kg</td><td>54 kg</td><td>58 kg</td><td>48 kg</td><td>50 kg</td><td>60 kg</td></tr>
              <tr><td>Dual-Zone MTC Series</td><td colspan="6">Available in 6×2 / 9×2 / 12×2 kW independent dual-pump circuits (Water 120°C / Oil 180°C, 90×40×98 cm, 50% footprint saving)</td></tr>
            </tbody>'''
        )
    if page == "products/industrial-chiller.html":
        return (
            '''<thead><tr><th>参数项 / 型号（全系 1HP–280HP）</th><th>3HP 风冷</th><th>5HP 风冷</th><th>10HP 风冷</th><th>20HP 风冷</th><th>30HP 风冷</th><th>60HP 螺杆</th></tr></thead>
            <tbody>
              <tr><td>制冷量 (kW / Kcal/h)</td><td>8.4 kW / 7,500</td><td>14 kW / 12,500</td><td>28 kW / 25,000</td><td>56 kW / 50,000</td><td>84 kW / 75,000</td><td>180–198 kW / 150,000</td></tr>
              <tr><td>压缩机类型 / 功率</td><td>涡旋式 · 2.25 kW</td><td>涡旋式 · 3.75 kW</td><td>涡旋式 · 7.5 kW</td><td>涡旋式 · 15 kW</td><td>涡旋式 · 22.5 kW</td><td>汉钟/复盛螺杆 · 45 kW</td></tr>
              <tr><td>水箱容量 / 进出水管径</td><td>50 L · DN25</td><td>60 L · DN25</td><td>140 L · DN40</td><td>350 L · DN65</td><td>450 L · DN65</td><td>壳管式 · DN80</td></tr>
              <tr><td>水泵流量 / 扬程</td><td>100 L/min · 16m</td><td>100 L/min · 16m</td><td>300 L/min · 22m</td><td>460 L/min · 22m</td><td>750 L/min · 22m</td><td>37.8 m³/h</td></tr>
              <tr><td>外形尺寸 L×W×H (cm)</td><td>115×60×110</td><td>130×60×130</td><td>150×75×150</td><td>190×110×180</td><td>240×95×198</td><td>275×100×135</td></tr>
              <tr><td>机组净重 (kg)</td><td>120 kg</td><td>140 kg</td><td>350 kg</td><td>830 kg</td><td>1,200 kg</td><td>1,200–2,400 kg</td></tr>
              <tr><td>更多博远冷水机系列</td><td colspan="6">风冷/水冷箱式 1HP–60HP · 汉钟/复盛水冷/风冷螺杆机 40HP–280HP（最高 924 kW）· 激光冷水机 0.6HP–2HP（R410a）</td></tr>
            </tbody>'''
            if is_zh else
            '''<thead><tr><th>Parameter / Model (Full 1–280HP)</th><th>3HP Air</th><th>5HP Air</th><th>10HP Air</th><th>20HP Air</th><th>30HP Air</th><th>60HP Screw</th></tr></thead>
            <tbody>
              <tr><td>Cooling Capacity (kW / Kcal/h)</td><td>8.4 kW / 7,500</td><td>14 kW / 12,500</td><td>28 kW / 25,000</td><td>56 kW / 50,000</td><td>84 kW / 75,000</td><td>180–198 kW / 150,000</td></tr>
              <tr><td>Compressor Type / Power</td><td>Scroll · 2.25 kW</td><td>Scroll · 3.75 kW</td><td>Scroll · 7.5 kW</td><td>Scroll · 15 kW</td><td>Scroll · 22.5 kW</td><td>Hanbell/Fusheng · 45 kW</td></tr>
              <tr><td>Tank Volume / Pipe Port</td><td>50 L · DN25</td><td>60 L · DN25</td><td>140 L · DN40</td><td>350 L · DN65</td><td>450 L · DN65</td><td>Shell &amp; Tube · DN80</td></tr>
              <tr><td>Pump Flow / Head</td><td>100 L/min · 16m</td><td>100 L/min · 16m</td><td>300 L/min · 22m</td><td>460 L/min · 22m</td><td>750 L/min · 22m</td><td>37.8 m³/h</td></tr>
              <tr><td>Dimensions L×W×H (cm)</td><td>115×60×110</td><td>130×60×130</td><td>150×75×150</td><td>190×110×180</td><td>240×95×198</td><td>275×100×135</td></tr>
              <tr><td>Net Weight (kg)</td><td>120 kg</td><td>140 kg</td><td>350 kg</td><td>830 kg</td><td>1,200 kg</td><td>1,200–2,400 kg</td></tr>
              <tr><td>Full BoYuan Chiller Range</td><td colspan="6">Air/Water Box 1–60HP · Hanbell/Fusheng Water &amp; Air Screw 40–280HP (up to 924 kW) · Laser Chillers 0.6–2HP (R410a)</td></tr>
            </tbody>'''
        )
    if page == "products/plastic-granulator.html":
        return (
            '''<thead><tr><th>参数项 / 强力型号</th><th>BY-180</th><th>BY-300</th><th>BY-400</th><th>BY-600</th><th>BY-800</th><th>BY-1000</th></tr></thead>
            <tbody>
              <tr><td>电机功率 (kW / HP)</td><td>2.2 kW (3HP)</td><td>5.5 kW (7.5HP)</td><td>7.5 kW (10HP)</td><td>15 kW (20HP)</td><td>30 kW (40HP)</td><td>37 kW (50HP)</td></tr>
              <tr><td>投料口尺寸 (mm)</td><td>180×160</td><td>300×230</td><td>400×250</td><td>610×310</td><td>810×412</td><td>1000×630</td></tr>
              <tr><td>破碎量 (kg/h)</td><td>50–100 kg/h</td><td>220–300 kg/h</td><td>300–400 kg/h</td><td>600–800 kg/h</td><td>800–1000 kg/h</td><td>900–1100 kg/h</td></tr>
              <tr><td>动刀配置 / 定刀</td><td>片刀 6 / 定刀 2</td><td>爪刀 15 / 定刀 2</td><td>爪刀 18 / 定刀 2</td><td>爪刀 27 / 定刀 4</td><td>爪刀 30 / 定刀 4</td><td>片刀 24 / 定刀 4</td></tr>
              <tr><td>机身尺寸 (cm)</td><td>75×55×91</td><td>114×71×94</td><td>115×81×122</td><td>147×106×164</td><td>200×150×210</td><td>235×175×250</td></tr>
              <tr><td>机身净重 (kg)</td><td>120 kg</td><td>320 kg</td><td>380 kg</td><td>680 kg</td><td>1,350 kg</td><td>2,000 kg</td></tr>
              <tr><td>更多机边/静音系列</td><td colspan="6">慢速机边机 BY-MS1HP–5HP（40rpm · SKD-11）· 中速机边机 240A–420A（960rpm · 200–500 kg/h）· 低速静音机 BYLS-2000–5000（65dB）</td></tr>
            </tbody>'''
            if is_zh else
            '''<thead><tr><th>Parameter / Heavy Model</th><th>BY-180</th><th>BY-300</th><th>BY-400</th><th>BY-600</th><th>BY-800</th><th>BY-1000</th></tr></thead>
            <tbody>
              <tr><td>Motor Power (kW / HP)</td><td>2.2 kW (3HP)</td><td>5.5 kW (7.5HP)</td><td>7.5 kW (10HP)</td><td>15 kW (20HP)</td><td>30 kW (40HP)</td><td>37 kW (50HP)</td></tr>
              <tr><td>Feed Opening (mm)</td><td>180×160</td><td>300×230</td><td>400×250</td><td>610×310</td><td>810×412</td><td>1000×630</td></tr>
              <tr><td>Crushing Output (kg/h)</td><td>50–100 kg/h</td><td>220–300 kg/h</td><td>300–400 kg/h</td><td>600–800 kg/h</td><td>800–1000 kg/h</td><td>900–1100 kg/h</td></tr>
              <tr><td>Rotary / Fixed Blades</td><td>6 Flake / 2 Fixed</td><td>15 Claw / 2 Fixed</td><td>18 Claw / 2 Fixed</td><td>27 Claw / 4 Fixed</td><td>30 Claw / 4 Fixed</td><td>24 Flake / 4 Fixed</td></tr>
              <tr><td>Dimensions (cm)</td><td>75×55×91</td><td>114×71×94</td><td>115×81×122</td><td>147×106×164</td><td>200×150×210</td><td>235×175×250</td></tr>
              <tr><td>Net Weight (kg)</td><td>120 kg</td><td>320 kg</td><td>380 kg</td><td>680 kg</td><td>1,350 kg</td><td>2,000 kg</td></tr>
              <tr><td>Beside-Press &amp; Silent Series</td><td colspan="6">Slow-Speed BY-MS1–5HP (40rpm · SKD-11) · Medium-Speed 240A–420A (960rpm · 200–500 kg/h) · Silent BYLS-2000–5000 (65dB)</td></tr>
            </tbody>'''
        )
    return None

def apply_boyuan_branding(html_str, lang_code):
    replacements = [
        ("KronTherm 科隆热工机械有限公司", "博远制冷设备有限公司"),
        ("KronTherm 科隆热工", "博远制冷设备"),
        ("科隆热工机械有限公司", "博远制冷设备有限公司"),
        ("科隆热工", "博远制冷设备"),
        ("KronTherm Machinery Co., Ltd.", "BoYuan Refrigeration Equipment Co., Ltd."),
        ("KRONTHERM Machinery Co., Ltd.", "BoYuan Refrigeration Equipment Co., Ltd."),
        ("KronTherm", "BoYuan"),
        ("KRONTHERM", "BOYUAN"),
        ("sales@krontherm.com", SITE_EMAIL),
        ("sales@boyuan-cooling.com", SITE_EMAIL),
        ("+86 000 0000 0000", WA_DISPLAY if lang_code != "zh" else "+86 158 1831 3531"),
        ("8600000000000", WA_NUMBER if lang_code != "zh" else "8615818313531"),
        ("20,000 m²", "35,000 m²"),
        ("20.000 m²", "35.000 m²"),
        ("20,000 m2", "35,000 m²"),
        ("20.000 m2", "35.000 m²"),
        ("20,000㎡", "35,000㎡"),
        ("20,000 sqm", "35,000 m²"),
        ("20,000 平方米", "35,000 平方米"),
        ("3–200 HP", "1–280 HP"),
        ("3–200HP", "1–280HP"),
        ("3 HP–200 HP", "1 HP–280 HP"),
        ("3 HP – 200 HP", "1 HP – 280 HP"),
        ("3-200 HP", "1-280 HP"),
        ("3HP–200HP", "1HP–280HP"),
        ("8,000+", "15,000+"),
        ("12 assembly lines", "3,600 units in stock & 200 units/day output"),
        ("12 条装配产线", "3,600 台现货库存 · 日产能 200 台"),
        ("No. 108 Industrial Park, Ningbo, Zhejiang, China", "5F, Building 2, No. 9 Kechuang Avenue, Lilin Town, Zhongkai High-tech Zone, Huizhou, Guangdong, China"),
        ("No. 108 Industrial Park", "5F, Building 2, No. 9 Kechuang Avenue, Lilin Town"),
        ("中国浙江省宁波市工业园区 108 号", "广东省惠州市仲恺高新区沥林镇科创大道9号（2号厂房）5楼"),
        ("浙江省宁波市工业园区 108 号", "广东省惠州市仲恺高新区沥林镇科创大道9号（2号厂房）5楼"),
        ("Ningbo, Zhejiang", "Huizhou, Guangdong"),
        ("Ningbo", "Huizhou"),
        ("Ninh Ba", "Huệ Châu"),
        ("Chiết Giang", "Quảng Đông"),
        ("หนิงโป", "ฮุ่ยโจว"),
        ("เจ้อเจียง", "กวางตุ้ง"),
        ("निंगबो", "हुइझोउ"),
        ("झेजियांग", "गुआंग्डोंग"),
        ("نينغبو", "هويتشو"),
        ("تشجيانغ", "غوانغدونغ"),
        ("닝보", "후이저우"),
        ("저장성", "광둥성"),
        ("宁波", "惠州"),
        ("Zhejiang", "Guangdong"),
        ("浙江", "广东"),
    ]
    out = html_str
    for old, new in replacements:
        out = out.replace(old, new)

    if lang_code != "zh":
        m_root = re.search(r'<meta name="kt-root" content="([^"]*)"', out)
        site_root = m_root.group(1) if m_root else "../"
        if 'id="modalWaLink"' in out and 'class="modal-social-row"' not in out:
            out = re.sub(
                r'<a\b[^>]*\bid="modalWaLink"[^>]*>[\s\S]*?</a>',
                intl_modal_social_html(site_root, lang_code),
                out,
                count=1
            )
        if 'id="quoteModal"' not in out and 'class="lp-hero"' not in out:
            fallback_modal = f'''  <div id="quoteModal" class="modal-backdrop" role="dialog" aria-modal="true" aria-labelledby="quoteModalTitle">
    <div class="modal-dialog">
      <button type="button" class="modal-close" aria-label="Close">×</button>
      <div id="quoteModalBody">
        <span class="kicker">{esc_text(tr("Factory Direct Quote", lang_code))}</span>
        <h3 id="quoteModalTitle" class="h3" style="margin-top:6px;">{esc_text(tr("Request Factory Direct Quote", lang_code))}</h3>
        <p class="text-xs muted" style="margin:6px 0 14px;"><strong id="modalProductName" style="color:var(--navy);"></strong></p>
        <form class="lead-form" style="display:grid;gap:10px;">
          <input type="hidden" name="product" value="">
          <div class="field"><input type="text" name="name" required placeholder="{esc_attr(tr('Your Name *', lang_code))}"></div>
          <div class="field"><input type="text" name="whatsapp" required placeholder="{esc_attr(tr('WhatsApp / Phone (with country code) *', lang_code))}"></div>
          <div class="field"><input type="email" name="email" placeholder="{esc_attr(tr('Work Email *', lang_code))}"></div>
          <button type="submit" class="btn btn-primary btn-block">{esc_text(tr("Submit Inquiry for Factory Quote →", lang_code))}</button>
        </form>
        <div class="modal-divider">{esc_text(tr("Or Chat Directly on WhatsApp", lang_code))}</div>
        {intl_modal_social_html(site_root, lang_code)}
      </div>
    </div>
  </div>'''
            out = out.replace("</body>", fallback_modal + "\n</body>", 1)

    if lang_code == "zh":
        m_root = re.search(r'<meta name="kt-root" content="([^"]*)"', out)
        site_root = m_root.group(1) if m_root else "../"

        # 1. Replace any legacy core #quoteModal (with lead-form) with clean WeChat QR modal
        if '<div id="quoteModal"' in out and 'class="lead-form"' in out[out.find('<div id="quoteModal"'):out.find('<div id="quoteModal"') + 2500]:
            out = re.sub(
                r'<div id="quoteModal"[\s\S]*?</form>[\s\S]*?</div>\s*</div>\s*</div>',
                zh_wechat_quote_modal_html(site_root).strip(),
                out,
                count=1
            )

        # 2. Replace any remaining inline <form class="...lead-form...">...</form> with large WeChat QR panel
        out = re.sub(
            r'<form\b[^>]*class="[^"]*\blead-form\b[^"]*"[^>]*>[\s\S]*?</form>',
            zh_wechat_panel_html(site_root),
            out
        )

        # 3. Convert any remaining <a ... data-wa-msg="..." ...>...</a> into a WeChat QR modal trigger button
        def _wa_anchor_to_wechat_btn(match):
            attrs = match.group(1)
            inner = match.group(2)
            id_m = re.search(r'\bid="([^"]+)"', attrs)
            cls_m = re.search(r'\bclass="([^"]+)"', attrs)
            style_m = re.search(r'\bstyle="([^"]+)"', attrs)
            id_part = f' id="{id_m.group(1)}"' if id_m else ""
            cls_val = (cls_m.group(1) if cls_m else "btn btn-wechat btn-sm").replace("btn-wa", "btn-wechat")
            style_part = f' style="{style_m.group(1)}"' if style_m else ""
            if "topbar-wa" in cls_val:
                return '<button type="button" data-quote="微信扫码联系博远工程师" class="topbar-wa" style="background:none;border:0;padding:0;cursor:pointer;font:inherit;">微信扫码联系 · 158-1831-3531</button>'
            clean_txt = re.sub(r"<[^>]+>", "", inner).strip()
            clean_txt = re.sub(r"WhatsApp", "微信扫码", clean_txt, flags=re.I)
            if not clean_txt or clean_txt in ("微信扫码", "微信扫码联系"):
                clean_txt = "微信扫码咨询"
            return f'<button type="button"{id_part} data-quote="微信扫码获取博远出厂报价" class="{cls_val}"{style_part}>{clean_txt}</button>'

        out = re.sub(r'<a\b([^>]*\b(?:data-wa-msg|btn-wa)\b[^>]*)>([\s\S]*?)</a>', _wa_anchor_to_wechat_btn, out)

        # 4. Also convert id="fWaBtn" / id="szWaBtn" / id="resMtcWa" / id="resChWa" anchors if without data-wa-msg
        def _calc_wa_to_wechat(match):
            attrs = match.group(1)
            inner = match.group(2)
            id_m = re.search(r'\bid="([^"]+)"', attrs)
            cls_m = re.search(r'\bclass="([^"]+)"', attrs)
            id_part = f' id="{id_m.group(1)}"' if id_m else ""
            cls_val = (cls_m.group(1) if cls_m else "btn btn-wechat").replace("btn-wa", "btn-wechat")
            clean_txt = re.sub(r"WhatsApp", "微信扫码", re.sub(r"<[^>]+>", "", inner).strip(), flags=re.I)
            if not clean_txt:
                clean_txt = "微信扫码获取此方案报价"
            return f'<button type="button"{id_part} data-quote="微信扫码获取选型报价" class="{cls_val}">{clean_txt}</button>'

        out = re.sub(r'<a\b([^>]*\bid="(?:fWaBtn|szWaBtn|resMtcWa|resChWa)"[^>]*)>([\s\S]*?)</a>', _calc_wa_to_wechat, out)

        # 5. Normalize legacy core .mobile-bar with 2 data-quote buttons into WeChat QR + direct Phone Call
        def _normalize_zh_mobile_bar(match):
            inner = match.group(1)
            if "tel:" in inner:
                return match.group(0)
            return '''<div class="mobile-bar">
    <button type="button" data-quote="微信扫码联系博远工程师" class="btn btn-wechat btn-sm">微信扫码咨询</button>
    <a href="tel:+8615818313531" class="btn btn-primary btn-sm">电话 158-1831-3531</a>
  </div>'''

        out = re.sub(r'<div class="mobile-bar">([\s\S]*?)</div>', _normalize_zh_mobile_bar, out)

        # 6. Deduplicate ANY run of 2+ consecutive sibling <button ... data-quote="..."> buttons into ONE clean button
        btn_pat = r'<button\b[^>]*\bdata-quote="[^"]*"[^>]*>(?:(?!</button>)[\s\S])*</button>'
        run_pat = rf'(?:{btn_pat})(?:\s*(?:{btn_pat}))+'

        def _collapse_zh_dup_buttons(match):
            btns = re.findall(btn_pat, match.group(0), flags=re.I)
            if len(btns) <= 1:
                return match.group(0)

            # Helper to extract attributes & text
            def _info(b):
                id_m = re.search(r'\bid="([^"]+)"', b)
                dq_m = re.search(r'\bdata-quote="([^"]*)"', b)
                cl_m = re.search(r'\bclass="([^"]*)"', b)
                st_m = re.search(r'\bstyle="([^"]*)"', b)
                txt = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', b)).strip()
                return {
                    "id": id_m.group(1) if id_m else "",
                    "dq": dq_m.group(1) if dq_m else "微信扫码获取博远出厂报价",
                    "cls": cl_m.group(1) if cl_m else "btn btn-wechat",
                    "style": st_m.group(1) if st_m else "",
                    "txt": txt,
                }

            infos = [_info(b) for b in btns]
            all_txt = " | ".join(i["txt"] for i in infos)

            # Case 1: Finder / Sizer / Calculator dynamic buttons (preserve JS ID!)
            keep_ids = {"fQuoteBtn", "szQuoteBtn", "resMtcQuote", "resChQuote"}
            for inf in infos:
                if inf["id"] in keep_ids:
                    cls = re.sub(r'\bbtn-primary\b', 'btn-wechat', inf["cls"])
                    if "btn-wechat" not in cls:
                        cls = (cls + " btn-wechat").strip()
                    label = inf["txt"]
                    if "微信" not in label:
                        label = "微信扫码" + label
                    st_attr = f' style="{inf["style"]}"' if inf["style"] else ""
                    return f'<button id="{inf["id"]}" type="button" data-quote="{inf["dq"]}" class="{cls}"{st_attr}>{label}</button>'

            # Case 2: Product detail 3-button row (Quote + WeChat + PDF)
            if "PDF" in all_txt:
                dq = infos[0]["dq"]
                return f'<button type="button" data-quote="{dq}" class="btn btn-wechat btn-lg">微信扫码获取报价与参数表 →</button>'

            # Case 3: Header actions / compact small pair (e.g. 在线咨询 + 获取报价, 视频验厂 + 获取报价)
            if all("btn-sm" in i["cls"] for i in infos) and any(t in all_txt for t in ("在线咨询", "视频验厂", "微信扫码")):
                if "获取工厂直供报价" in all_txt:
                    # Guide callout box pair
                    dq = infos[0]["dq"]
                    return f'<button type="button" data-quote="{dq}" class="btn btn-wechat btn-sm">微信扫码获取报价与选型 →</button>'
                dq = infos[-1]["dq"] if infos[-1]["dq"] else infos[0]["dq"]
                return f'<button type="button" data-quote="{dq}" class="btn btn-wechat btn-sm">微信扫码咨询</button>'

            # Case 4: Factory page (视频验厂 + OEM/代理咨询)
            if "视频验厂" in all_txt and "代理" in all_txt:
                return f'<button type="button" data-quote="{infos[0]["dq"]}" class="btn btn-wechat">微信扫码预约视频验厂 / 代理咨询</button>'

            # Case 5: Homepage Hero (获取厂家报价单 + 工程师在线选型)
            if any("btn-lg" in i["cls"] for i in infos):
                dq = infos[0]["dq"]
                return f'<button type="button" data-quote="{dq}" class="btn btn-wechat btn-lg">微信扫码获取厂家报价与选型 →</button>'

            # Default: keep first button styled cleanly as single WeChat CTA
            first = infos[0]
            cls = re.sub(r'\bbtn-primary\b', 'btn-wechat', first["cls"])
            if "btn-wechat" not in cls:
                cls = (cls + " btn-wechat").strip()
            label = first["txt"].replace("工厂直供美元报价", "工厂直供报价").replace("美元报价", "出厂报价")
            if "微信" not in label:
                label = "微信扫码" + label
            st_attr = f' style="{first["style"]}"' if first["style"] else ""
            return f'<button type="button" data-quote="{first["dq"]}" class="{cls}"{st_attr}>{label}</button>'

        out = re.sub(run_pat, _collapse_zh_dup_buttons, out, flags=re.I)

        # 7. Ensure #quoteModal exists on EVERY zh page so header/dock WeChat QR buttons always open the QR modal
        if 'id="quoteModal"' not in out:
            out = out.replace("</body>", zh_wechat_quote_modal_html(site_root) + "\n</body>", 1)

        # 8. Clean any remaining textual WhatsApp / Messenger / USD price references on zh pages
        zh_text_clean = [
            ("通过 WhatsApp、Messenger、电子邮件", "通过微信扫码或服务热线"),
            ("电话/WhatsApp 号码", "微信号或联系电话"),
            ("WhatsApp / 电话", "微信扫码 / 电话"),
            ("WhatsApp、Messenger 或邮件", "微信扫码或电话"),
            ("WhatsApp 或邮件", "微信或电话"),
            ("WHATSAPP · ", "服务热线 · "),
            ("工厂直供美元报价", "工厂直供报价"),
            ("美元报价", "出厂报价"),
            ("、参考起价", ""),
            ("与参考起价", ""),
        ]
        for old_z, new_z in zh_text_clean:
            out = out.replace(old_z, new_z)
        out = re.sub(r"whatsapp|messenger", "微信", out, flags=re.I)

    # Prefer directory links, preserving the relative base of every language.
    out = re.sub(r'href="((?:\.\./|\./)*(?:[a-z-]+/)*)index\.html(?=["?#])',
                 lambda m: 'href="' + (m[1] or './'), out)
    out = re.sub(r'(<span class="kicker kicker--light">[^<]*)2005', r"\g<1>2006", out)
    # Avoid attributing an unverified temperature to the installed case model.
    out = re.sub(r'(<div class="case-equip">[^<]*MT-12W[^<（(]*)[（(][^<]*180°C[^<]*', r'\1', out)
    if lang_code == "en":
        out = out.replace("6 kW to 72 kW", "6 kW to 48 kW, depending on series")
        out = out.replace("↓ Download 2026 Catalog &amp; Price List (PDF)", "Request Catalog &amp; Price List")
        out = out.replace("⬇ PDF Datasheet", "Request PDF Datasheet")
        out = out.replace("WhatsApp gives the fastest turnaround; company email is also supported.", "Enter a WhatsApp number or company email so we can reply.")
        if 'kt-page" content="lp/' not in out:
            out = LEAD_FORM.sub(english_contact_choice, out)
        out = out.replace("WhatsApp (with country code) *", "WhatsApp (with country code)").replace("WhatsApp Number (with country code) *", "WhatsApp or enter email below").replace("WhatsApp / Phone *", "WhatsApp / Phone").replace("WhatsApp / Phone (with country code) *", "WhatsApp / Phone or email below").replace("Company Email (optional)", "Company Email")
        out = out.replace("our engine applies an industry-calibrated clamping-force heat-load ratio weighted by resin class and connected press count, then adds a 20% engineering margin for hydraulic oil coolers, insulated piping losses, and pump motor heat.", "the estimate uses 2.9 kW per 60 tons of combined clamping force. Throughput mode adds a 25% margin. Confirm resin properties and auxiliary loads with an engineer.")
        out = out.replace("time t (seconds)", "time t (minutes)")
    return pilot_forms(out, lang_code)

# Index products & guides by slug
PRODUCTS_BY_SLUG = {p["slug"]: p for p in B1_MASTER["products"]}
GUIDES_BY_SLUG = {g["slug"]: g for g in B1_MASTER["guides"]}
# Guide 01 has its own core template. Only material article changes affect lastmod.
GUIDE_COUNT = 1 + len(GUIDES_BY_SLUG)
GUIDE_DATES = {f"resources/{g['slug']}.html": g.get("modified") or g["published"]
               for g in GUIDES_BY_SLUG.values() if g.get("published")}
# Apply the existing phone-or-email form only to guides that request it.
for guide in GUIDES_BY_SLUG.values():
    if guide.get("contact_choice"):
        guide_path = f"resources/{guide['slug']}.html"
        for locale in LANGUAGES:
            if locale["code"] != "zh":
                CONTACT_ONLY[(locale["code"], guide_path)] = GUIDE_DATES[guide_path]
if GUIDE_DATES:
    GUIDE_DATES["resources/index.html"] = max(GUIDE_DATES.values())

# Guide 01 metadata for cross-linking
GUIDE_01_META = {
    "slug": "water-vs-oil-mtc-guide",
    "guide_num": "GUIDE 01",
    "category_tag": "MOLD TEMP CONTROL",
    "h1": "Water Type vs. Oil Type Mold Temperature Controller: How to Choose",
    "card_summary": "Compare heat transfer efficiency, operating temperature limits (120°C / 180°C / 350°C), maintenance cost, and ideal resin applications.",
}

VOID_TAGS = {"area","base","br","col","embed","hr","img","input","link","meta","param","source","track","wbr"}
RAW_TAGS = {"script", "style"}

def norm(s):
    return re.sub(r"\s+", " ", s or "").strip()

def preserve_edges(orig, repl):
    lead = re.match(r"^\s*", orig).group(0)
    trail = re.search(r"\s*$", orig).group(0)
    return lead + repl + trail

def esc_attr(v):
    return html_mod.escape(str(v), quote=True)

def esc_text(v):
    return html_mod.escape(str(v), quote=False)

def tr(s, lang_code):
    """Translate an English string into lang_code using Batch 3 + Batch 2 + Batch 1 + base locale maps."""
    if not s or lang_code == "en":
        return s
    k = norm(s)
    if lang_code in B3_TRANS and k in B3_TRANS[lang_code]:
        return B3_TRANS[lang_code][k]
    if lang_code in B2_TRANS and k in B2_TRANS[lang_code]:
        return B2_TRANS[lang_code][k]
    if lang_code in B1_TRANS and k in B1_TRANS[lang_code]:
        return B1_TRANS[lang_code][k]
    if lang_code in BASE_LOCALES and k in BASE_LOCALES[lang_code]["text"]:
        return BASE_LOCALES[lang_code]["text"][k]
    return s

def fmt_price_str(key):
    val = PRICES[key]
    sym = PRICES["symbol"]
    return f"{sym}{val:,}" if isinstance(val, int) else f"{sym}{val:,.2f}"

def canonical_url(lang_code, page):
    prefix = "" if lang_code == ROOT_LANG else f"{lang_code}/"
    if page == "index.html":
        return f"{BASE_URL}/{prefix}"
    if page.endswith("/index.html"):
        return f"{BASE_URL}/{prefix}{page[:-len('index.html')]}"
    return f"{BASE_URL}/{prefix}{page}"

def page_depth(lang_code, page):
    base_d = page.count("/")
    return base_d if lang_code == ROOT_LANG else base_d + 1

def clean_rel_href(site_root, target_lang, page):
    prefix = site_root if target_lang == ROOT_LANG else f"{site_root}{target_lang}/"
    rel = "" if page == "index.html" else (page[:-len("index.html")] if page.endswith("/index.html") else page)
    return (prefix + rel) or "./"

def picture_html(asset_prefix, img_name, alt, extra_attrs="", is_lcp=False):
    w, h = IMG_DIMS.get(img_name, (1200, 896))
    jpg = f"{asset_prefix}assets/images/{img_name}"
    webp = jpg[:-4] + ".webp" if jpg.endswith(".jpg") else jpg
    load_attr = ' fetchpriority="high"' if is_lcp else ' loading="lazy"'
    extra = (" " + extra_attrs.strip()) if extra_attrs.strip() else ""
    if jpg.endswith(".jpg"):
        return (
            f'<picture><source srcset="{esc_attr(webp + IMG_V)}" type="image/webp">'
            f'<img src="{esc_attr(jpg + IMG_V)}" alt="{esc_attr(alt)}" width="{w}" height="{h}" decoding="async"{load_attr}{extra}></picture>'
        )
    return f'<img src="{esc_attr(jpg)}" alt="{esc_attr(alt)}" width="{w}" height="{h}" decoding="async"{load_attr}{extra}>'

def price_block_html(variant, pkey, lang_code):
    if lang_code == "zh":
        return ""
    pi = PRICE_I18N.get(lang_code, PRICE_I18N["en"])
    num_str = fmt_price_str(pkey)
    val_html = (
        f'{esc_text(pi["prefix"])}'
        f'<span class="price-num" dir="ltr" data-price-val="{pkey}">{esc_text(num_str)}</span>'
        f'{esc_text(pi["suffix"])}'
    )
    if variant == "card":
        return (
            f'<div class="product-price-box">'
            f'<div class="product-price-row"><span class="product-price-label">{esc_text(pi["label"])}</span>'
            f'<span class="product-price-val">{val_html}</span></div>'
            f'<div class="product-price-note">{esc_text(pi["note"])}</div></div>'
        )
    if variant == "detail":
        return (
            f'<div class="pd-price-card">'
            f'<div class="pd-price-main"><span class="pd-price-label">{esc_text(pi["label"])}</span>'
            f'<span class="pd-price-val">{val_html}</span></div>'
            f'<div class="pd-price-note">{esc_text(pi["note"])}</div></div>'
        )
    return (
        f'<div class="lp-price-pill">'
        f'<div class="lp-price-row"><span class="lp-price-label">{esc_text(pi["label"])}</span>'
        f'<span class="lp-price-val">{val_html}</span></div>'
        f'<div class="lp-price-note">{esc_text(pi["note"])}</div></div>'
    )

def footer_langs_html(site_root, lang_code, page):
    links = []
    for li in LANGUAGES:
        h = clean_rel_href(site_root, li["code"], page)
        cls = ' class="active" aria-current="page"' if li["code"] == lang_code else ""
        links.append(f'<a href="{esc_attr(h)}" hreflang="{li["hreflang"]}" data-footer-lang="{li["code"]}"{cls}>{esc_text(li["label"])}</a>')
    return '<nav class="footer-langs" aria-label="Language versions">\n        ' + "\n        ".join(links) + '\n      </nav>'

def build_head_html(lang_info, page, title, desc, og_img, og_type, jsonld_obj, lcp_preload_img=None, is_lp=False, image_alt=None):
    lang_code = lang_info["code"]
    depth = page_depth(lang_code, page)
    site_root = "../" * depth
    asset_prefix = site_root
    lines = [
        '  <meta charset="utf-8">',
        '  <meta name="viewport" content="width=device-width, initial-scale=1">',
        '  <meta name="theme-color" content="#081E38">',
        f'  <meta name="kt-root" content="{site_root}">',
        f'  <meta name="kt-page" content="{page}">',
    ]
    if page == "index.html":
        lines.append('  <meta name="google-site-verification" content="fccVFhGfjtQw5V2XIYR3fuqi130REZJwgJzENyDpag4">')
    if is_lp:
        lines.append('  <meta name="robots" content="noindex, nofollow">')
    else:
        lines.append('  <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1">')
    lines.append(f'  <title>{esc_text(title)}</title>')
    if desc:
        lines.append(f'  <meta name="description" content="{esc_attr(desc)}">')
    if not is_lp:
        can_url = canonical_url(lang_code, page)
        lines.append(f'  <link rel="canonical" href="{can_url}">')
        lines.append(f'  <link rel="alternate" hreflang="x-default" href="{canonical_url("en", page)}">')
        for li in LANGUAGES:
            lines.append(f'  <link rel="alternate" hreflang="{li["hreflang"]}" href="{canonical_url(li["code"], page)}">')
    lines.append(f'  <link rel="icon" href="{asset_prefix}favicon.ico?v=2" sizes="any">')
    lines.append(f'  <link rel="icon" href="{asset_prefix}assets/images/logo.png?v=2" type="image/png">')
    lines.append(f'  <link rel="apple-touch-icon" href="{asset_prefix}assets/images/logo.png?v=2">')
    lines.append(f'  <link rel="manifest" href="{asset_prefix}site.webmanifest">')
    lines.append('  <link rel="preconnect" href="https://fonts.googleapis.com">')
    lines.append('  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>')
    lines.append('  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;600;700&display=swap" rel="stylesheet">')
    if lang_info["font"]:
        lines.append(f'  <link href="{lang_info["font"]}" rel="stylesheet">')
    if lcp_preload_img and lcp_preload_img.endswith(".jpg"):
        lines.append(f'  <link rel="preload" as="image" href="{asset_prefix}assets/images/{lcp_preload_img[:-4]}.webp{IMG_V}" type="image/webp" fetchpriority="high">')
    lines.append(f'  <link rel="stylesheet" href="{asset_prefix}assets/css/styles.css?v=20261223">')

    img_w, img_h = IMG_DIMS.get(og_img, (1200, 896))
    abs_img = f"{BASE_URL}/assets/images/{og_img}"
    can_url = canonical_url(lang_code, page)
    lines.extend([
        f'  <meta property="og:type" content="{og_type}">',
        '  <meta property="og:site_name" content="BoYuan">',
        f'  <meta property="og:locale" content="{lang_info["og_locale"]}">',
    ])
    if not is_lp:
        for alt_li in LANGUAGES:
            if alt_li["code"] != lang_code:
                lines.append(f'  <meta property="og:locale:alternate" content="{alt_li["og_locale"]}">')
    lines.extend([
        f'  <meta property="og:title" content="{esc_attr(title)}">',
        f'  <meta property="og:description" content="{esc_attr(desc)}">',
        f'  <meta property="og:url" content="{can_url}">',
        f'  <meta property="og:image" content="{abs_img}">',
        f'  <meta property="og:image:width" content="{img_w}">',
        f'  <meta property="og:image:height" content="{img_h}">',
        f'  <meta property="og:image:alt" content="{esc_attr(image_alt or title)}">',
        '  <meta name="twitter:card" content="summary_large_image">',
        f'  <meta name="twitter:title" content="{esc_attr(title)}">',
        f'  <meta name="twitter:description" content="{esc_attr(desc)}">',
        f'  <meta name="twitter:image" content="{abs_img}">',
        f'  <meta name="twitter:image:alt" content="{esc_attr(image_alt or title)}">',
    ])
    if not is_lp and jsonld_obj:
        jtxt = json.dumps(jsonld_obj, ensure_ascii=False, indent=2)
        lines.append('  <script type="application/ld+json">\n' + jtxt + '\n  </script>')

    if page in GUIDE_DATES and page != "resources/index.html":
        lines.append("""  <style>
    .site-header .brand-tag {display:block;font-size:.76rem;line-height:1.35}
    .article-body {overflow-wrap:anywhere}
    @media(max-width:760px) {
      .site-header .brand-tag {display:none}
      .site-header .header-actions>.btn {white-space:nowrap}
      .site-header .brand-name {letter-spacing:0}
      .article-body .guide-takeaway {padding:14px 16px}
    }
    @media(max-width:360px) {
      .site-header .brand-mark {display:none}
    }
  </style>""")
    return "<head>\n" + "\n".join(lines) + "\n</head>"

def shared_header_html(lang_info, page, active_nav=""):
    lang_code = lang_info["code"]
    depth = page_depth(lang_code, page)
    site_root = "../" * depth
    in_subdir = "/" in page
    lang_rel = "../" if in_subdir else ""
    en_href = clean_rel_href(site_root, "en", page)
    zh_href = clean_rel_href(site_root, "zh", page)
    en_cls = 'lang-switch-btn active" aria-current="page' if lang_code == "en" else "lang-switch-btn"
    zh_cls = 'lang-switch-btn active" aria-current="page' if lang_code == "zh" else "lang-switch-btn"

    tagline = "工业温控与塑机辅机系统" if lang_code == "zh" else (BASE_LOCALES[lang_code]["ui"].get("brandTagline", "THERMAL & AUXILIARY SYSTEMS") if lang_code in BASE_LOCALES else "THERMAL & AUXILIARY SYSTEMS")
    slogan = "ISO 9001:2015 与 CE 认证源头制造商 · 48 小时全球备件速发" if lang_code == "zh" else tr("ISO 9001:2015 & CE Certified Source Manufacturer · 48-Hour Global Spare Parts Dispatch", lang_code)
    wa_nav_msg = "您好，我想咨询 KronTherm 设备的厂家报价与选型。" if lang_code == "zh" else tr("Hi, I would like factory pricing and sizing advice from KronTherm.", lang_code)

    calc_link = f'<a href="{lang_rel}tools/mtc-power-calculator.html">{esc_text(tr("Calculators", lang_code))}</a>' if B2_MASTER else ""
    mkt_link = f'<a href="{lang_rel}markets/mexico-latam.html">{esc_text(tr("Export Markets", lang_code))}</a>' if B2_MASTER else ""

    nav_items = [
        ("products", f"{lang_rel}products/index.html", tr("Products", lang_code)),
        ("applications", f"{lang_rel}applications.html", tr("Applications", lang_code)),
        ("factory", f"{lang_rel}factory.html", tr("Factory & QA", lang_code)),
        ("resources", f"{lang_rel}resources/index.html", tr("Technical Guides", lang_code)),
    ]
    if B2_MASTER:
        nav_items.append(("tools", f"{lang_rel}tools/mtc-power-calculator.html", tr("Calculators", lang_code)))
        nav_items.append(("markets", f"{lang_rel}markets/mexico-latam.html", tr("Export Markets", lang_code)))
    nav_items.append(("contact", f"{lang_rel}contact.html", tr("Contact", lang_code)))

    nav_html = "\n            ".join(
        f'<a href="{href}"{" class=\"active\"" if key == active_nav else ""}>{esc_text(label)}</a>'
        for key, href, label in nav_items
    )
    drawer_html = "\n          ".join(
        f'<a href="{href}">{esc_text(label)}</a>'
        for _, href, label in nav_items
    )
    req_quote = "获取报价" if lang_code == "zh" else tr("Request a Quote", lang_code)

    topbar_contact = (
        '<button type="button" data-quote="微信扫码联系博远工程师" class="topbar-wa" style="background:none;border:0;padding:0;cursor:pointer;font:inherit;">微信扫码联系 · 158-1831-3531</button>'
        if lang_code == "zh" else
        f'<a data-wa-msg="{esc_attr(wa_nav_msg)}" href="{WA_URL}" target="_blank" rel="noopener noreferrer" class="topbar-wa">WhatsApp: <span data-wa-display>{WA_DISPLAY}</span></a>'
    )
    header_cta_html = (
        '<button type="button" data-quote="微信扫码联系博远工程师" class="btn btn-wechat btn-sm">微信扫码咨询</button>'
        if lang_code == "zh" else
        f'''<a data-wa-msg="{esc_attr(wa_nav_msg)}" class="btn btn-wa btn-sm">WhatsApp</a>
          <button type="button" data-quote="{esc_attr(tr('Factory Direct Quote', lang_code))}" class="btn btn-primary btn-sm">{esc_text(req_quote)}</button>'''
    )

    return f'''  <div class="header-wrap">
    <div class="topbar">
      <div class="container topbar-inner">
        <div class="topbar-left">
          <div class="lang-switch" role="group" aria-label="Language switch">
            <a href="{esc_attr(zh_href)}" class="{zh_cls}" data-lang-link="zh" hreflang="zh-CN">中文</a>
            <a href="{esc_attr(en_href)}" class="{en_cls}" data-lang-link="en" hreflang="en">EN</a>
          </div>
          <span class="topbar-slogan">{esc_text(slogan)}</span>
        </div>
        <div class="topbar-links">
          {calc_link}
          {mkt_link}
          <a href="{lang_rel}factory.html">{esc_text(tr("Factory & QA", lang_code))}</a>
          <a href="{lang_rel}resources/index.html">{esc_text(tr("Technical Guides", lang_code))}</a>
          {topbar_contact}
        </div>
      </div>
    </div>

    <header class="site-header">
      <div class="container header-inner">
        <a href="{lang_rel}index.html" class="brand">
          <img src="{site_root}assets/images/logo.png?v=2" alt="BoYuan Logo" class="brand-mark" width="38" height="38" decoding="async">
          <span class="brand-text">
            <span class="brand-name" data-brand-name>BOYUAN</span>
            <span class="brand-tag" data-brand-tagline>{esc_text(tagline)}</span>
          </span>
        </a>
        <nav class="main-nav" aria-label="Primary">
            {nav_html}
        </nav>
        <div class="header-actions">
          {header_cta_html}
          <button id="menuToggle" type="button" class="menu-toggle" aria-expanded="false" aria-label="Toggle Menu">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 7h16M4 12h16M4 17h16"/></svg>
          </button>
        </div>
      </div>
      <div id="mobileDrawer" class="mobile-drawer">
        <nav>
          {drawer_html}
        </nav>
      </div>
    </header>
  </div>'''

def shared_footer_and_modals_html(lang_info, page, extra_scripts=None):
    lang_code = lang_info["code"]
    depth = page_depth(lang_code, page)
    site_root = "../" * depth
    lang_rel = "../" if "/" in page else ""
    wa_float = "您好，我想咨询博远工程师关于设备选型与报价。" if lang_code == "zh" else tr("Hi, I would like to talk to a BoYuan engineer about equipment sizing and pricing.", lang_code)
    ask_eng = "咨询工程师" if lang_code == "zh" else tr("Ask an Engineer", lang_code)
    req_quote = "获取报价" if lang_code == "zh" else tr("Request Quote", lang_code)

    b2_footer_links = ""
    if B2_MASTER:
        b2_footer_links = f'''
      <div class="footer-langs" style="border-top:0;margin-top:8px;padding-top:6px;">
        <span>{esc_text(tr("Free Engineering Sizing Tools", lang_code))}:</span>
        <a href="{lang_rel}tools/mtc-power-calculator.html">{esc_text(tr("MTC kW Power Calculator", lang_code))}</a>
        <a href="{lang_rel}tools/chiller-sizing-calculator.html">{esc_text(tr("Chiller Sizing Calculator", lang_code))}</a>
        <span style="margin-left:8px;">{esc_text(tr("Global Export Markets", lang_code))}:</span>
        <a href="{lang_rel}markets/mexico-latam.html">{esc_text(tr("Mexico & LatAm", lang_code))}</a>
        <a href="{lang_rel}markets/middle-east.html">{esc_text(tr("Middle East & MENA", lang_code))}</a>
        <a href="{lang_rel}markets/southeast-asia.html">{esc_text(tr("Southeast Asia", lang_code))}</a>
        <a href="{lang_rel}markets/india.html">{esc_text(tr("India", lang_code))}</a>
        <a href="{lang_rel}markets/turkey.html">{esc_text(tr("Türkiye", lang_code))}</a>
      </div>'''

    modal_title = "申请厂家直供报价" if lang_code == "zh" else tr("Request Factory Direct Quote", lang_code)
    modal_sub = "我们的应用工程师将在 1 个工作小时内回复您的选型与报价。" if lang_code == "zh" else tr("Our applications engineer will respond within 1 business hour with specs and factory pricing.", lang_code)
    ph_name = "您的姓名 *" if lang_code == "zh" else tr("Your Name *", lang_code)
    ph_email = "企业邮箱 *" if lang_code == "zh" else tr("Work Email *", lang_code)
    ph_wa = "WhatsApp / 电话（含区号）*" if lang_code == "zh" else tr("WhatsApp / Phone (with country code) *", lang_code)
    ph_notes = "请注明设备型号、功率/匹数、当地电压（如 380V 50Hz / 440V 60Hz）及数量..." if lang_code == "zh" else tr("Specify model, kW/HP capacity, local voltage (e.g. 380V 50Hz / 440V 60Hz), and quantity...", lang_code)
    btn_send = "提交询盘获取出厂报价 →" if lang_code == "zh" else tr("Submit Inquiry for Factory Quote →", lang_code)
    btn_wa_fast = "或直接 WhatsApp 联系工程师" if lang_code == "zh" else tr("Or Chat Directly on WhatsApp", lang_code)

    scripts = [f'{site_root}assets/js/site-config.js?v=20261224']
    if lang_code not in ("en", "zh"):
        scripts.append(f'{site_root}assets/js/locales/{lang_code}.js' + ('?v=20261226' if lang_code == 'ko' else ''))
    scripts.extend([f'{site_root}assets/js/i18n.js?v=20261224', f'{site_root}assets/js/main.js?v=20261226'])
    if extra_scripts:
        for es in extra_scripts:
            scripts.append(f'{site_root}{es}')
    script_tags = "\n  ".join(f'<script src="{esc_attr(s)}" defer></script>' for s in scripts)

    if lang_code == "zh":
        mobile_bar_html = '''  <div class="mobile-bar">
    <button type="button" data-quote="微信扫码联系博远工程师" class="btn btn-wechat">微信扫码咨询</button>
    <a href="tel:+8615818313531" class="btn btn-primary">电话 158-1831-3531</a>
  </div>'''
        quote_modal_html = zh_wechat_quote_modal_html(site_root)
        intl_footer_social = ""
    else:
        mobile_bar_html = f'''  <div class="mobile-bar">
    <a data-wa-msg="{esc_attr(wa_float)}" class="btn btn-wa">WhatsApp</a>
    <button type="button" data-quote="{esc_attr(tr('Factory Direct Quote', lang_code))}" class="btn btn-primary">{esc_text(req_quote)}</button>
  </div>'''
        quote_modal_html = f'''  <div id="quoteModal" class="modal-backdrop" role="dialog" aria-modal="true" aria-labelledby="quoteModalTitle">
    <div class="modal-dialog">
      <button type="button" class="modal-close" aria-label="Close">×</button>
      <div id="quoteModalBody">
        <span class="kicker">{esc_text(tr("Factory Direct Quote", lang_code))}</span>
        <h3 id="quoteModalTitle" class="h3" style="margin-top:6px;">{esc_text(modal_title)}</h3>
        <p class="text-xs muted" style="margin:6px 0 14px;"><strong id="modalProductName" style="color:var(--navy);"></strong></p>
        <p class="text-xs muted" style="margin-bottom:14px;">{esc_text(modal_sub)}</p>
        <form class="lead-form" style="display:grid;gap:10px;">
          <input type="hidden" name="product" value="">
          <div class="field"><input type="text" name="name" required placeholder="{esc_attr(ph_name)}"></div>
          <div class="field"><input type="text" name="whatsapp" required placeholder="{esc_attr(ph_wa)}"></div>
          <div class="field"><input type="email" name="email" placeholder="{esc_attr(ph_email)}"></div>
          <div class="field"><textarea name="message" rows="2" placeholder="{esc_attr(ph_notes)}"></textarea></div>
          <button type="submit" class="btn btn-primary btn-block">{esc_text(btn_send)}</button>
        </form>
        <div class="modal-divider">{esc_text(btn_wa_fast)}</div>
        {intl_modal_social_html(site_root, lang_code)}
      </div>
    </div>
  </div>'''
        intl_footer_social = f'''
      <div class="footer-langs" style="border-top:0;margin-top:8px;padding-top:6px;">
        <span>Email: <a data-email-display href="mailto:{SITE_EMAIL}">{SITE_EMAIL}</a></span>
        <button type="button" class="footer-qr-btn" data-qr-zoom="whatsapp">WhatsApp QR (<span data-wa-display>{WA_DISPLAY}</span>)</button>
        <button type="button" class="footer-qr-btn" data-qr-zoom="line">LINE QR (ID: <span data-line-id>{LINE_ID}</span>)</button>
        <button type="button" class="footer-qr-btn" data-qr-zoom="zalo">Zalo QR (<span data-zalo-name>{ZALO_NAME}</span> · ID: <span data-zalo-id>{ZALO_ID}</span>)</button>
        <a data-fb-link href="{FB_URL}" target="_blank" rel="noopener noreferrer">Facebook</a>
      </div>'''

    return f'''  <footer class="site-footer">
    <div class="container">
      <div class="footer-bottom" style="margin-top:0;border-top:0;padding-top:0;">
        <span>© 2026 <span data-brand-name>BOYUAN</span> Refrigeration Equipment Co., Ltd.</span>
        <span>
          <a href="{lang_rel}index.html">{esc_text(tr("Home", lang_code))}</a> ·
          <a href="{lang_rel}products/index.html">{esc_text(tr("Products", lang_code))}</a> ·
          <a href="{lang_rel}resources/index.html">{esc_text(tr("Technical Guides", lang_code))}</a> ·
          <a href="{lang_rel}applications.html">{esc_text(tr("Applications", lang_code))}</a> ·
          <a href="{lang_rel}factory.html">{esc_text(tr("Factory & QA", lang_code))}</a> ·
          <a href="{lang_rel}contact.html">{esc_text(tr("Contact", lang_code))}</a> ·
          <a href="{lang_rel}privacy.html">{esc_text(mc("privacy_link", lang_code))}</a>
        </span>
      </div>{intl_footer_social}{b2_footer_links}
      {footer_langs_html(site_root, lang_code, page)}
    </div>
  </footer>

  {pc_float_dock_html(site_root, lang_code, wa_float, is_lp=False)}

{mobile_bar_html}

{quote_modal_html}

  {script_tags}'''

def render_submodel_cards_html(slugs, lang_code, asset_prefix, prod_href_prefix, filter_group=None):
    pi = PRICE_I18N.get(lang_code, PRICE_I18N["en"])
    cards = []
    for slug in slugs:
        p = PRODUCTS_BY_SLUG[slug]
        img = p["images"][0]
        is_studio = img in STUDIO_WHITE_IMGS
        stage_cls = "submodel-stage" if is_studio else "submodel-stage submodel-stage--photo"
        pkey = p["price_key"]
        pstr = f'{pi["prefix"]}{fmt_price_str(pkey)}{pi["suffix"]}'
        price_span = "" if lang_code == "zh" else f'<span class="submodel-price" dir="ltr" data-price-val="{pkey}">{esc_text(pstr)}</span>'
        chips = "".join(
            f'<span class="submodel-chip">{esc_text(tr(m[0], lang_code))}: {esc_text(tr(m[1], lang_code))}</span>'
            for m in p["metrics"][:2]
        )
        f_attrs = f' data-filter-item="{filter_group}" data-cat="{p["category_key"]}"' if filter_group else ""
        href = f'{prod_href_prefix}{slug}.html'
        cards.append(f'''          <article class="submodel-card"{f_attrs}>
            <a href="{esc_attr(href)}" class="{stage_cls}">
              {picture_html(asset_prefix, img, tr(p["image_alts"][0], lang_code))}
            </a>
            <div class="submodel-body">
              <div class="product-code">{esc_text(tr(p["kicker"], lang_code))}</div>
              <h3><a href="{esc_attr(href)}">{esc_text(tr(p["breadcrumb_name"], lang_code))}</a></h3>
              <p>{esc_text(tr(p["card_summary"], lang_code))}</p>
              <div class="submodel-meta">{chips}</div>
              <div class="submodel-foot">
                {price_span}
                <a href="{esc_attr(href)}" class="text-link">{esc_text(tr("View Full Specs →", lang_code))}</a>
              </div>
            </div>
          </article>''')
    return "\n".join(cards)

def render_faq_section_html(faqs, lang_code, section_cls="section"):
    items = []
    for f in faqs:
        q = tr(f["q"], lang_code)
        a = tr(f["a"], lang_code)
        items.append(f'''          <details class="faq-item">
            <summary><span>{esc_text(q)}</span><span class="faq-plus">+</span></summary>
            <p>{esc_text(a)}</p>
          </details>''')
    return f'''    <section class="{section_cls}">
      <div class="container">
        <div class="section-head">
          <div>
            <span class="kicker">{esc_text(tr("Frequently Asked Questions", lang_code))}</span>
            <h2 class="h2">{esc_text(tr("Buyer & Engineering FAQ", lang_code))}</h2>
          </div>
        </div>
        <div class="faq-list">
{chr(10).join(items)}
        </div>
      </div>
    </section>'''

def render_related_guides_cards(guide_slugs, lang_code, res_href_prefix):
    cards = []
    for gs in guide_slugs:
        if gs == "water-vs-oil-mtc-guide":
            g = GUIDE_01_META
            title = tr(g["h1"], lang_code)
            summary = tr(g["card_summary"], lang_code)
            cat = tr(g["category_tag"], lang_code)
            gnum = g["guide_num"]
        else:
            g = GUIDES_BY_SLUG[gs]
            title = tr(g["h1"], lang_code)
            summary = tr(g["card_summary"], lang_code)
            cat = tr(g["category_tag"], lang_code)
            gnum = tr(g["guide_num"], lang_code)
        href = f"{res_href_prefix}{gs}.html"
        cards.append(f'''          <article class="related-card">
            <div>
              <div class="case-top"><span>{esc_text(cat)}</span><span>{esc_text(gnum)}</span></div>
              <h3><a href="{esc_attr(href)}">{esc_text(title)}</a></h3>
              <p>{esc_text(summary)}</p>
            </div>
            <a href="{esc_attr(href)}" class="text-link">{esc_text(tr("Read Full Guide →", lang_code))}</a>
          </article>''')
    return "\n".join(cards)

GUIDE_PATH = "resources/water-vs-oil-mtc-guide.html"
GUIDE_QA = {
    "zh": ("选水式还是油式模温机？","先确认目标模温、流量和模具水路耐压。使用高温加压水前，应核对软管、接头和模具的温压额定值。选用油式时还要核对导热油的使用温度范围。"),
    "en": ("Should I use water or thermal oil?", "Start with the target mold temperature and required flow. For pressurized water, check the temperature and pressure ratings of the mold, hoses and fittings. For oil, also verify the fluid’s operating temperature range."),
    "ko": ("금형온도조절기는 물과 열매체유 중 어떤 방식을 선택해야 하나요?", "먼저 목표 금형 온도와 필요한 유량을 확인하세요. 가압수를 사용할 때는 금형 유로, 호스, 이음쇠의 허용 온도와 압력을 확인하세요. 열매체유를 쓸 때는 오일의 사용 온도 범위도 확인해야 합니다."),
    "es": ("¿Agua o aceite térmico para el molde?", "Determine la temperatura del molde y el caudal necesario. Para agua presurizada, compruebe la presión y la temperatura admisibles del molde, las mangueras y las conexiones. Para aceite térmico, revise también el intervalo de uso del fluido."),
    "vi": ("Nên dùng nước hay dầu truyền nhiệt để điều nhiệt khuôn?", "Xác định nhiệt độ khuôn và lưu lượng cần thiết. Với nước có áp, kiểm tra giới hạn nhiệt độ và áp suất của khuôn, ống mềm và đầu nối. Với dầu, kiểm tra thêm dải nhiệt độ làm việc của dầu."),
    "th": ("ควรใช้น้ำหรือน้ำมันถ่ายเทความร้อนในการควบคุมอุณหภูมิแม่พิมพ์?", "กำหนดอุณหภูมิแม่พิมพ์และอัตราการไหลที่ต้องการก่อน หากใช้น้ำแรงดันสูง ให้ตรวจสอบพิกัดอุณหภูมิและแรงดันของแม่พิมพ์ สายยาง และข้อต่อ หากใช้น้ำมัน ให้ตรวจสอบช่วงอุณหภูมิใช้งานของน้ำมันด้วย"),
    "id": ("Pilih air atau oli termal untuk cetakan?", "Tentukan suhu cetakan dan debit yang dibutuhkan. Untuk air bertekanan, periksa batas suhu dan tekanan cetakan, selang, serta sambungan. Untuk oli termal, periksa juga rentang suhu kerja oli."),
    "ms": ("Air atau minyak terma untuk acuan?", "Tentukan suhu acuan dan kadar aliran yang diperlukan. Untuk air bertekanan, semak had suhu dan tekanan acuan, hos dan penyambung. Untuk minyak terma, semak juga julat suhu operasi minyak."),
    "hi": ("मोल्ड के लिए पानी चुनें या थर्मल ऑयल?", "पहले मोल्ड का लक्ष्य तापमान और आवश्यक प्रवाह दर तय करें। दबावयुक्त पानी के लिए मोल्ड, होज़ और फिटिंग की तापमान और दबाव सीमाएँ जाँचें। तेल के लिए उसकी कार्य तापमान सीमा भी जाँचें।"),
    "ar": ("هل أختار الماء أم الزيت الحراري للقالب؟", "حدّد درجة حرارة القالب المطلوبة ومعدل التدفق. عند استخدام الماء المضغوط، تحقّق من حدود الحرارة والضغط للقالب والخراطيم والوصلات. وعند استخدام الزيت، تحقّق أيضاً من نطاق حرارة تشغيله."),
    "tr": ("Kalıp için su mu, ısı transfer yağı mı seçmeliyim?", "Önce hedef kalıp sıcaklığını ve gerekli debiyi belirleyin. Basınçlı su için kalıbın, hortumların ve bağlantıların sıcaklık ve basınç sınırlarını kontrol edin. Yağ için ayrıca çalışma sıcaklığı aralığını doğrulayın.")
}

def guide_questions(lang):
    q, a = GUIDE_QA[lang]
    questions = [dict(q=q, a=a)]
    if lang == "th":
        questions.extend([
            dict(q="แบบระบุ 150°C ต้องใช้เครื่องแบบน้ำมันเลยไหม?",
                 a="ยังสรุปไม่ได้ ถ้า 150°C เป็นอุณหภูมิผิวแม่พิมพ์ ให้ระบุจุดวัดและช่วงของรอบฉีดด้วย ถ้าเป็นอุณหภูมิน้ำขาออก ให้ตรวจสอบว่าเครื่องและอุปกรณ์ทุกชิ้นในวงจรรองรับแรงดันใช้งานที่อุณหภูมินี้ได้ก่อนพิจารณารุ่นน้ำแรงดันสูง"),
            dict(q="เครื่องสองรุ่นมีกำลังฮีตเตอร์เท่ากัน จะใช้แทนกันได้ไหม?",
                 a="ต้องเทียบปั๊มด้วย ขอกราฟปั๊มจากผู้ขาย แล้วดูว่าที่ความดันตกคร่อมของวงจร ปั๊มยังให้อัตราการไหลตามที่แม่พิมพ์ต้องการได้หรือไม่ ตัวเลข kW ของฮีตเตอร์บอกเรื่องนี้ไม่ได้"),
        ])
    return questions

KR_SELECTION = {
    "mold-temperature-controller": "사출기 형체력만으로 히터 용량을 정하기 어렵습니다. 금형 중량, 초기 온도, 목표 온도, 예열 시간과 회로별 유량을 알려 주세요.",
    "industrial-chiller": "냉수 입출구 온도와 유량을 같은 운전 조건에서 측정하세요. 예를 들어 물이 분당 60 L 흐르고 온도 차가 5°C이면 냉각 부하는 약 20.9 kW입니다. 실제 모델은 주변 온도와 부하 변동을 고려해 선정합니다.",
    "plastic-granulator": "수지 종류, 투입물의 최대 치수와 두께, 시간당 처리량(kg/h), 원하는 분쇄 입도를 알려 주세요. 필름과 두꺼운 사출 불량품은 같은 중량이라도 투입 방식과 칼날 구성이 달라질 수 있습니다.",
    "high-temp-water-mtc-180c": "최고 온도와 최대 유량만으로 운전 조건을 판단할 수 없습니다. 금형 유로의 압력 손실과 필요한 유량을 알려 주시고, 호스와 연결부의 허용 압력을 해당 운전 온도에서 확인하세요."
}

def buyer_content(lang, page):
    if page == GUIDE_PATH:
        return render_faq_section_html(guide_questions(lang), lang)
    if lang != "ko":
        return ""
    if page == "index.html":
        body = """<p>한국 공장의 전원 사양(예: 삼상 380 V, 60 Hz), 설치 지역, 희망 입고일을 견적 요청서에 적어 주세요. 출고일과 현장 도착일을 구분하고 운임, 통관 비용, 설치 지원이 견적에 포함되는지 확인하세요.</p>
        <ul><li><a href="/ko/products/mold-temperature-controller.html">금형온도조절기</a> · 금형 중량과 목표 온도 → <a href="/ko/tools/mtc-power-calculator.html">히터 용량 계산</a></li>
        <li><a href="/ko/products/industrial-chiller.html">산업용 냉각기</a> · 냉수 온도와 유량 → <a href="/ko/tools/chiller-sizing-calculator.html">냉각 부하 계산</a></li>
        <li><a href="/ko/products/plastic-granulator.html">플라스틱 분쇄기</a> · 수지 종류, 투입 크기, 시간당 처리량</li></ul>"""
    elif page.startswith("products/") and page[9:-5] in KR_SELECTION:
        body = "<p>" + KR_SELECTION[page[9:-5]] + "</p><p>삼상 380 V, 60 Hz 전원을 사용하시나요? 표준 50 Hz 모델의 사용 가능 여부를 전압만으로 판단하지 마세요. 주문 전에 해당 모델의 주파수, 정격 전류 및 맞춤 제작 가능 여부를 서면으로 확인하세요.</p>"
    else:
        return ""
    return f'<section class="section"><div class="container"><h2 class="h2">한국 공장용 설비 구매 전 확인 사항</h2>{body}<a class="btn btn-primary" href="/ko/contact.html">현장 조건으로 견적 문의</a></div></section>'

def enriched(html, lang, page):
    extra = buyer_content(lang, page)
    if extra:
        assert html.count("</main>") == 1
        html = html.replace("</main>", extra + "</main>")
    return apply_boyuan_branding(html, lang)

def make_faq_jsonld(faqs, lang_code):
    return {
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": tr(f["q"], lang_code),
                "acceptedAnswer": {"@type": "Answer", "text": tr(f["a"], lang_code)}
            }
            for f in faqs
        ]
    }

# ============================================================================
# PART 1: BUILD 20 SPECIALIZED PRODUCT SUB-MODEL PAGES
# ============================================================================
def build_submodel_product_page(p, lang_info):
    lang_code = lang_info["code"]
    page = f"products/{p['slug']}.html"
    depth = page_depth(lang_code, page)
    site_root = "../" * depth
    org_name = "博远制冷设备有限公司" if lang_code == "zh" else "BoYuan Refrigeration Equipment Co., Ltd."

    title, desc = optimize_submodel_seo(p, lang_code, tr(p["seo_title"], lang_code), tr(p["seo_desc"], lang_code))
    h1 = tr(p["h1"], lang_code)
    bc_name = tr(p["breadcrumb_name"], lang_code)
    parent_label_en = {
        "mtc": "Mold Temperature Controllers",
        "chiller": "Industrial Process Chillers",
        "granulator": "Plastic Granulators & Crushers",
    }[p["category_key"]]
    parent_file = os.path.basename(p["parent"])

    url = canonical_url(lang_code, page)
    main_img = p["images"][0]
    gallery_abs = list(dict.fromkeys(f"{BASE_URL}/assets/images/{im}" for im in p["images"]))
    by_sku = p["sku"].replace("KT-", "BY-")

    prod_schema = {
        "@type": "Product",
        "name": h1,
        "sku": by_sku,
        "mpn": by_sku,
        "category": p["schema_category"],
        "image": gallery_abs,
        "description": desc,
        "url": url,
        "brand": {"@type": "Brand", "name": "BoYuan"},
        "manufacturer": {"@type": "Organization", "@id": f"{BASE_URL}/#organization", "name": org_name, "url": f"{BASE_URL}/"},
        "countryOfOrigin": {"@type": "Country", "name": "China"},
        "additionalProperty": [
            {"@type": "PropertyValue", "name": m[0], "value": m[1]} for m in p["metrics"]
        ]
    }
    jsonld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": tr("Home", lang_code), "item": canonical_url(lang_code, "index.html")},
                    {"@type": "ListItem", "position": 2, "name": tr("Products", lang_code), "item": canonical_url(lang_code, "products/index.html")},
                    {"@type": "ListItem", "position": 3, "name": tr(parent_label_en, lang_code), "item": canonical_url(lang_code, p["parent"])},
                    {"@type": "ListItem", "position": 4, "name": bc_name, "item": url},
                ]
            },
            prod_schema,
            make_faq_jsonld(p["faqs"], lang_code)
        ]
    }

    thumbs_html = "\n            ".join(
        f'<button type="button" class="pd-thumb{" active" if i == 0 else ""}" data-src="{site_root}assets/images/{img}">'
        f'{picture_html(site_root, img, tr(p["image_alts"][i], lang_code))}</button>'
        for i, img in enumerate(p["images"])
    )
    metrics_html = "\n            ".join(
        f'<div class="pd-metric"><span>{esc_text(tr(m[0], lang_code))}</span><strong>{esc_text(tr(m[1], lang_code))}</strong></div>'
        for m in p["metrics"]
    )
    bullets_html = "\n            ".join(f'<li>{esc_text(tr(b, lang_code))}</li>' for b in p["bullets"])
    th_html = "".join(f'<th>{esc_text(tr(h, lang_code))}</th>' for h in p["spec_headers"])
    tr_rows = "\n              ".join(
        "<tr>" + "".join(f'<td>{esc_text(tr(c, lang_code))}</td>' for c in row) + "</tr>"
        for row in p["spec_rows"]
    )
    apps_html = "\n          ".join(
        f'<div class="app-info-card"><h3>{esc_text(tr(a["title"], lang_code))}</h3><p>{esc_text(tr(a["desc"], lang_code))}</p></div>'
        for a in p["applications"]
    )
    tips_html = "\n          ".join(f'<li>{esc_text(tr(t, lang_code))}</li>' for t in p["selection_tips"])

    head_html = build_head_html(lang_info, page, title, desc, main_img, "website", jsonld, lcp_preload_img=main_img)
    dir_attr = ' dir="rtl"' if lang_info["dir"] == "rtl" else ""

    return f'''<!DOCTYPE html>
<html lang="{lang_info["hreflang"]}"{dir_attr}>
{head_html}
<body>
{shared_header_html(lang_info, page, active_nav="products")}

  <div class="breadcrumb">
    <div class="container breadcrumb-inner">
      <a href="../index.html">{esc_text(tr("Home", lang_code))}</a> /
      <a href="index.html">{esc_text(tr("Products", lang_code))}</a> /
      <a href="{parent_file}">{esc_text(tr(parent_label_en, lang_code))}</a> /
      <strong>{esc_text(bc_name)}</strong>
    </div>
  </div>

  <main>
    <section class="section" style="padding:48px 0;">
      <div class="container pd-grid">
        <div>
          <div class="pd-main-stage">
            {picture_html(site_root, main_img, tr(p["image_alts"][0], lang_code), extra_attrs='id="pdMainImg"', is_lcp=True)}
          </div>
          <div class="pd-thumbs">
            {thumbs_html}
          </div>
        </div>

        <div>
          <span class="kicker">{esc_text(tr(p["kicker"], lang_code))}</span>
          <h1 class="h1" style="margin-top:8px;font-size:clamp(1.65rem,2.7vw,2.25rem);">{esc_text(h1)}</h1>
          <p class="muted" style="margin-top:12px;">{esc_text(tr(p["lead"], lang_code))}</p>

          {price_block_html("detail", p["price_key"], lang_code)}

          <div class="pd-metrics">
            {metrics_html}
          </div>

          <ul class="pd-bullets">
            {bullets_html}
          </ul>

          <div style="display:flex;flex-wrap:wrap;gap:10px;margin-top:24px;">
            <button type="button" data-quote="{esc_attr(tr(p['quote_label'], lang_code))}" class="btn btn-primary btn-lg">{esc_text(tr("Request Factory Quote →", lang_code))}</button>
            <a data-wa-msg="{esc_attr(tr(p['wa_msg'], lang_code))}" class="btn btn-wa btn-lg">{esc_text(tr("WhatsApp Engineer", lang_code))}</a>
            <button type="button" data-quote="{esc_attr(tr(p['quote_label'], lang_code))} — PDF" class="btn btn-outline">{esc_text(SEO_11["buyer_copy"][lang_code]["pdf"])}</button>
          </div>

          <div class="mono text-xs muted" style="display:flex;flex-wrap:wrap;gap:16px;margin-top:20px;padding-top:16px;border-top:1px solid var(--rule);">
            <span>{esc_text(tr("MOQ: 1 Unit", lang_code))}</span>
            <span>{esc_text(tr("Lead Time: 7–15 Days", lang_code))}</span>
            <span>{esc_text(tr("Warranty: 12 Months", lang_code))}</span>
            <span>{esc_text(tr("48h Parts Dispatch", lang_code))}</span>
          </div>
        </div>
      </div>
    </section>

    <section id="specs" class="section section--surface">
      <div class="container">
        <div class="section-head">
          <div>
            <span class="kicker">{esc_text(tr("Technical Data Matrix", lang_code))}</span>
            <h2 class="h2">{esc_text(tr(p["specs_title"], lang_code))}</h2>
          </div>
          <p class="mono text-xs">{esc_text(tr(p["specs_note"], lang_code))}</p>
        </div>
        <div class="table-wrap">
          <table class="spec-table">
            <thead><tr>{th_html}</tr></thead>
            <tbody>
              {tr_rows}
            </tbody>
          </table>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <span class="kicker">{esc_text(tr("Applications", lang_code))}</span>
        <h2 class="h2" style="margin-top:6px;">{esc_text(tr(p["applications_title"], lang_code))}</h2>
        <div class="app-list-grid">
          {apps_html}
        </div>
        <div class="callout-box" style="margin-top:28px;">
          <h3 style="margin-top:0;">{esc_text(tr(p["selection_tips_title"], lang_code))}</h3>
          <ul class="pd-bullets" style="margin-top:12px;">
          {tips_html}
          </ul>
        </div>
      </div>
    </section>

{render_faq_section_html(p["faqs"], lang_code, section_cls="section section--surface")}

    <section class="section">
      <div class="container">
        <div class="section-head">
          <div>
            <span class="kicker">{esc_text(tr("Products", lang_code))}</span>
            <h2 class="h2">{esc_text(tr("Related Equipment & Sub-Models", lang_code))}</h2>
          </div>
          <a href="{parent_file}" class="text-link">{esc_text(tr(parent_label_en, lang_code))} →</a>
        </div>
        <div class="submodel-grid">
{render_submodel_cards_html(p["related_products"], lang_code, site_root, "")}
        </div>
      </div>
    </section>

    <section class="section section--surface">
      <div class="container">
        <div class="section-head">
          <div>
            <span class="kicker">{esc_text(tr("Technical Guides", lang_code))}</span>
            <h2 class="h2">{esc_text(tr("Related Engineering Guides", lang_code))}</h2>
          </div>
          <a href="../resources/index.html" class="text-link">{esc_text(tr("All guides", lang_code))} →</a>
        </div>
        <div class="related-grid">
{render_related_guides_cards(p["related_guides"], lang_code, "../resources/")}
        </div>
      </div>
    </section>
  </main>

{shared_footer_and_modals_html(lang_info, page)}
</body>
</html>
'''

# ============================================================================
# PART 2: BUILD 15 ENGINEERING SELECTION & TROUBLESHOOTING GUIDES
# ============================================================================
def sample_rate_html(words, lang_code, site_root):
    mass, count, heading, error, unit = [tr(w, lang_code) for w in words]
    return f'''<section id="sample-rate" class="callout-box" aria-labelledby="sample-title">
          <h3 id="sample-title" style="margin-top:0">{esc_text(heading)}</h3>
          <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,170px),1fr));gap:12px;margin:12px 0">
            <label class="field">{esc_text(mass)}<input id="sample-mass" type="number" inputmode="decimal" min="0" step="any" value="2" required></label>
            <label class="field">{esc_text(count)}<input id="sample-count" type="number" inputmode="numeric" min="0" step="1" value="6" required></label>
          </div>
          <output for="sample-mass sample-count" aria-live="polite" style="font-weight:700" data-error="{esc_attr(error)}" data-unit="{esc_attr(unit)}"></output>
        </section>
        <script defer src="{site_root}assets/js/regrind-sample.js?v=20270101"></script>'''


def energy_rate_html(words, lang_code, site_root):
    energy, count, unit, heading, error = [esc_text(tr(w, lang_code)) for w in words]
    return f'''<section id="energy-rate" class="callout-box" hidden aria-labelledby="energy-title">
          <h3 id="energy-title" style="margin-top:0">{heading}</h3>
          <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,180px),1fr));gap:12px;margin:12px 0">
            <label class="field">{energy}<input id="shift-kwh" type="number" inputmode="decimal" min="0" step="any" value="48" required></label>
            <label class="field">{count}<input id="accepted-parts" type="number" inputmode="numeric" min="1" step="1" value="4000" required></label>
          </div>
          <label for="energy-output">{unit}</label>
          <output id="energy-output" for="shift-kwh accepted-parts" aria-live="polite" style="display:block;font-weight:700">{error}</output>
        </section>
        <script defer src="{site_root}assets/js/chiller-energy.js?v=20270102"></script>'''


def build_guide_page(g, lang_info):
    lang_code = lang_info["code"]
    page = f"resources/{g['slug']}.html"
    depth = page_depth(lang_code, page)
    site_root = "../" * depth
    org_name = "博远制冷设备有限公司" if lang_code == "zh" else "BoYuan Refrigeration Equipment Co., Ltd."
    url = canonical_url(lang_code, page)
    hero_img = g["hero_img"]
    abs_img = f"{BASE_URL}/assets/images/{hero_img}"

    action = GUIDE_ACTIONS.get((lang_code, page))
    if action:
        title, desc = action[:2]
    else:
        title = fit_meta_title(tr(g["seo_title"], lang_code), lang_code)
        desc = fit_meta_desc(tr(g["seo_desc"], lang_code), lang_code)
    h1 = tr(g["h1"], lang_code)
    bc_name = tr(g["breadcrumb_name"], lang_code)
    published = g.get("published")
    if published:
        byline = f'{esc_text(org_name)} · <time datetime="{published}">{published}</time>'
    else:
        byline = esc_text(tr("By KronTherm Thermal Engineering Team · Updated 2026", lang_code)) + " · " + esc_text(tr(g["read_time"], lang_code))

    def article_text(value):
        text = esc_text(tr(value, lang_code))
        if lang_code == "ar" and published:
            # Isolate dimensions and equations so their operators stay in numerical order.
            text = re.sub(r"[(0-9][0-9. +×÷≈=−()]*[0-9] (?:kJ/\(L·K\)|L/min|bar|kW(?!h)|kJ|s|L|K)|[0-9] (?:L/min|bar|kW(?!h)|s|K)", r'<bdi dir="ltr">\g<0></bdi>', text)
            text = re.sub(r"\d+(?:\.\d+)?(?: °C|%)", r'<bdi dir="ltr">\g<0></bdi>', text)
        if published:
            text = re.sub(r"EUROMAP 82[.]1|OPC UA|Modbus RTU|RS-485|(?:[0-9]+ )?kWh", r'<bdi dir="ltr" style="white-space:nowrap">\g<0></bdi>', text)
        if g.get("sample_link"):
            text = re.sub(r"\d+ mm(?: × \d+ mm)?", r'<bdi dir="ltr" style="white-space:nowrap">\g<0></bdi>', text)
        return text

    jsonld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": tr("Home", lang_code), "item": canonical_url(lang_code, "index.html")},
                    {"@type": "ListItem", "position": 2, "name": tr("Technical Guides", lang_code), "item": canonical_url(lang_code, "resources/index.html")},
                    {"@type": "ListItem", "position": 3, "name": bc_name, "item": url},
                ]
            },
            {
                "@type": "Article",
                "headline": h1,
                "description": desc,
                "image": [abs_img],
                "inLanguage": lang_info["hreflang"],
                "datePublished": published or "2026-04-10",
                "dateModified": GUIDE_DATES.get(page, sizing.MODIFIED if page == sizing.GUIDE else (UPDATED if action else LASTMOD)),
                "mainEntityOfPage": {"@type": "WebPage", "@id": url},
                "author": {"@type": "Organization", "name": org_name if published else "BoYuan Thermal Engineering Team", "url": canonical_url(lang_code, "factory.html")},
                "publisher": {"@type": "Organization", "@id": f"{BASE_URL}/#organization", "name": org_name, "logo": {"@type": "ImageObject", "url": f"{BASE_URL}/assets/images/logo.png", "width": 512, "height": 512}}
            },
            make_faq_jsonld(g["faqs"], lang_code)
        ]
    }

    sec_blocks = []
    for number, sec in enumerate(g["sections"], 1):
        if page == sizing.GUIDE and number == 3:
            assert sec.get("table"), "MTC guide section layout changed"
            sec_blocks.append(sizing.load_table(lang_code))
            continue
        parts = [f'      <h2>{article_text(sec["h2"])}</h2>']
        for par in sec.get("paragraphs", []):
            parts.append(f'      <p>{article_text(par)}</p>')
        if sec.get("bullets"):
            lis = "".join(f'<li>{esc_text(tr(b, lang_code))}</li>' for b in sec["bullets"])
            parts.append(f'      <ul>{lis}</ul>')
        tbl = sec.get("table")
        if tbl and tbl.get("headers") and tbl.get("rows"):
            compact = tbl.get("compact", False)
            attrs = ' style="min-width:0;table-layout:fixed"' if compact else ""
            head_attr = ' scope="col" style="padding:10px 5px;font:inherit;font-weight:600;letter-spacing:normal;text-transform:none"' if compact else ""
            cell_attr = ' dir="ltr" style="padding:10px 4px;white-space:nowrap"' if compact else ""
            ths = "".join(f'<th{head_attr}>{esc_text(tr(h, lang_code))}</th>' for h in tbl["headers"])
            trs = "\n            ".join(
                "<tr>" + "".join(f'<td{cell_attr}>{esc_text(tr(c, lang_code))}</td>' for c in row) + "</tr>"
                for row in tbl["rows"]
            )
            parts.append(f'      <div class="table-wrap"><table class="spec-table"{attrs}><thead><tr>{ths}</tr></thead><tbody>\n            {trs}\n          </tbody></table></div>')
        if sec.get("energy_rate"):
            parts.append(energy_rate_html(sec["energy_rate"], lang_code, site_root))
        if sec.get("sample_rate"):
            parts.append(sample_rate_html(sec["sample_rate"], lang_code, site_root))
        if page == sizing.GUIDE and number == 2:
            parts.append(f'<p>{sizing.COPY[lang_code][4]}</p>')
            parts.append(sizing.examples(lang_code, True))
        if action and number == action[2]:
            parts.append(render_action(action))
        sec_blocks.append("\n".join(parts))

    if g.get("references"):
        links = [f'<a class="text-link" href="{esc_attr(url)}"><bdi>{esc_text(label)}</bdi></a>'
                 for label, url in g["references"]]
        if g.get("calculator"):
            calc = g["calculator"]
            label = {"mtc-power-calculator": "MTC kW Power Calculator", "chiller-sizing-calculator": "Chiller Sizing Calculator"}[calc]
            links.append(f'<a class="text-link" href="../tools/{calc}.html">{esc_text(tr(label, lang_code))}</a>')
        if g.get("sample_link"):
            links.append(f'<a class="text-link" href="#sample-rate">{esc_text(tr(g["sample_link"], lang_code))}</a>')
        sec_blocks.append(f'<h2>{esc_text(tr(g["references_title"], lang_code))}</h2><p>{" · ".join(links)}</p>')

    faq_items = "\n        ".join(
        f'<details class="faq-item"><summary><span>{esc_text(tr(f["q"], lang_code))}</span><span class="faq-plus">+</span></summary><p>{esc_text(tr(f["a"], lang_code))}</p></details>'
        for f in g["faqs"]
    )

    alt = tr(g.get("hero_alt", g["h1"]), lang_code)
    hero = f"""<div class="guide-hero-media">
          {picture_html(site_root, hero_img, alt, is_lcp=True)}
        </div>"""
    takeaway = f"""<div class="guide-takeaway">
          <div class="guide-takeaway-kicker">{esc_text(tr(g["takeaway_title"], lang_code))}</div>
          <p>{article_text(g["takeaway"])}</p>
        </div>"""
    display_h1 = esc_text(h1).replace("RS-485", '<bdi dir="ltr" style="white-space:nowrap">RS-485</bdi>')
    intro = "\n\n        ".join([takeaway, hero] if published else [hero, takeaway])
    head_html = build_head_html(lang_info, page, title, desc, hero_img, "article", jsonld, lcp_preload_img=hero_img, image_alt=alt if published else None)
    dir_attr = ' dir="rtl"' if lang_info["dir"] == "rtl" else ""

    return f'''<!DOCTYPE html>
<html lang="{lang_info["hreflang"]}"{dir_attr}>
{head_html}
<body>
{shared_header_html(lang_info, page, active_nav="resources")}

  <div class="breadcrumb">
    <div class="container breadcrumb-inner">
      <a href="../index.html">{esc_text(tr("Home", lang_code))}</a> /
      <a href="index.html">{esc_text(tr("Technical Guides", lang_code))}</a> /
      <strong>{esc_text(bc_name)}</strong>
    </div>
  </div>

  <main>
    <article class="section">
      <div class="container article-wrap article-body">
        <span class="kicker">{esc_text(tr(g["guide_num"], lang_code))} · {esc_text(tr(g["category_tag"], lang_code))}</span>
        <h1 class="h1" style="margin-top:10px;font-size:clamp(1.7rem,3vw,2.35rem);">{display_h1}</h1>
        <p class="mono text-xs muted" style="margin-top:10px;">{byline}</p>

        {intro}

{chr(10).join(sec_blocks)}

        <h2 style="margin-top:42px;">{esc_text(tr("Frequently Asked Questions", lang_code))}</h2>
        <div class="faq-list" style="margin-top:16px;">
        {faq_items}
        </div>

        <div class="callout-box">
          <h3 style="margin-top:0;">{esc_text(tr(g["cta_title"], lang_code))}</h3>
          <p class="text-sm muted" style="margin:8px 0 16px;">{esc_text(tr(g["cta_desc"], lang_code))}</p>
          <div style="display:flex;flex-wrap:wrap;gap:10px;">
            <button type="button" data-quote="{esc_attr(tr(g['cta_quote'], lang_code))}" class="btn btn-primary btn-sm">{esc_text(tr("Request Factory Quote →", lang_code))}</button>
            <a data-wa-msg="{esc_attr(tr(g['cta_wa'], lang_code))}" class="btn btn-wa btn-sm">{esc_text(tr("WhatsApp Engineer", lang_code))}</a>
          </div>
        </div>
      </div>
    </article>

    <section class="section section--surface">
      <div class="container">
        <div class="section-head">
          <div>
            <span class="kicker">{esc_text(tr("Products", lang_code))}</span>
            <h2 class="h2">{esc_text(tr("Recommended Equipment for This Process", lang_code))}</h2>
          </div>
          <a href="../products/index.html" class="text-link">{esc_text(tr("All 20 Models", lang_code))} →</a>
        </div>
        <div class="submodel-grid">
{render_submodel_cards_html(g["related_products"], lang_code, site_root, "../products/")}
        </div>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <div class="section-head">
          <div>
            <span class="kicker">{esc_text(tr("Technical Guides", lang_code))}</span>
            <h2 class="h2">{esc_text(tr("Related Engineering Guides", lang_code))}</h2>
          </div>
          <a href="index.html" class="text-link">{esc_text(tr("All guides", lang_code))} →</a>
        </div>
        <div class="related-grid">
{render_related_guides_cards(g["related_guides"], lang_code, "")}
        </div>
      </div>
    </section>
  </main>

{shared_footer_and_modals_html(lang_info, page)}
</body>
</html>
'''

# ============================================================================
# PART 3: BATCH 2 — 2 STANDALONE CALCULATOR PAGES + 5 REGIONAL MARKET PAGES
# ============================================================================
def build_tool_page(t, lang_info):
    lang_code = lang_info["code"]
    page = f"tools/{t['slug']}.html"
    depth = page_depth(lang_code, page)
    site_root = "../" * depth
    url = canonical_url(lang_code, page)
    title = fit_meta_title(tr(t["seo_title"], lang_code), lang_code)
    desc = fit_meta_desc(tr(t["seo_desc"], lang_code), lang_code)
    h1 = tr(t["h1"], lang_code)
    bc_name = tr(t["breadcrumb_name"], lang_code)
    f = t["fields"]
    o = t["outputs"]
    if page == sizing.TOOL:
        words = sizing.COPY[lang_code]
        faqs = list(t["faqs"])
        assert "1.25" in faqs[1]["q"]
        faqs[1] = {"q": words[2], "a": words[3] + " " + sizing.rule() + ". " + words[4]}
        t = dict(t, faqs=faqs)

    jsonld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": tr("Home", lang_code), "item": canonical_url(lang_code, "index.html")},
                    {"@type": "ListItem", "position": 2, "name": tr("Calculators", lang_code), "item": url},
                ]
            },
            {
                "@type": "WebApplication",
                "name": h1,
                "description": desc,
                "url": url,
                "applicationCategory": "BusinessApplication",
                "operatingSystem": "Web",
                "inLanguage": lang_info["hreflang"],
                "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}
            },
            make_faq_jsonld(t["faqs"], lang_code)
        ]
    }

    if t["slug"] == "mtc-power-calculator":
        calc_cfg = {
            "bands": sizing.BANDS, "examples": sizing.EXAMPLES, "steel": sizing.STEEL,
            "quoteTpl": tr(o["quote_tpl"], lang_code),
            "waTpl": tr(o["wa_tpl"], lang_code),
            "series": {
                "w120": {"name": tr(o["series_w120"], lang_code), "href": "../products/water-mold-temperature-controller-120c.html", "medium": tr(o["medium_w120"], lang_code)},
                "w180": {"name": tr(o["series_w180"], lang_code), "href": "../products/high-temp-water-mtc-180c.html", "medium": tr(o["medium_w180"], lang_code)},
                "o200": {"name": tr(o["series_o200"], lang_code), "href": "../products/oil-mold-temperature-controller-200c.html", "medium": tr(o["medium_o200"], lang_code)},
                "o350": {"name": tr(o["series_o350"], lang_code), "href": "../products/high-temp-oil-mtc-300c-350c.html", "medium": tr(o["medium_o350"], lang_code)},
            }
        }
        calc_body = f'''        <div class="calc-layout">
          <form id="mtcCalcForm" class="calc-card" onsubmit="return false;">
            <h2 class="h3" style="margin-bottom:20px;">{esc_text(tr(t["form_title"], lang_code))}</h2>
            {sizing.examples(lang_code, False)}
            <div class="calc-field-row">
              <div class="calc-field">
                <label for="mtcWeight">{esc_text(tr(f["weight_label"], lang_code))}</label>
                <input id="mtcWeight" type="number" min="20" max="20000" step="10" value="500">
              </div>
              <div class="calc-field">
                <label for="mtcMaterial">{esc_text(tr(f["material_label"], lang_code))}</label>
                <select id="mtcMaterial">
                  <option value="steel">{esc_text(tr(f["mat_steel"], lang_code))}</option>
                  <option value="aluminum">{esc_text(tr(f["mat_aluminum"], lang_code))}</option>
                  <option value="copper">{esc_text(tr(f["mat_copper"], lang_code))}</option>
                </select>
              </div>
            </div>
            <div class="calc-field-row">
              <div class="calc-field">
                <label for="mtcStartTemp">{esc_text(tr(f["start_temp_label"], lang_code))}</label>
                <input id="mtcStartTemp" type="number" min="5" max="70" step="1" value="25">
              </div>
              <div class="calc-field">
                <label for="mtcTargetTemp">{esc_text(tr(f["target_temp_label"], lang_code))}</label>
                <input id="mtcTargetTemp" type="number" min="40" max="350" step="5" value="95">
              </div>
            </div>
            <div class="calc-field-row">
              <div class="calc-field">
                <label for="mtcHeatTime">{esc_text(tr(f["heat_time_label"], lang_code))}</label>
                <input id="mtcHeatTime" type="number" min="10" max="180" step="5" value="30">
              </div>
              <div class="calc-field">
                <label for="mtcLossFactor">{esc_text(tr(f["loss_label"], lang_code))}</label>
                <select id="mtcLossFactor">
                  <option value="auto">{words[0]}</option>
                </select>
              </div>
            </div>
            <p style="margin-top:14px;font-size:0.92rem">{words[4]}</p>
            <a href="../{sizing.GUIDE}" class="text-link">{words[2]}</a>
          </form>

          <div class="calc-result-card">
            <span class="kicker kicker--light">{esc_text(tr(t["result_kicker"], lang_code))}</span>
            <h3 id="resMtcSeries" style="color:#FFFFFF;margin-top:8px;font-size:1.2rem;">MT-W120 Series</h3>
            <div class="calc-kpi-grid">
              <div class="calc-kpi"><span>{esc_text(tr(o["rec_kw"], lang_code))}</span><strong id="resMtcKw">24 kW</strong></div>
              <div class="calc-kpi"><span>{esc_text(tr(o["calc_kw"], lang_code))}</span><strong id="resMtcCalcKw">12.08 kW</strong></div>
              <div class="calc-kpi"><span>{esc_text(tr(o["rec_flow"], lang_code))}</span><strong id="resMtcFlow">115 L/min</strong></div>
              <div class="calc-kpi"><span>{esc_text(tr(o["rec_medium"], lang_code))}</span><strong id="resMtcMedium" style="font-size:0.95rem;">Water</strong></div>
            </div>
            <div style="display:flex;flex-direction:column;gap:10px;margin-top:16px;">
              <button id="resMtcQuote" type="button" data-quote="MTC Custom Sizing" class="btn btn-primary">{esc_text(tr(o["quote_cta"], lang_code))}</button>
              <a id="resMtcWa" href="#" target="_blank" rel="noopener noreferrer" class="btn btn-wa">{esc_text(tr(o["wa_cta"], lang_code))}</a>
              <a id="resMtcLink" href="../products/water-mold-temperature-controller-120c.html" class="btn btn-ghost-dark">{esc_text(tr(o["view_series_cta"], lang_code))}</a>
            </div>
          </div>
        </div>'''
    else:
        calc_cfg = {
            "quoteTpl": tr(o["quote_tpl"], lang_code),
            "waTpl": tr(o["wa_tpl"], lang_code),
            "series": {
                "ac_box": {"name": tr(o["series_ac_box"], lang_code), "href": "../products/air-cooled-box-chiller.html", "code": "AC"},
                "wc_box": {"name": tr(o["series_wc_box"], lang_code), "href": "../products/water-cooled-box-chiller.html", "code": "WC"},
                "ac_screw": {"name": tr(o["series_ac_screw"], lang_code), "href": "../products/air-cooled-screw-chiller.html", "code": "ACS"},
                "wc_screw": {"name": tr(o["series_wc_screw"], lang_code), "href": "../products/water-cooled-screw-chiller.html", "code": "WCS"},
                "ac_t48": {"name": tr(o["series_ac_t48"], lang_code), "href": "../products/tropical-48c-industrial-chiller.html", "code": "AC-T48"},
                "lt_glycol": {"name": tr(o["series_lt_glycol"], lang_code), "href": "../products/low-temp-glycol-chiller.html", "code": "LT"},
            }
        }
        calc_body = f'''        <div class="calc-layout">
          <form id="chillerCalcForm" class="calc-card" onsubmit="return false;">
            <h2 class="h3" style="margin-bottom:16px;">{esc_text(tr(t["form_title"], lang_code))}</h2>
            <div class="calc-mode-tabs">
              <button type="button" class="calc-mode-btn active" data-calc-mode="throughput">{esc_text(tr(f["mode_throughput"], lang_code))}</button>
              <button type="button" class="calc-mode-btn" data-calc-mode="tonnage">{esc_text(tr(f["mode_tonnage"], lang_code))}</button>
            </div>
            <div id="chModeThroughput">
              <div class="calc-field">
                <label for="chResin">{esc_text(tr(f["resin_label"], lang_code))}</label>
                <select id="chResin">
                  <option value="pp_pe">{esc_text(tr(f["resin_pp_pe"], lang_code))}</option>
                  <option value="pa_pom">{esc_text(tr(f["resin_pa_pom"], lang_code))}</option>
                  <option value="pc_pmma">{esc_text(tr(f["resin_pc_pmma"], lang_code))}</option>
                  <option value="pet_pvc">{esc_text(tr(f["resin_pet_pvc"], lang_code))}</option>
                  <option value="abs_ps">{esc_text(tr(f["resin_abs_ps"], lang_code))}</option>
                </select>
              </div>
              <div class="calc-field">
                <label for="chKgHr">{esc_text(tr(f["kg_label"], lang_code))}</label>
                <input id="chKgHr" type="number" min="10" max="5000" step="10" value="180">
              </div>
            </div>
            <div id="chModeTonnage" class="hidden">
              <div class="calc-field-row">
                <div class="calc-field">
                  <label for="chPressTon">{esc_text(tr(f["ton_label"], lang_code))}</label>
                  <input id="chPressTon" type="number" min="30" max="3000" step="10" value="350">
                </div>
                <div class="calc-field">
                  <label for="chPressQty">{esc_text(tr(f["qty_label"], lang_code))}</label>
                  <input id="chPressQty" type="number" min="1" max="50" step="1" value="4">
                </div>
              </div>
            </div>
            <div class="calc-field">
              <label for="chAmbient">{esc_text(tr(f["ambient_label"], lang_code))}</label>
              <select id="chAmbient">
                <option value="35">{esc_text(tr(f["amb_35"], lang_code))}</option>
                <option value="40">{esc_text(tr(f["amb_40"], lang_code))}</option>
                <option value="45" selected>{esc_text(tr(f["amb_45"], lang_code))}</option>
                <option value="48">{esc_text(tr(f["amb_48"], lang_code))}</option>
              </select>
            </div>
            <div class="calc-field-row">
              <div class="calc-field">
                <label for="chCoolingType">{esc_text(tr(f["cool_label"], lang_code))}</label>
                <select id="chCoolingType">
                  <option value="air">{esc_text(tr(f["cool_air"], lang_code))}</option>
                  <option value="water">{esc_text(tr(f["cool_water"], lang_code))}</option>
                </select>
              </div>
              <div class="calc-field">
                <label for="chOutletTemp">{esc_text(tr(f["outlet_label"], lang_code))}</label>
                <select id="chOutletTemp">
                  <option value="5">{esc_text(tr(f["out_5"], lang_code))}</option>
                  <option value="10" selected>{esc_text(tr(f["out_10"], lang_code))}</option>
                  <option value="15">{esc_text(tr(f["out_15"], lang_code))}</option>
                </select>
              </div>
            </div>
          </form>

          <div class="calc-result-card">
            <span class="kicker kicker--light">{esc_text(tr(t["result_kicker"], lang_code))}</span>
            <h3 id="resChSeries" style="color:#FFFFFF;margin-top:8px;font-size:1.2rem;">AC-T48 Series</h3>
            <div class="calc-kpi-grid">
              <div class="calc-kpi"><span>{esc_text(tr(o["rec_hp"], lang_code))}</span><strong id="resChHp">15 HP</strong></div>
              <div class="calc-kpi"><span>{esc_text(tr(o["req_kw"], lang_code))}</span><strong id="resChKw">40.6 kW</strong></div>
              <div class="calc-kpi"><span>{esc_text(tr(o["req_rt"], lang_code))}</span><strong id="resChRt">11.5 RT</strong></div>
              <div class="calc-kpi"><span>{esc_text(tr(o["rec_flow"], lang_code))}</span><strong id="resChFlow">7.0 m³/h</strong></div>
            </div>
            <div style="display:flex;flex-direction:column;gap:10px;margin-top:16px;">
              <button id="resChQuote" type="button" data-quote="Chiller Custom Sizing" class="btn btn-primary">{esc_text(tr(o["quote_cta"], lang_code))}</button>
              <a id="resChWa" href="#" target="_blank" rel="noopener noreferrer" class="btn btn-wa">{esc_text(tr(o["wa_cta"], lang_code))}</a>
              <a id="resChLink" href="../products/tropical-48c-industrial-chiller.html" class="btn btn-ghost-dark">{esc_text(tr(o["view_series_cta"], lang_code))}</a>
            </div>
          </div>
        </div>'''

    other_tool = "chiller-sizing-calculator.html" if t["slug"] == "mtc-power-calculator" else "mtc-power-calculator.html"
    other_label = tr("Chiller Sizing Calculator" if t["slug"] == "mtc-power-calculator" else "MTC kW Power Calculator", lang_code)
    heater = t["slug"] == "mtc-power-calculator"
    method = SEO_11["buyer_copy"][lang_code]["mtc" if heater else "chiller"]
    equations = (["P (kW) = m × c × ΔT × K / (60 × t)", "K = S · " + sizing.rule()]
                 if heater else ["Q₁ (kW) = M × Δh × 1.25 / 3600", "Q₂ (kW) = T × 2.9 / 60"])
    formula_ps = f'<p>{esc_text(method)}</p>' + "".join(f'<p dir="ltr"><strong>{eq}</strong></p>' for eq in equations)
    head_html = build_head_html(lang_info, page, title, desc, t["hero_img"], "website", jsonld)
    dir_attr = ' dir="rtl"' if lang_info["dir"] == "rtl" else ""

    return f'''<!DOCTYPE html>
<html lang="{lang_info["hreflang"]}"{dir_attr}>
{head_html}
<body>
{shared_header_html(lang_info, page, active_nav="tools")}

  <div class="breadcrumb">
    <div class="container breadcrumb-inner">
      <a href="../index.html">{esc_text(tr("Home", lang_code))}</a> /
      <strong>{esc_text(bc_name)}</strong>
    </div>
  </div>

  <section class="page-banner">
    <div class="container">
      <span class="kicker kicker--light">{esc_text(tr(t["kicker"], lang_code))}</span>
      <h1 class="h1">{esc_text(h1)}</h1>
      <p>{esc_text(tr(t["lead"], lang_code))}</p>
      <div class="market-links-strip" style="margin-top:18px;">
        <a href="mtc-power-calculator.html" class="market-link-chip{" active" if t["slug"]=="mtc-power-calculator" else ""}">{esc_text(tr("MTC kW Power Calculator", lang_code))}</a>
        <a href="chiller-sizing-calculator.html" class="market-link-chip{" active" if t["slug"]=="chiller-sizing-calculator" else ""}">{esc_text(tr("Chiller Sizing Calculator", lang_code))}</a>
      </div>
    </div>
  </section>

  <main>
    <section class="section section--surface">
      <div class="container">
{calc_body}
      </div>
    </section>

    <section class="section">
      <div class="container article-wrap article-body">
        <h2 style="margin-top:0;">{esc_text(tr(t["formula_h2"], lang_code))}</h2>
        {formula_ps}
        <p style="margin-top:18px;"><a href="{other_tool}" class="text-link">{esc_text(other_label)} →</a></p>
      </div>
    </section>

{render_faq_section_html(t["faqs"], lang_code, section_cls="section section--surface")}

    <section class="section">
      <div class="container">
        <div class="section-head">
          <div>
            <span class="kicker">{esc_text(tr("Products", lang_code))}</span>
            <h2 class="h2">{esc_text(tr("Recommended Equipment for This Process", lang_code))}</h2>
          </div>
          <a href="../products/index.html" class="text-link">{esc_text(tr("All 20 Models", lang_code))} →</a>
        </div>
        <div class="submodel-grid">
{render_submodel_cards_html(t["related_products"], lang_code, site_root, "../products/")}
        </div>
      </div>
    </section>

    <section class="section section--surface">
      <div class="container">
        <div class="section-head">
          <div>
            <span class="kicker">{esc_text(tr("Technical Guides", lang_code))}</span>
            <h2 class="h2">{esc_text(tr("Related Engineering Guides", lang_code))}</h2>
          </div>
          <a href="../resources/index.html" class="text-link">{esc_text(tr("All guides", lang_code))} →</a>
        </div>
        <div class="related-grid">
{render_related_guides_cards(t["related_guides"], lang_code, "../resources/")}
        </div>
      </div>
    </section>
  </main>

  <script id="ktCalcConfig" type="application/json">{json.dumps(calc_cfg, ensure_ascii=False)}</script>
{shared_footer_and_modals_html(lang_info, page, extra_scripts=["assets/js/calculators.js?v=20261228"])}
</body>
</html>
'''

def build_market_page(m, all_markets, lang_info):
    lang_code = lang_info["code"]
    page = f"markets/{m['slug']}.html"
    depth = page_depth(lang_code, page)
    site_root = "../" * depth
    url = canonical_url(lang_code, page)
    title = fit_meta_title(tr(m["seo_title"], lang_code), lang_code)
    raw_desc = tr(m["seo_desc"], lang_code)
    if lang_code == "en" and m["slug"] == "middle-east":
        raw_desc = "48°C tropicalized China chillers ($350+), MTCs ($400+) & granulators ($300+) for Saudi Arabia, UAE & MENA. 400V/50Hz & 380V/60Hz SABER-ready CIF quotes."
    desc = fit_meta_desc(raw_desc, lang_code)
    h1 = tr(m["h1"], lang_code)
    bc_name = tr(m["breadcrumb_name"], lang_code)

    jsonld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": tr("Home", lang_code), "item": canonical_url(lang_code, "index.html")},
                    {"@type": "ListItem", "position": 2, "name": tr("Export Markets", lang_code), "item": canonical_url(lang_code, "markets/mexico-latam.html")},
                    {"@type": "ListItem", "position": 3, "name": bc_name, "item": url},
                ]
            },
            {
                "@type": "WebPage",
                "name": title,
                "description": desc,
                "url": url,
                "inLanguage": lang_info["hreflang"]
            },
            make_faq_jsonld(m["faqs"], lang_code)
        ]
    }

    market_chips = "\n        ".join(
        f'<a href="{om["slug"]}.html" class="market-link-chip{" active" if om["slug"] == m["slug"] else ""}">{esc_text(tr(om["region_badge"], lang_code))}</a>'
        for om in all_markets
    )
    specs_html = "\n          ".join(
        f'<div class="market-spec-box"><span>{esc_text(tr(k, lang_code))}</span><strong>{esc_text(tr(v, lang_code))}</strong></div>'
        for k, v in m["key_specs"]
    )
    challenges_html = "\n          ".join(
        f'<div class="app-info-card"><h3>{esc_text(tr(c["title"], lang_code))}</h3><p>{esc_text(tr(c["desc"], lang_code))}</p></div>'
        for c in m["challenges"]
    )
    logistics_html = "\n            ".join(f'<li>{esc_text(tr(b, lang_code))}</li>' for b in m["logistics_bullets"])

    head_html = build_head_html(lang_info, page, title, desc, m["hero_img"], "website", jsonld, lcp_preload_img=m["hero_img"])
    dir_attr = ' dir="rtl"' if lang_info["dir"] == "rtl" else ""

    return f'''<!DOCTYPE html>
<html lang="{lang_info["hreflang"]}"{dir_attr}>
{head_html}
<body>
{shared_header_html(lang_info, page, active_nav="markets")}

  <div class="breadcrumb">
    <div class="container breadcrumb-inner">
      <a href="../index.html">{esc_text(tr("Home", lang_code))}</a> /
      <span>{esc_text(tr("Export Markets", lang_code))}</span> /
      <strong>{esc_text(bc_name)}</strong>
    </div>
  </div>

  <section class="page-banner">
    <div class="container">
      <span class="kicker kicker--light">{esc_text(tr(m["kicker"], lang_code))}</span>
      <h1 class="h1">{esc_text(h1)}</h1>
      <p>{esc_text(tr(m["lead"], lang_code))}</p>
      <div class="market-links-strip">
        {market_chips}
      </div>
    </div>
  </section>

  <main>
    <section class="section section--surface" style="padding:36px 0;">
      <div class="container">
        <div class="market-specs-grid">
          {specs_html}
        </div>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <span class="kicker">{esc_text(tr(m["region_badge"], lang_code))}</span>
        <h2 class="h2" style="margin-top:6px;">{esc_text(tr(m["challenges_h2"], lang_code))}</h2>
        <div class="app-list-grid">
          {challenges_html}
        </div>
      </div>
    </section>

    <section class="section section--surface">
      <div class="container">
        <div class="section-head">
          <div>
            <span class="kicker">{esc_text(tr("Products", lang_code))}</span>
            <h2 class="h2">{esc_text(tr(m["recommended_h2"], lang_code))}</h2>
          </div>
          <a href="../products/index.html" class="text-link">{esc_text(tr("All 20 Models", lang_code))} →</a>
        </div>
        <div class="submodel-grid">
{render_submodel_cards_html(m["recommended_products"], lang_code, site_root, "../products/")}
        </div>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <div class="callout-box" style="margin-top:0;">
          <h2 class="h3" style="margin-top:0;">{esc_text(tr(m["logistics_h2"], lang_code))}</h2>
          <ul class="pd-bullets" style="margin-top:14px;">
            {logistics_html}
          </ul>
          <div style="display:flex;flex-wrap:wrap;gap:10px;margin-top:20px;">
            <button type="button" data-quote="{esc_attr(tr(m['cta_quote'], lang_code))}" class="btn btn-primary">{esc_text(tr(m["cta_title"], lang_code))} →</button>
            <a data-wa-msg="{esc_attr(tr(m['cta_wa'], lang_code))}" class="btn btn-wa">{esc_text(tr("WhatsApp Engineer", lang_code))}</a>
            <a href="../tools/chiller-sizing-calculator.html" class="btn btn-outline">{esc_text(tr("Chiller Sizing Calculator", lang_code))}</a>
          </div>
        </div>
      </div>
    </section>

{render_faq_section_html(m["faqs"], lang_code, section_cls="section section--surface")}

    <section class="section">
      <div class="container">
        <div class="section-head">
          <div>
            <span class="kicker">{esc_text(tr("Technical Guides", lang_code))}</span>
            <h2 class="h2">{esc_text(tr("Related Engineering Guides", lang_code))}</h2>
          </div>
          <a href="../resources/index.html" class="text-link">{esc_text(tr("All guides", lang_code))} →</a>
        </div>
        <div class="related-grid">
{render_related_guides_cards(m["related_guides"], lang_code, "../resources/")}
        </div>
      </div>
    </section>
  </main>

{shared_footer_and_modals_html(lang_info, page)}
</body>
</html>
'''

# ============================================================================
# PART 4: UPGRADE EXISTING 13 CORE PAGES (DOM PARSER + ENHANCERS)
# ============================================================================
class Node:
    def __init__(self, tag, attrs=None):
        self.tag = tag
        self.attrs = list(attrs or [])
        self.children = []
        self.raw_html = None

    def get_attr(self, name):
        for k, v in self.attrs:
            if k == name: return v
        return None

    def set_attr(self, name, val):
        for i, (k, _) in enumerate(self.attrs):
            if k == name:
                self.attrs[i] = (name, val)
                return
        self.attrs.append((name, val))

    def has_attr(self, name):
        return any(k == name for k, _ in self.attrs)

    def remove_attr(self, name):
        self.attrs = [(k, v) for k, v in self.attrs if k != name]

    def add_text(self, s):
        if self.children and isinstance(self.children[-1], str):
            self.children[-1] += s
        else:
            self.children.append(s)

    def text(self):
        if self.raw_html is not None:
            return re.sub(r"<[^>]+>", "", html_mod.unescape(self.raw_html))
        return "".join(c if isinstance(c, str) else c.text() for c in self.children)

    def serialize(self):
        if self.tag == "root":
            return "".join(c if isinstance(c, str) else c.serialize() for c in self.children)
        parts = [f"<{self.tag}"]
        for k, v in self.attrs:
            if v is None: parts.append(f" {k}")
            else: parts.append(f' {k}="{esc_attr(v)}"')
        parts.append(">")
        if self.tag in VOID_TAGS:
            return "".join(parts)
        if self.raw_html is not None:
            parts.append(self.raw_html)
        elif self.tag in RAW_TAGS:
            parts.append("".join(c if isinstance(c, str) else c.serialize() for c in self.children))
        else:
            for c in self.children:
                parts.append(esc_text(c) if isinstance(c, str) else c.serialize())
        parts.append(f"</{self.tag}>")
        return "".join(parts)

class DocParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("root")
        self.stack = [self.root]
    def handle_decl(self, decl): pass
    def handle_starttag(self, tag, attrs):
        n = Node(tag, attrs)
        self.stack[-1].children.append(n)
        if tag not in VOID_TAGS: self.stack.append(n)
    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                self.stack = self.stack[:i]
                break
    def handle_data(self, data): self.stack[-1].add_text(data)
    def handle_comment(self, data): pass

def find_all(node, pred):
    out = []
    if pred(node): out.append(node)
    for c in node.children:
        if isinstance(c, Node): out.extend(find_all(c, pred))
    return out

def find_first(node, pred):
    res = find_all(node, pred)
    return res[0] if res else None

def normalize_core_asset_paths(root_node, site_root):
    def walk(node):
        for attr in ("href", "src", "data-src", "data-img-base"):
            v = node.get_attr(attr)
            if v and re.match(r"^(?:\.\./)*assets/", v):
                node.set_attr(attr, re.sub(r"^(?:\.\./)*assets/", f"{site_root}assets/", v))
        for c in node.children:
            if isinstance(c, Node):
                walk(c)
    walk(root_node)

def translate_core_dom(root_node, locale):
    dict_text = locale["text"]
    dict_html = locale["html"]
    ui = locale["ui"]

    SKIP_IDS = {
        "fProcBtns", "fNeedBtns", "fResultSeries", "fResultDesc", "fResultSpecs",
        "szTonVal", "szQtyVal", "szModel", "szKw", "appTiles", "pkgTitle",
        "pkgDesc", "pkgTags", "modalProductName"
    }

    def walk(node, in_skip=False):
        if node.tag in ("script", "style", "svg"):
            return
        if node.has_attr("data-brand-tagline") and ui.get("brandTagline"):
            node.children = [ui["brandTagline"]]
            return
        if node.has_attr("data-address-display") and ui.get("address"):
            node.children = [ui["address"]]
            return
        cls = (node.get_attr("class") or "").split()
        if "lang-switch" in cls or node.has_attr("data-brand-name") or node.has_attr("data-wa-display") or node.has_attr("data-email-display"):
            return
        if node.tag == "meta" and node.get_attr("name") == "description":
            v = node.get_attr("content")
            if v and norm(v) in dict_text:
                node.set_attr("content", dict_text[norm(v)])
            return
        for attr in ("placeholder", "data-quote", "data-wa-msg", "alt"):
            v = node.get_attr(attr)
            if v and norm(v) in dict_text:
                node.set_attr(attr, dict_text[norm(v)])
        if node.has_attr("data-i18n-html"):
            key = node.get_attr("data-i18n-html")
            if key in dict_html:
                node.raw_html = dict_html[key]
            return
        nid = node.get_attr("id") or ""
        skip_text = in_skip or (nid in SKIP_IDS)
        new_children = []
        for c in node.children:
            if isinstance(c, str):
                if not skip_text and c.strip():
                    k = norm(c)
                    if k in dict_text:
                        c = preserve_edges(c, dict_text[k])
                new_children.append(c)
            else:
                walk(c, skip_text)
                new_children.append(c)
        node.children = new_children

    walk(root_node)

def enhance_core_page_content(root_node, lang_code, page):
    depth = page_depth(lang_code, page)
    site_root = "../" * depth
    main_el = find_first(root_node, lambda n: n.tag == "main")

    # 1. Inject price boxes on index, products/index, 3 flagship products, 3 LPs (skip on Chinese interface)
    if lang_code != "zh" and page in ("index.html", "products/index.html"):
        for card in find_all(root_node, lambda n: n.tag == "article" and "product-card" in (n.get_attr("class") or "").split()):
            link = find_first(card, lambda n: n.tag == "a" and n.get_attr("href"))
            href = (link.get_attr("href") or "") if link else ""
            pkey = "mtc" if "mold-temperature-controller" in href else ("chiller" if "industrial-chiller" in href else ("granulator" if "plastic-granulator" in href else None))
            if not pkey: continue
            body_div = find_first(card, lambda n: n.tag == "div" and "product-body" in (n.get_attr("class") or "").split())
            if not body_div: continue
            for idx, ch in enumerate(body_div.children):
                if isinstance(ch, Node) and ch.tag == "div" and "product-foot" in (ch.get_attr("class") or "").split():
                    pnode = Node("div", [("class", "product-price-box")])
                    pi = PRICE_I18N.get(lang_code, PRICE_I18N["en"])
                    val_html = f'{esc_text(pi["prefix"])}<span class="price-num" dir="ltr" data-price-val="{pkey}">{esc_text(fmt_price_str(pkey))}</span>{esc_text(pi["suffix"])}'
                    pnode.raw_html = f'<div class="product-price-row"><span class="product-price-label">{esc_text(pi["label"])}</span><span class="product-price-val">{val_html}</span></div><div class="product-price-note">{esc_text(pi["note"])}</div>'
                    body_div.children.insert(idx, pnode)
                    body_div.children.insert(idx + 1, "\n              ")
                    break

    # 1.4 index.html -> Upgrade H1 with core product + China factory keywords & add visible price strip (non-ZH only)
    if page == "index.html":
        hero_h1 = find_first(root_node, lambda n: n.tag == "h1")
        if hero_h1 and lang_code in SEO_11.get("homepage_h1", {}):
            hero_h1.children = [SEO_11["homepage_h1"][lang_code]]
        if lang_code != "zh" and lang_code in SEO_11.get("hero_price_strip", {}):
            hero_content = find_first(root_node, lambda n: n.tag == "div" and "hero-content" in (n.get_attr("class") or "").split())
            if hero_content:
                for idx, ch in enumerate(hero_content.children):
                    if isinstance(ch, Node) and ch.tag == "div" and "hero-actions" in (ch.get_attr("class") or "").split():
                        strip = Node("div", [("class", "hero-price-strip")])
                        strip.raw_html = f'<span class="hero-price-strip-dot" aria-hidden="true"></span><span>{esc_text(SEO_11["hero_price_strip"][lang_code])}</span>'
                        hero_content.children.insert(idx, strip)
                        hero_content.children.insert(idx + 1, "\n          ")
                        break

    # 1.5 index.html -> Showcase BoYuan Complete Brochure Turnkey Auxiliary Lineup (8 real product series)
    if page == "index.html" and main_el:
        main_el.children.extend(["\n", render_boyuan_brochure_aux_section(site_root, lang_code, "section section--surface"), "\n"])

    if page in FLAGSHIP_SPECS:
        fs = FLAGSHIP_SPECS[page]
        pkey = fs["price_key"]
        # Upgrade flagship spec table to official BoYuan brochure specs (Pages 7-21)
        spec_tbl = find_first(root_node, lambda n: n.tag == "table" and "spec-table" in (n.get_attr("class") or "").split())
        brochure_tbl = build_brochure_flagship_table_html(page, lang_code)
        if spec_tbl and brochure_tbl:
            spec_tbl.raw_html = brochure_tbl

        # Upgrade flagship gallery main image & thumbnails to exact real BoYuan brochure cutouts
        flagship_gal = {
            "products/mold-temperature-controller.html": [
                ("mtc-water.jpg", "BoYuan BY-6KW–12KW Water/Oil MTC"),
                ("mtc-dual.jpg", "BoYuan Dual-Zone Independent MTC"),
                ("mtc-studio.jpg", "BoYuan Single & Dual MTC Lineup"),
                ("factory-line.jpg", "BoYuan Huizhou Assembly Workshop"),
            ],
            "products/industrial-chiller.html": [
                ("chiller-air.jpg", "BoYuan 1–60HP Air-Cooled Box Chillers"),
                ("chiller-blue.jpg", "BoYuan 3–60HP Water-Cooled Box Chiller"),
                ("chiller-screw-water.jpg", "BoYuan 40–280HP Water-Cooled Screw Chiller"),
                ("chiller-screw-air.jpg", "BoYuan 40–280HP Air-Cooled Screw Chiller"),
            ],
            "products/plastic-granulator.html": [
                ("granulator-heavy.jpg", "BoYuan BY-180–1000 Powerful Plastic Granulator"),
                ("granulator-main.jpg", "BoYuan BY-MS Slow-Speed Beside-Press Granulator"),
                ("granulator-silent.jpg", "BoYuan BYLS 65dB Low-Speed Silent Granulator"),
                ("granulator-blades.jpg", "BoYuan SKD-11 / 9CrSi Hardened Rotor Blades"),
            ],
        }
        if page in flagship_gal:
            gal = flagship_gal[page]
            main_img = find_first(root_node, lambda n: n.tag == "img" and n.get_attr("id") == "pdMainImg")
            if main_img:
                main_img.set_attr("src", f"{site_root}assets/images/{gal[0][0]}")
                main_img.set_attr("alt", gal[0][1])
            thumbs_div = find_first(root_node, lambda n: n.tag == "div" and "pd-thumbs" in (n.get_attr("class") or "").split())
            if thumbs_div:
                btns = []
                for idx_g, (im_fn, im_alt) in enumerate(gal):
                    act = " active" if idx_g == 0 else ""
                    src_rel = f"{site_root}assets/images/{im_fn}"
                    btns.append(f'<button type="button" class="pd-thumb{act}" data-src="{esc_attr(src_rel + IMG_V)}">{picture_html(site_root, im_fn, im_alt)}</button>')
                thumbs_div.raw_html = "\n            " + "\n            ".join(btns) + "\n          "

        pd_grid = find_first(root_node, lambda n: n.tag == "div" and "pd-grid" in (n.get_attr("class") or "").split())
        if pd_grid and lang_code != "zh":
            for col in pd_grid.children:
                if not isinstance(col, Node): continue
                for idx, ch in enumerate(col.children):
                    if isinstance(ch, Node) and ch.tag == "div" and "pd-metrics" in (ch.get_attr("class") or "").split():
                        pnode = Node("div", [("class", "pd-price-card")])
                        pi = PRICE_I18N.get(lang_code, PRICE_I18N["en"])
                        val_html = f'{esc_text(pi["prefix"])}<span class="price-num" dir="ltr" data-price-val="{pkey}">{esc_text(fmt_price_str(pkey))}</span>{esc_text(pi["suffix"])}'
                        pnode.raw_html = f'<div class="pd-price-main"><span class="pd-price-label">{esc_text(pi["label"])}</span><span class="pd-price-val">{val_html}</span></div><div class="pd-price-note">{esc_text(pi["note"])}</div>'
                        col.children.insert(idx, pnode)
                        col.children.insert(idx + 1, "\n\n          ")
                        break

        # Append Specialized Sub-Models + Dedicated Flagship FAQs + Related Guides into <main>
        if main_el:
            sub_slugs = [p["slug"] for p in B1_MASTER["products"] if p["category_key"] == fs["category_key"]]
            sub_sec = Node("section", [("class", "section")])
            sub_sec.raw_html = f'''
      <div class="container">
        <div class="section-head">
          <div>
            <span class="kicker">{esc_text(tr("Products", lang_code))}</span>
            <h2 class="h2">{esc_text(tr("Specialized Sub-Models in This Series", lang_code))}</h2>
            <p class="muted" style="margin-top:8px;">{esc_text(tr("Explore dedicated models engineered for specific temperatures, cooling environments, and material recycling tasks.", lang_code))}</p>
          </div>
          <a href="index.html#submodels" class="text-link">{esc_text(tr("All 20 Models", lang_code))} →</a>
        </div>
        <div class="submodel-grid">
{render_submodel_cards_html(sub_slugs, lang_code, site_root, "")}
        </div>
      </div>
    '''
            faq_sec = Node("section", [("class", "section section--surface")])
            faqs = B1_MASTER["flagship_faqs"][page]
            faq_items = "\n".join(
                f'          <details class="faq-item"><summary><span>{esc_text(tr(f["q"], lang_code))}</span><span class="faq-plus">+</span></summary><p>{esc_text(tr(f["a"], lang_code))}</p></details>'
                for f in faqs
            )
            faq_sec.raw_html = f'''
      <div class="container">
        <div class="section-head">
          <div>
            <span class="kicker">{esc_text(tr("Frequently Asked Questions", lang_code))}</span>
            <h2 class="h2">{esc_text(tr("Buyer & Engineering FAQ", lang_code))}</h2>
          </div>
        </div>
        <div class="faq-list">
{faq_items}
        </div>
      </div>
    '''
            guide_sec = Node("section", [("class", "section")])
            guide_sec.raw_html = f'''
      <div class="container">
        <div class="section-head">
          <div>
            <span class="kicker">{esc_text(tr("Technical Guides", lang_code))}</span>
            <h2 class="h2">{esc_text(tr("Related Engineering Guides", lang_code))}</h2>
          </div>
          <a href="../resources/index.html" class="text-link">{esc_text(tr("All guides", lang_code))} →</a>
        </div>
        <div class="related-grid">
{render_related_guides_cards(fs["related_guides"], lang_code, "../resources/")}
        </div>
      </div>
    '''
            main_el.children.extend(["\n", sub_sec, "\n", faq_sec, "\n", guide_sec, "\n"])

    # 2. LP pages price pill (skip on Chinese interface)
    lp_map = {
        "lp/mold-temperature-controller.html": "mtc",
        "lp/industrial-chiller.html": "chiller",
        "lp/plastic-granulator.html": "granulator",
    }
    if lang_code != "zh" and page in lp_map:
        pkey = lp_map[page]
        lp_grid = find_first(root_node, lambda n: n.tag == "div" and "lp-hero-grid" in (n.get_attr("class") or "").split())
        if lp_grid:
            for col in lp_grid.children:
                if not isinstance(col, Node): continue
                for idx, ch in enumerate(col.children):
                    if isinstance(ch, Node) and ch.tag == "div" and "hero-actions" in (ch.get_attr("class") or "").split():
                        pnode = Node("div", [("class", "lp-price-pill")])
                        pi = PRICE_I18N.get(lang_code, PRICE_I18N["en"])
                        val_html = f'{esc_text(pi["prefix"])}<span class="price-num" dir="ltr" data-price-val="{pkey}">{esc_text(fmt_price_str(pkey))}</span>{esc_text(pi["suffix"])}'
                        pnode.raw_html = f'<div class="lp-price-row"><span class="lp-price-label">{esc_text(pi["label"])}</span><span class="lp-price-val">{val_html}</span></div><div class="lp-price-note">{esc_text(pi["note"])}</div>'
                        col.children.insert(idx, pnode)
                        col.children.insert(idx + 1, "\n          ")
                        break

    # 3. products/index.html -> Append 20 Specialized Sub-Models Catalog with Filter Tabs!
    if page == "products/index.html" and main_el:
        all_slugs = [p["slug"] for p in B1_MASTER["products"]]
        sec = Node("section", [("id", "submodels"), ("class", "section section--surface")])
        sec.raw_html = f'''
      <div class="container">
        <div class="section-head">
          <div>
            <span class="kicker">{esc_text(tr("Products", lang_code))}</span>
            <h2 class="h2">{esc_text(tr("Specialized Series & Models (20 Configurations)", lang_code))}</h2>
            <p class="muted" style="margin-top:8px;">{esc_text(tr("Filter by equipment type to inspect detailed specifications, engineering options, and starting factory prices.", lang_code))}</p>
          </div>
        </div>
        <div class="filter-bar" data-filter-group="submodels">
          <button type="button" class="filter-pill active" data-filter="all">{esc_text(tr("All 20 Models", lang_code))}</button>
          <button type="button" class="filter-pill" data-filter="mtc">{esc_text(tr("Mold Temp Controllers (8)", lang_code))}</button>
          <button type="button" class="filter-pill" data-filter="chiller">{esc_text(tr("Industrial Chillers (6)", lang_code))}</button>
          <button type="button" class="filter-pill" data-filter="granulator">{esc_text(tr("Plastic Granulators (6)", lang_code))}</button>
        </div>
        <div class="submodel-grid">
{render_submodel_cards_html(all_slugs, lang_code, site_root, "", filter_group="submodels")}
        </div>
      </div>
    '''
        main_el.children.extend(["\n", sec, "\n", render_boyuan_brochure_aux_section(site_root, lang_code, "section"), "\n"])

    # 4. resources/index.html -> Build the complete guide directory with category filters.
    if page == "resources/index.html" and main_el:
        cat_to_key = {
            "MOLD TEMP CONTROL": "mtc",
            "INDUSTRIAL CHILLERS": "chiller",
            "PLASTIC GRANULATORS": "granulator",
            "PLANT ENGINEERING": "plant",
        }
        cards = []
        # Guide 01 first
        cards.append(f'''          <article class="case-card" data-filter-item="guides" data-cat="mtc">
            <div>
              <div class="case-top"><span>{esc_text(tr("MOLD TEMP CONTROL", lang_code))}</span><span>GUIDE 01</span></div>
              <h2 class="h3" style="margin-top:14px;"><a href="water-vs-oil-mtc-guide.html">{esc_text(tr(GUIDE_01_META["h1"], lang_code))}</a></h2>
              <p>{esc_text(tr(GUIDE_01_META["card_summary"], lang_code))}</p>
            </div>
            <div class="case-equip"><a href="water-vs-oil-mtc-guide.html" class="text-link">{esc_text(tr("Read Full Guide →", lang_code))}</a></div>
          </article>''')
        for g in B1_MASTER["guides"]:
            ckey = cat_to_key.get(g["category_tag"], "plant")
            cards.append(f'''          <article class="case-card" data-filter-item="guides" data-cat="{ckey}">
            <div>
              <div class="case-top"><span>{esc_text(tr(g["category_tag"], lang_code))}</span><span>{esc_text(tr(g["guide_num"], lang_code))}</span></div>
              <h2 class="h3" style="margin-top:14px;"><a href="{g["slug"]}.html">{esc_text(tr(g["h1"], lang_code))}</a></h2>
              <p>{esc_text(tr(g["card_summary"], lang_code))}</p>
            </div>
            <div class="case-equip"><a href="{g["slug"]}.html" class="text-link">{esc_text(tr("Read Full Guide →", lang_code))}</a></div>
          </article>''')
        main_el.raw_html = f'''
    <section class="section">
      <div class="container">
        <div class="section-head">
          <div>
            <span class="kicker">{esc_text(tr("Technical Guides", lang_code))}</span>
            <h2 class="h2">{esc_text(tr("Engineering Knowledge Base (16 Technical Guides)", lang_code).replace("16", str(GUIDE_COUNT)))}</h2>
            <p class="muted" style="margin-top:8px;">{esc_text(tr("Practical engineering formulas, model comparisons, and alarm troubleshooting checklists written for plant managers and equipment buyers.", lang_code))}</p>
          </div>
        </div>
        <div class="filter-bar" data-filter-group="guides">
          <button type="button" class="filter-pill active" data-filter="all">{esc_text(tr("All guides", lang_code))}</button>
          <button type="button" class="filter-pill" data-filter="mtc">{esc_text(tr("Mold Temp Control", lang_code))}</button>
          <button type="button" class="filter-pill" data-filter="chiller">{esc_text(tr("Industrial Chillers", lang_code))}</button>
          <button type="button" class="filter-pill" data-filter="granulator">{esc_text(tr("Plastic Granulators", lang_code))}</button>
          <button type="button" class="filter-pill" data-filter="plant">{esc_text(tr("Plant Engineering", lang_code))}</button>
        </div>
        <div class="cases-grid" style="margin-top:0;">
{chr(10).join(cards)}
        </div>
      </div>
    </section>
  '''

    # 5. resources/water-vs-oil-mtc-guide.html -> Append internal links to MTC sub-models & related guides
    if page == "resources/water-vs-oil-mtc-guide.html" and main_el:
        rel_prod = Node("section", [("class", "section section--surface")])
        rel_prod.raw_html = f'''
      <div class="container">
        <div class="section-head">
          <div>
            <span class="kicker">{esc_text(tr("Products", lang_code))}</span>
            <h2 class="h2">{esc_text(tr("Recommended Equipment for This Process", lang_code))}</h2>
          </div>
          <a href="../products/mold-temperature-controller.html" class="text-link">{esc_text(tr("Mold Temperature Controllers", lang_code))} →</a>
        </div>
        <div class="submodel-grid">
{render_submodel_cards_html(["water-mold-temperature-controller-120c", "high-temp-water-mtc-180c", "high-temp-oil-mtc-300c-350c"], lang_code, site_root, "../products/")}
        </div>
      </div>
    '''
        rel_g = Node("section", [("class", "section")])
        rel_g.raw_html = f'''
      <div class="container">
        <div class="section-head">
          <div>
            <span class="kicker">{esc_text(tr("Technical Guides", lang_code))}</span>
            <h2 class="h2">{esc_text(tr("Related Engineering Guides", lang_code))}</h2>
          </div>
          <a href="index.html" class="text-link">{esc_text(tr("All guides", lang_code))} →</a>
        </div>
        <div class="related-grid">
{render_related_guides_cards(["mtc-heating-power-calculation-guide", "mtc-common-alarms-troubleshooting", "thermal-oil-selection-carbon-prevention"], lang_code, "")}
        </div>
      </div>
    '''
        main_el.children.extend(["\n", rel_prod, "\n", rel_g, "\n"])

    # 6. factory.html -> Inject Real BoYuan Huizhou Factory Facts + Workshop Video Showcase + 6-Slot Factory Photo Gallery!
    if page == "factory.html" and main_el and B3_MASTER:
        is_zh_lang = (lang_code == "zh")
        by_kicker = "博远制冷设备 · 惠州源头工厂" if is_zh_lang else "BOYUAN REFRIGERATION · HUIZHOU MANUFACTURING BASE"
        by_h2 = "35,000㎡ 现代化厂房 · 3,600 台注塑辅机现货 24 小时发货" if is_zh_lang else "35,000 m² Huizhou Plant · 3,600 Units In-Stock for 24h Dispatch"
        by_sub = (
            "博远制冷设备坐落于广东省惠州市仲恺高新区沥林镇科创大道9号（2号厂房）5楼，拥有 20 年行业制造经验与 200 余名专业技术人员，日产能 200 台、年产量超 15,000 台，配备 5,000㎡ 智能成品仓库。"
            if is_zh_lang else
            "Located at 5F, Building 2, No. 9 Kechuang Avenue, Lilin Town, Zhongkai High-tech Zone, Huizhou, Guangdong, BoYuan Refrigeration Equipment brings 20 years of manufacturing expertise, 200+ engineers, 200 units/day output (15,000+ units/year), and a 5,000 m² smart warehouse with 3,600 units ready to ship."
        )
        by_stats = [
            ("35,000㎡", "工厂占地面积" if is_zh_lang else "Factory Area"),
            ("15,000+", "年生产能力（台）" if is_zh_lang else "Annual Output (Units)"),
            ("3,600", "现货库存 · 24h发货" if is_zh_lang else "Spot Stock · 24h Ship"),
            ("200+", "专业技术人员 · 20年经验" if is_zh_lang else "Engineers · 20 Yrs Exp"),
        ]
        by_series = [
            ("BY-6KW ~ 48KW", "模具恒温机 / 双温模温机" if is_zh_lang else "Mold Temp Controllers (120°C Water / 180–350°C Oil & Dual-Zone)"),
            ("1HP ~ 280HP", "风冷/水冷/螺杆/激光冷水机" if is_zh_lang else "Air/Water-Cooled, Hanbell/Fusheng Screw & Laser Chillers"),
            ("BY-180 ~ 1000", "强力/慢速/中速/65dB静音粉碎机" if is_zh_lang else "Heavy, Slow-Edge (40rpm), Medium & 65dB Silent Granulators"),
            ("5 ~ 5000kg", "三机一体除湿/欧化/变频干燥机" if is_zh_lang else "3-in-1 Dehumidifying (-40°C Dew Point), European & VFD Dryers"),
            ("300G ~ 900G", "真空吸料机 / 螺杆色母机 / 搅拌机" if is_zh_lang else "Vacuum Loaders, ±0.2g Screw Color Dosers & Industrial Mixers"),
            ("5-Axis Servo", "液冷节能空调 & 五轴注塑机械手" if is_zh_lang else "Liquid-Cooled Energy-Saving A/C (30-40% Savings) & 5-Axis Robots"),
        ]
        stats_html = "".join(f'<div class="comp-box"><span>{esc_text(s[1])}</span><strong>{esc_text(s[0])}</strong></div>' for s in by_stats)
        series_html = "".join(f'<div class="guarantee-card"><div class="guarantee-icon" style="width:auto;padding:0 10px;font-size:0.74rem;">{esc_text(s[0])}</div><h3 style="margin-top:8px;">{esc_text(s[1])}</h3></div>' for s in by_series)
        by_sec = Node("section", [("class", "section section--surface")])
        by_sec.raw_html = f'''
      <div class="container">
        <span class="kicker">{esc_text(by_kicker)}</span>
        <h2 class="h2" style="margin-top:6px;">{esc_text(by_h2)}</h2>
        <p class="muted" style="margin-top:10px;max-width:860px;line-height:1.7;">{esc_text(by_sub)}</p>
        <div class="comp-grid" style="margin-top:20px;">{stats_html}</div>
        <div class="workshop-gallery" style="margin-top:22px;">
          <article class="workshop-photo-card">
            <div class="workshop-photo-stage">{picture_html(site_root, "gallery-building.jpg", "BoYuan Huizhou Manufacturing Base")}</div>
            <div class="workshop-photo-body"><h3>{"惠州仲恺高新区 35,000㎡ 现代化厂房" if is_zh_lang else "35,000 m² Huizhou Manufacturing HQ"}</h3><p>{"广东省惠州市仲恺高新区沥林镇科创大道9号（2号厂房）5楼" if is_zh_lang else "5F, Building 2, No. 9 Kechuang Ave, Zhongkai High-tech Zone, Huizhou"}</p></div>
          </article>
          <article class="workshop-photo-card">
            <div class="workshop-photo-stage">{picture_html(site_root, "gallery-crusher-line.jpg", "BoYuan Granulator & Auxiliary Assembly Line")}</div>
            <div class="workshop-photo-body"><h3>{"机边粉碎机与辅机总装产线" if is_zh_lang else "Granulator & Auxiliary Assembly Floor"}</h3><p>{"200余名专业技术人员 + 精密自动化设备，日产能高达 200 台" if is_zh_lang else "200+ skilled technicians and precision assembly yielding 200 units/day"}</p></div>
          </article>
          <article class="workshop-photo-card">
            <div class="workshop-photo-stage">{picture_html(site_root, "gallery-granulators-stock.jpg", "BoYuan Ready-to-Ship Wrapped Stock")}</div>
            <div class="workshop-photo-body"><h3>{"5,000㎡ 成品仓储 · 3,600 台现货直发" if is_zh_lang else "5,000 m² Smart Warehouse · 3,600 Units In-Stock"}</h3><p>{"常规机型现货储备，极速响应订单，支持 24 小时快速发货" if is_zh_lang else "Standard models wrapped and ready for 24-hour dispatch worldwide"}</p></div>
          </article>
        </div>
        <div class="guarantee-grid" style="margin-top:22px;">{series_html}</div>
      </div>
    '''
        v_sec, g_sec, v_modal = render_workshop_media_nodes(lang_code, site_root, video_key="mtcDemo", video1_title=B3_MASTER["lps"]["lp/mold-temperature-controller.html"]["video_slot1_title"], video1_desc=B3_MASTER["lps"]["lp/mold-temperature-controller.html"]["video_slot1_desc"], wa_msg=B3_MASTER["lps"]["lp/mold-temperature-controller.html"]["wa_msg"])
        main_el.children.extend(["\n", by_sec, "\n", v_sec, "\n", g_sec, "\n", render_boyuan_brochure_aux_section(site_root, lang_code, "section"), "\n"])
        body_el = find_first(root_node, lambda n: n.tag == "body")
        if body_el and not find_first(body_el, lambda n: n.get_attr("id") == "videoModal"):
            body_el.children.extend(["\n", v_modal, "\n"])

    # 7. contact.html -> Pure WeChat QR + Huizhou Factory Contact on Chinese interface (no WhatsApp, no form)!
    if page == "contact.html" and lang_code == "zh" and main_el:
        c_grid = find_first(main_el, lambda n: n.tag == "div" and "contact-grid" in (n.get_attr("class") or "").split())
        if c_grid:
            c_grid.raw_html = f'''
      <div>
        <div class="pillar" style="margin-bottom:16px;">
          <div class="pillar-num">最快对接通道 · 惠州源头工厂</div>
          <h3>微信扫码直连技术工程师</h3>
          <p>直接发送您的模具尺寸、工艺温度、注塑机吨位或现场照片，工程师为您免费选型、出方案并支持车间实时视频验厂。</p>
          <button type="button" data-quote="微信扫码联系博远惠州工厂" class="btn btn-wechat btn-sm" style="margin-top:14px;">点击放大微信二维码</button>
        </div>
        <div class="pillar" style="margin-bottom:16px;">
          <div class="pillar-num">工厂服务热线</div>
          <h3>销售与选型咨询电话</h3>
          <p><a href="tel:+8615818313531" style="color:var(--eng-blue);font-weight:700;font-size:1.05rem;">158-1831-3531</a></p>
        </div>
        <div class="pillar">
          <div class="pillar-num">35,000㎡ 现代化生产基地</div>
          <h3>惠州工厂地址（欢迎实地考察）</h3>
          <p data-address-display>广东省惠州市仲恺高新区沥林镇科创大道9号（2号厂房）5楼</p>
        </div>
      </div>

      {zh_wechat_panel_html(site_root, heading="微信扫一扫 · 添加博远源头工厂", sub="无需填写繁琐表单，微信扫码直接获取 2026 电子画册、选型建议与出厂报价。")}
    '''

    # 7b. index.html & contact.html (all 10 non-Chinese languages) -> Append LINE QR + Zalo QR/ID + Official Facebook showcase
    if page in ("index.html", "contact.html") and lang_code != "zh" and main_el:
        c_grid = find_first(main_el, lambda n: n.tag == "div" and "contact-grid" in (n.get_attr("class") or "").split())
        if c_grid:
            left_col = next((c for c in c_grid.children if isinstance(c, Node) and c.tag == "div"), None)
            if left_col:
                soc_node = Node("root")
                soc_node.children = ["\n        ", intl_social_showcase_html(site_root, lang_code), "\n      "]
                left_col.children.append(soc_node)

def render_workshop_media_nodes(lang_code, site_root, video_key, video1_title, video1_desc, wa_msg):
    sh = B3_MASTER["shared"]
    play_svg = '<svg width="22" height="22" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg>'
    v_sec = Node("section", [("class", "section")])
    live_cta_btn = (
        '<button type="button" data-quote="预约车间实时视频验厂" class="btn btn-wechat btn-sm">微信扫码预约视频验厂</button>'
        if lang_code == "zh" else
        f'<a data-wa-msg="{esc_attr(tr(wa_msg, lang_code))}" class="btn btn-wa btn-sm">{esc_text(tr(sh["video_live_cta"], lang_code))}</a>'
    )
    v_sec.raw_html = f'''
      <div class="container">
        <div class="section-head">
          <div>
            <span class="kicker">{esc_text(tr(sh["video_kicker"], lang_code))}</span>
            <h2 class="h2">{esc_text(tr(sh["video_h2"], lang_code))}</h2>
            <p class="muted" style="margin-top:8px;max-width:740px;">{esc_text(tr(sh["video_sub"], lang_code))}</p>
          </div>
          {live_cta_btn}
        </div>
        <div class="video-grid--reel">
          <article class="video-card" data-video-slot="{video_key}">
            <div class="video-stage">
              {picture_html(site_root, "workshop-site2.jpg", tr(video1_title, lang_code))}
              <button type="button" class="video-overlay" data-play-slot="1" aria-label="{esc_attr(tr(sh['video_play_cta'], lang_code))}">
                <span class="video-play-btn">{play_svg}</span>
                <span class="video-play-label">{esc_text(tr(sh["video_play_cta"], lang_code))}</span>
              </button>
            </div>
            <div class="video-body">
              <div class="video-tag">{esc_text(tr(sh["video_slot1_tag"], lang_code))}</div>
              <h3>{esc_text(tr(video1_title, lang_code))}</h3>
              <p>{esc_text(tr(video1_desc, lang_code))}</p>
            </div>
          </article>
          <article class="video-card" data-video-slot="factoryTour">
            <div class="video-stage">
              {picture_html(site_root, "factory-line.jpg", tr(sh["video_slot2_title"], lang_code))}
              <button type="button" class="video-overlay" data-play-slot="1" aria-label="{esc_attr(tr(sh['video_play_cta'], lang_code))}">
                <span class="video-play-btn">{play_svg}</span>
                <span class="video-play-label">{esc_text(tr(sh["video_play_cta"], lang_code))}</span>
              </button>
            </div>
            <div class="video-body">
              <div class="video-tag">{esc_text(tr(sh["video_slot2_tag"], lang_code))}</div>
              <h3>{esc_text(tr(sh["video_slot2_title"], lang_code))}</h3>
              <p>{esc_text(tr(sh["video_slot2_desc"], lang_code))}</p>
            </div>
          </article>
          <article class="video-card video-card--reel" data-video-slot="verticalShort">
            <div class="video-stage">
              {picture_html(site_root, "workshop-hero.jpg", mc("reel_title", lang_code))}
              <button type="button" class="video-overlay" data-play-slot="1" aria-label="{esc_attr(tr(sh['video_play_cta'], lang_code))}">
                <span class="video-play-btn">{play_svg}</span>
                <span class="video-play-label">{esc_text(tr(sh["video_play_cta"], lang_code))}</span>
              </button>
            </div>
            <div class="video-body">
              <div class="video-tag">{esc_text(mc("reel_tag", lang_code))}</div>
              <h3>{esc_text(mc("reel_title", lang_code))}</h3>
              <p>{esc_text(mc("reel_desc", lang_code))}</p>
            </div>
          </article>
        </div>
      </div>
    '''

    gal_cards = []
    for item in sh["gallery_items"]:
        gal_cards.append(f'''          <article class="workshop-photo-card">
            <div class="workshop-photo-stage">
              {picture_html(site_root, item["img"], tr(item["title"], lang_code))}
              <span class="workshop-photo-tag">{esc_text(tr(item["tag"], lang_code))}</span>
            </div>
            <div class="workshop-photo-body">
              <h3>{esc_text(tr(item["title"], lang_code))}</h3>
              <p>{esc_text(tr(item["desc"], lang_code))}</p>
            </div>
          </article>''')

    g_sec = Node("section", [("class", "section section--surface")])
    g_sec.raw_html = f'''
      <div class="container">
        <div class="section-head">
          <div>
            <span class="kicker">{esc_text(tr(sh["gallery_kicker"], lang_code))}</span>
            <h2 class="h2">{esc_text(tr(sh["gallery_h2"], lang_code))}</h2>
            <p class="muted" style="margin-top:8px;">{esc_text(tr(sh["gallery_sub"], lang_code))}</p>
          </div>
        </div>
        <div class="workshop-gallery">
{chr(10).join(gal_cards)}
        </div>
      </div>
    '''

    v_modal = Node("div", [("id", "videoModal"), ("class", "modal-backdrop"), ("role", "dialog"), ("aria-modal", "true"), ("aria-label", tr(sh["video_modal_title"], lang_code))])
    if lang_code == "zh":
        v_modal.raw_html = f'''
    <div class="modal-dialog" style="max-width:460px;padding:0;overflow:hidden;text-align:center;">
      <div style="display:flex;justify-content:space-between;align-items:center;padding:14px 20px;background:var(--navy);color:var(--white);">
        <span class="mono text-xs" style="letter-spacing:0.06em;">博远惠州车间 · 实时视频验厂</span>
        <button type="button" class="modal-close" style="position:static;color:#CBD5E1;" aria-label="关闭">×</button>
      </div>
      <div style="padding:24px 22px;background:#FFFFFF;">
        <h3 style="color:var(--navy);font-size:1.05rem;">微信扫码预约车间实时视频连线</h3>
        <p class="text-xs muted" style="margin:8px 0 14px;line-height:1.6;">打开微信扫一扫（手机长按识别），工程师带您实时视频看 35,000㎡ 惠州车间装配线与 3,600 台现货仓库。</p>
        <div class="wechat-panel-qr" style="width:190px;margin:0 auto 12px;">
          <picture><source srcset="{site_root}assets/images/wechat-qr.webp" type="image/webp"><img src="{site_root}assets/images/wechat-qr.jpg" alt="微信扫码预约博远视频验厂" width="640" height="816" decoding="async"></picture>
        </div>
        <div class="wechat-panel-tel">服务热线：<a href="tel:+8615818313531">158-1831-3531</a></div>
      </div>
    </div>
  '''
    else:
        v_modal.raw_html = f'''
    <div class="modal-dialog" style="max-width:580px;padding:0;overflow:hidden;">
      <div style="display:flex;justify-content:space-between;align-items:center;padding:14px 20px;background:var(--navy);color:var(--white);">
        <span class="mono text-xs" style="letter-spacing:0.06em;">{esc_text(tr(sh["video_modal_title"], lang_code))}</span>
        <button type="button" class="modal-close" style="position:static;color:#CBD5E1;" aria-label="Close">×</button>
      </div>
      <div style="position:relative;background:#081E38;">
        {picture_html(site_root, "workshop-site2.jpg", tr(sh["video_modal_title"], lang_code), extra_attrs='style="width:100%;height:260px;object-fit:cover;opacity:0.55;"', is_lcp=True)}
        <div style="position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:24px;text-align:center;color:var(--white);background:rgba(8,30,56,0.52);">
          <h3 style="color:var(--white);font-size:1.1rem;">{esc_text(tr(sh["video_live_cta"], lang_code))}</h3>
          <p class="text-xs" style="max-width:440px;color:#E2E8F0;margin:10px 0 18px;line-height:1.6;">{esc_text(tr(sh["video_modal_note"], lang_code))}</p>
          <a data-wa-msg="{esc_attr(tr(wa_msg, lang_code))}" class="btn btn-wa btn-sm">{esc_text(tr(sh["video_modal_wa"], lang_code))}</a>
        </div>
      </div>
    </div>
  '''
    return v_sec, g_sec, v_modal

def build_lp_page(page, lang_info):
    lang_code = lang_info["code"]
    is_zh = (lang_code == "zh")
    depth = page_depth(lang_code, page)
    site_root = "../" * depth
    sh = B3_MASTER["shared"]
    lp = B3_MASTER["lps"][page]
    en_href = clean_rel_href(site_root, "en", page)
    zh_href = clean_rel_href(site_root, "zh", page)
    en_cls = 'lang-switch-btn active" aria-current="page' if lang_code == "en" else "lang-switch-btn"
    zh_cls = 'lang-switch-btn active" aria-current="page' if lang_code == "zh" else "lang-switch-btn"

    en_lp_titles = {
        "lp/mold-temperature-controller.html": "Mold Temp Controller 180°C/350°C Direct | BoYuan",
        "lp/industrial-chiller.html": "Industrial Chiller 1–280HP (48°C Rated) | BoYuan",
        "lp/plastic-granulator.html": "Plastic Granulator & Crusher 50–1500kg/h | BoYuan",
    }
    title = en_lp_titles[page] if (lang_code == "en" and page in en_lp_titles) else tr(lp["seo_title"], lang_code)
    meta_desc = tr(lp["lead"], lang_code)
    head_html = build_head_html(lang_info, page, title, meta_desc, lp["hero_img"], "website", None, lcp_preload_img=lp["hero_img"], is_lp=True)
    dir_attr = ' dir="rtl"' if lang_info["dir"] == "rtl" else ""

    g_icons = ["▶", "✓", "★", "48h"]
    guarantee_cards = "\n          ".join(
        f'<div class="guarantee-card"><div class="guarantee-icon">{g_icons[i]}</div><h3>{esc_text(tr(g["title"], lang_code))}</h3><p>{esc_text(tr(g["desc"], lang_code))}</p></div>'
        for i, g in enumerate(sh["guarantees"])
    )
    comp_cards = "\n          ".join(
        f'<div class="comp-box"><span>{esc_text(tr(c[0], lang_code))}</span><strong>{esc_text(tr(c[1], lang_code))}</strong></div>'
        for c in lp["components"]
    )
    lbl_model = esc_attr(tr(sh["table_col_model"], lang_code))
    lbl_fit = esc_attr(tr(sh["table_col_fit"], lang_code))
    lbl_spec = esc_attr(tr(sh["table_col_spec"], lang_code))
    lbl_act = esc_attr(tr(sh["table_col_action"], lang_code))
    model_rows = "\n              ".join(
        f'<tr><td data-label="{lbl_model}"><strong>{esc_text(tr(r[0], lang_code))}</strong></td>'
        f'<td data-label="{lbl_fit}">{esc_text(tr(r[1], lang_code))}</td>'
        f'<td data-label="{lbl_spec}">{esc_text(tr(r[2], lang_code))}</td>'
        + (
            f'<td data-label="{lbl_act}"><button type="button" class="btn btn-wechat btn-sm" data-quote="{esc_attr(tr(r[3], lang_code))}">微信扫码报价</button></td></tr>'
            if is_zh else
            f'<td data-label="{lbl_act}"><button type="button" class="btn btn-primary btn-sm" data-lp-model="{esc_attr(tr(r[3], lang_code))}">{esc_text(tr(sh["models_cta"], lang_code))}</button></td></tr>'
        )
        for r in lp["models_rows"]
    )
    opt_html = "\n                ".join(f'<option>{esc_text(tr(o, lang_code))}</option>' for o in lp["form_options"])

    is_chiller_lp = "chiller" in page
    calc_href = "../tools/chiller-sizing-calculator.html" if is_chiller_lp else "../tools/mtc-power-calculator.html"
    calc_label = mc("tools_calc_chiller", lang_code) if is_chiller_lp else mc("tools_calc_mtc", lang_code)

    v_sec, g_sec, v_modal = render_workshop_media_nodes(
        lang_code, site_root,
        video_key=lp["video_key"],
        video1_title=lp["video_slot1_title"],
        video1_desc=lp["video_slot1_desc"],
        wa_msg=lp["wa_msg"]
    )

    scripts = [f'{site_root}assets/js/site-config.js?v=20261224']
    if lang_code not in ("en", "zh"):
        scripts.append(f'{site_root}assets/js/locales/{lang_code}.js' + ('?v=20261226' if lang_code == 'ko' else ''))
    scripts.extend([f'{site_root}assets/js/i18n.js?v=20261224', f'{site_root}assets/js/main.js?v=20261226'])
    script_tags = "\n  ".join(f'<script src="{esc_attr(s)}" defer></script>' for s in scripts)

    if is_zh:
        lp_header_cta = f'<button type="button" data-quote="{esc_attr(tr(lp["h1"], lang_code))}" class="btn btn-wechat btn-sm">微信扫码咨询</button>'
        lp_hero_ctas = f'''          <div class="hero-actions">
            <button type="button" data-quote="{esc_attr(tr(lp['h1'], lang_code))}" class="btn btn-wechat btn-lg">微信扫码获取出厂价</button>
          </div>'''
        lp_fast_strip_html = f'''    <section class="lp-fast-strip" aria-label="微信扫码快速对接">
      <div class="container lp-fast-inner">
        <div class="lp-fast-copy">
          <span class="lp-fast-badge"><span class="live-dot"></span>无需填表 · 微信扫码直连惠州源头工厂</span>
          <h2>打开微信扫一扫，直接获取 2026 出厂价目表与免费选型</h2>
        </div>
        <div style="display:flex;flex-wrap:wrap;gap:10px;align-items:center;">
          <button type="button" data-quote="{esc_attr(tr(lp['h1'], lang_code))}" class="btn btn-wechat">立即扫码加微信 →</button>
          <a href="tel:+8615818313531" class="btn btn-outline">电话：158-1831-3531</a>
        </div>
      </div>
    </section>'''
        lp_bottom_cta_row = '''          <div class="lp-cta-row">
            <a href="tel:+8615818313531" class="btn btn-primary btn-lg">拨打服务热线 158-1831-3531</a>
          </div>'''
        lp_right_card_html = zh_wechat_panel_html(site_root, heading="微信扫一扫 · 博远源头工厂直连报价", sub="无需填写表单，微信扫码直接发模具参数或预约实时视频验厂。")
        lp_mobile_bar_html = f'''  <div class="mobile-bar">
    <button type="button" data-quote="{esc_attr(tr(lp['h1'], lang_code))}" class="btn btn-wechat btn-sm">微信扫码报价</button>
    <a href="tel:+8615818313531" class="btn btn-primary btn-sm">电话 158-1831-3531</a>
  </div>'''
        lp_extra_modal = "\n" + zh_wechat_quote_modal_html(site_root)
        lp_footer_social = ""
    else:
        lp_header_cta = f'<a data-wa-msg="{esc_attr(tr(lp["wa_msg"], lang_code))}" class="btn btn-wa btn-sm">{esc_text(tr(sh["wa_online"], lang_code))}</a>'
        lp_hero_ctas = f'''          <div class="hero-actions">
            <a data-wa-msg="{esc_attr(tr(lp['wa_msg'], lang_code))}" class="btn btn-wa btn-lg">{esc_text(tr(sh["wa_chat_price"], lang_code))}</a>
            <a href="#lp-form" class="btn btn-primary btn-lg">{esc_text(tr(sh["btn_price_list"], lang_code))}</a>
          </div>'''
        lp_fast_strip_html = f'''    <section class="lp-fast-strip" aria-label="{esc_attr(mc('fast_title', lang_code))}">
      <div class="container lp-fast-inner">
        <div class="lp-fast-copy">
          <span class="lp-fast-badge"><span class="live-dot"></span>{esc_text(mc("fast_badge", lang_code))}</span>
          <h2>{esc_text(mc("fast_title", lang_code))}</h2>
        </div>
        <form class="lp-fast-form lead-form">
          <input type="hidden" name="product" value="{esc_attr(tr(lp['h1'], lang_code))} (Fast Strip)">
          <input type="hidden" name="name" value="Fast Quote Visitor">
          <input name="whatsapp" type="text" required placeholder="{esc_attr(mc('fast_wa_ph', lang_code))}" aria-label="{esc_attr(mc('fast_wa_ph', lang_code))}">
          <select name="message" aria-label="{esc_attr(tr(sh['form_need_label'], lang_code))}">
            {opt_html}
          </select>
          <button type="submit" class="btn btn-primary">{esc_text(mc("fast_btn", lang_code))}</button>
        </form>
      </div>
    </section>'''
        lp_bottom_cta_row = f'''          <div class="lp-cta-row">
            <a data-wa-msg="{esc_attr(tr(lp['wa_msg'], lang_code))}" class="btn btn-wa btn-lg">{esc_text(tr(sh["wa_get_price"], lang_code))}</a>
            <a data-fb-link href="{FB_URL}" target="_blank" rel="noopener noreferrer" class="btn btn-fb btn-lg">{esc_text(mc("fb_btn", lang_code))}</a>
          </div>
          {intl_social_showcase_html(site_root, lang_code)}'''
        lp_right_card_html = f'''        <form class="form-card lead-form">
          <input type="hidden" name="product" value="{esc_attr(tr(lp['h1'], lang_code))}">
          <h3 class="h3">{esc_text(tr(sh["form_title"], lang_code))}</h3>
          <div style="display:grid;gap:12px;margin-top:16px;">
            <div class="field"><label for="lName">{esc_text(tr(sh["form_name_label"], lang_code))}</label><input id="lName" name="name" type="text" required placeholder="{esc_attr(tr(sh['form_name_ph'], lang_code))}"></div>
            <div class="field"><label for="lWa">{esc_text(tr(sh["form_wa_label"], lang_code))}</label><input id="lWa" name="whatsapp" type="text" required placeholder="{esc_attr(tr(sh['form_wa_ph'], lang_code))}"></div>
            <div class="field"><label for="lEmail">{esc_text(mc("form_email_label", lang_code))}</label><input id="lEmail" name="email" type="text" placeholder="{esc_attr(mc('form_email_ph', lang_code))}"></div>
            <div class="field"><label for="lType">{esc_text(tr(sh["form_need_label"], lang_code))}</label>
              <select id="lType" name="message">
                {opt_html}
              </select>
            </div>
            <button type="submit" class="btn btn-primary btn-lg btn-block">{esc_text(tr(sh["form_submit"], lang_code))}</button>
          </div>
        </form>'''
        lp_mobile_bar_html = f'''  <div class="mobile-bar">
    <a data-wa-msg="{esc_attr(tr(lp['wa_msg'], lang_code))}" class="btn btn-wa btn-sm">{esc_text(tr(sh["mobile_wa"], lang_code))}</a>
    <a href="#lp-form" class="btn btn-primary btn-sm">{esc_text(tr(sh["mobile_quote"], lang_code))}</a>
  </div>'''
        lp_extra_modal = ""
        lp_footer_social = f'''
      <div class="footer-langs" style="border-top:0;margin-top:8px;padding-top:6px;">
        <span>Email: <a data-email-display href="mailto:{SITE_EMAIL}">{SITE_EMAIL}</a></span>
        <button type="button" class="footer-qr-btn" data-qr-zoom="whatsapp">WhatsApp QR (<span data-wa-display>{WA_DISPLAY}</span>)</button>
        <button type="button" class="footer-qr-btn" data-qr-zoom="line">LINE QR (ID: <span data-line-id>{LINE_ID}</span>)</button>
        <button type="button" class="footer-qr-btn" data-qr-zoom="zalo">Zalo QR (<span data-zalo-name>{ZALO_NAME}</span> · ID: <span data-zalo-id>{ZALO_ID}</span>)</button>
        <a data-fb-link href="{FB_URL}" target="_blank" rel="noopener noreferrer">Facebook</a>
      </div>'''

    return f'''<!DOCTYPE html>
<html lang="{lang_info["hreflang"]}"{dir_attr}>
{head_html}
<body>
  <header class="lp-header">
    <div class="container lp-header-inner">
      <div class="lp-header-left">
        <div class="lang-switch" role="group" aria-label="Language switch">
          <a href="{esc_attr(zh_href)}" class="{zh_cls}" data-lang-link="zh" hreflang="zh-CN">中文</a>
          <a href="{esc_attr(en_href)}" class="{en_cls}" data-lang-link="en" hreflang="en">EN</a>
        </div>
        <a href="../index.html" class="brand">
          <img src="{site_root}assets/images/logo.png?v=2" alt="BoYuan Logo" class="brand-mark" style="width:34px;height:34px;" width="38" height="38" decoding="async">
          <span class="brand-name" style="color:var(--white);" data-brand-name>BOYUAN</span>
        </a>
      </div>
      {lp_header_cta}
    </div>
  </header>

  <main>
    <section class="lp-hero">
      <div class="container lp-hero-grid">
        <div>
          <span class="kicker kicker--light">{esc_text(tr(lp["kicker"], lang_code))}</span>
          <h1 class="h1">{esc_text(tr(lp["h1"], lang_code))}</h1>
          <p class="hero-lead">{esc_text(tr(lp["lead"], lang_code))}</p>
          {price_block_html("lp", lp["price_key"], lang_code)}
{lp_hero_ctas}
          <div class="hero-meta">
            <span>{esc_text(tr(sh["meta_delivery"], lang_code))}</span>
            <span>{esc_text(tr(sh["meta_voltage"], lang_code))}</span>
            <span>{esc_text(tr(sh["meta_reply"], lang_code))}</span>
          </div>
        </div>
        <div class="lp-hero-img-wrap">
          <div class="lp-hero-img">
            {picture_html(site_root, lp["hero_img"], tr(lp["hero_alt"], lang_code), is_lcp=True)}
          </div>
          <div class="lp-hero-img-caption">
            <span class="live-dot"></span>
            <span>{esc_text(tr(sh["badge_video_inspect"], lang_code))}</span>
          </div>
        </div>
      </div>
    </section>

{lp_fast_strip_html}

    <section class="section section--surface">
      <div class="container">
        <span class="kicker">{esc_text(tr(sh["trust_kicker"], lang_code))}</span>
        <h2 class="h2" style="margin-top:6px;">{esc_text(tr(sh["trust_h2"], lang_code))}</h2>
        <div class="guarantee-grid">
          {guarantee_cards}
        </div>
      </div>
    </section>

{v_sec.serialize()}

{g_sec.serialize()}

    <section class="section">
      <div class="container">
        <div class="section-head">
          <div>
            <span class="kicker">{esc_text(tr(sh["models_kicker"], lang_code))}</span>
            <h2 class="h2">{esc_text(tr(lp["models_h2"], lang_code))}</h2>
          </div>
          <a href="{lp["product_link"]}" class="text-link">{esc_text(tr(sh["view_full_site"], lang_code))}</a>
        </div>
        <div class="table-wrap">
          <table class="spec-table mobile-cards">
            <thead>
              <tr>
                <th>{esc_text(tr(sh["table_col_model"], lang_code))}</th>
                <th>{esc_text(tr(sh["table_col_fit"], lang_code))}</th>
                <th>{esc_text(tr(sh["table_col_spec"], lang_code))}</th>
                <th>{esc_text(tr(sh["table_col_action"], lang_code))}</th>
              </tr>
            </thead>
            <tbody>
              {model_rows}
            </tbody>
          </table>
        </div>

        <div class="lp-tools-bar">
          <div class="lp-tools-bar-text">
            <strong>{esc_text(mc("tools_title", lang_code))}</strong>
            <span>{esc_text(mc("tools_sub", lang_code))}</span>
          </div>
          <div class="lp-tools-bar-actions">
            <a href="{calc_href}" class="btn btn-outline btn-sm">{esc_text(calc_label)}</a>
            <a href="{lp["product_link"]}" class="btn btn-outline btn-sm">{esc_text(mc("tools_specs", lang_code))}</a>
          </div>
        </div>

        <div style="margin-top:34px;">
          <span class="kicker">{esc_text(tr(sh["comp_kicker"], lang_code))}</span>
          <h3 class="h3" style="margin-top:6px;">{esc_text(tr(sh["comp_h2"], lang_code))}</h3>
          <div class="comp-grid">
          {comp_cards}
          </div>
        </div>
      </div>
    </section>

    <section id="lp-form" class="section section--navy">
      <div class="container contact-grid">
        <div>
          <span class="kicker kicker--light">{esc_text(tr(sh["trust_kicker"], lang_code))}</span>
          <h2 class="h2" style="color:var(--white);margin-top:8px;">{esc_text(tr(lp["form_h2"], lang_code))}</h2>
          <p style="color:#CBD5E1;margin-top:12px;">{esc_text(tr(lp["form_sub"], lang_code))}</p>

          <div class="engineer-card">
            <div class="engineer-avatar" style="background:#FFFFFF;padding:4px;" aria-hidden="true"><img src="{site_root}assets/images/logo.png?v=2" alt="BoYuan" width="44" height="44" style="width:100%;height:100%;object-fit:contain;"></div>
            <div>
              <div class="engineer-status"><span class="live-dot"></span><span>{esc_text(tr(sh["engineer_badge"], lang_code))}</span></div>
              <div class="engineer-name">{esc_text(tr(sh["engineer_name"], lang_code))}</div>
              <div class="engineer-role">{esc_text(tr(sh["engineer_role"], lang_code))}</div>
              <p class="engineer-tip">{esc_text(tr(sh["engineer_tip"], lang_code))}</p>
            </div>
          </div>

{lp_bottom_cta_row}
        </div>

{lp_right_card_html}
      </div>
    </section>
  </main>

  <footer class="site-footer" style="padding:28px 0;">
    <div class="container">
      <div class="footer-bottom" style="margin-top:0;border-top:0;padding-top:0;">
        <span>© 2026 <span data-brand-name>BOYUAN</span> Refrigeration Equipment Co., Ltd.</span>
        <span><a href="../index.html">{esc_text(tr("Home", lang_code))}</a> · <a href="{lp["product_link"]}">{esc_text(tr(sh["view_full_site"], lang_code))}</a> · <a href="../privacy.html">{esc_text(mc("privacy_link", lang_code))}</a></span>
      </div>{lp_footer_social}
    </div>
  </footer>

  {pc_float_dock_html(site_root, lang_code, tr(lp['wa_msg'], lang_code), is_lp=True)}

{lp_mobile_bar_html}

{v_modal.serialize()}{lp_extra_modal}

  {script_tags}
</body>
</html>
'''

def build_privacy_page(lang_info):
    lang_code = lang_info["code"]
    page = "privacy.html"
    title = fit_meta_title(mc("privacy_title", lang_code), lang_code)
    desc = fit_meta_desc(mc("privacy_desc", lang_code), lang_code)
    url = canonical_url(lang_code, page)
    jsonld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": tr("Home", lang_code), "item": canonical_url(lang_code, "index.html")},
                    {"@type": "ListItem", "position": 2, "name": mc("privacy_link", lang_code), "item": url},
                ]
            },
            {
                "@type": "WebPage",
                "name": title,
                "description": desc,
                "url": url,
                "inLanguage": lang_info["hreflang"]
            }
        ]
    }
    head_html = build_head_html(lang_info, page, title, desc, "workshop-hero.jpg", "website", jsonld)
    dir_attr = ' dir="rtl"' if lang_info["dir"] == "rtl" else ""
    header_html = shared_header_html(lang_info, page)
    footer_html = shared_footer_and_modals_html(lang_info, page)

    contact_list = (
        '''          <ul>
            <li><strong>微信扫码直连：</strong> 直接扫描页面右侧悬浮二维码或在联系我们页扫码添加「博远模温机源头工厂」</li>
            <li><strong>服务热线：</strong> <a href="tel:+8615818313531">158-1831-3531</a></li>
            <li><strong>工厂地址：</strong> <span data-address-display>广东省惠州市仲恺高新区沥林镇科创大道9号（2号厂房）5楼</span></li>
          </ul>'''
        if lang_code == "zh" else
        f'''          <ul>
            <li><strong>Email:</strong> <a data-email-display href="mailto:{SITE_EMAIL}">{SITE_EMAIL}</a></li>
            <li><strong>WhatsApp:</strong> <a href="{WA_URL}" target="_blank" rel="noopener noreferrer"><span data-wa-display>{WA_DISPLAY}</span></a> · <button type="button" data-qr-zoom="whatsapp" class="text-link" style="background:none;border:0;padding:0;cursor:pointer;">WhatsApp QR</button></li>
            <li><strong>LINE:</strong> <button type="button" data-qr-zoom="line" class="text-link" style="background:none;border:0;padding:0;cursor:pointer;">LINE QR · ID: <span data-line-id>{LINE_ID}</span></button></li>
            <li><strong>Zalo:</strong> <button type="button" data-qr-zoom="zalo" class="text-link" style="background:none;border:0;padding:0;cursor:pointer;">Zalo QR · <span data-zalo-name>{ZALO_NAME}</span> (ID: <span data-zalo-id>{ZALO_ID}</span>)</button></li>
            <li><strong>Facebook:</strong> <a data-fb-link href="{FB_URL}" target="_blank" rel="noopener noreferrer">{FB_URL}</a></li>
            <li><strong>Address:</strong> <span data-address-display>5F, Building 2, No. 9 Kechuang Avenue, Lilin Town, Zhongkai High-tech Zone, Huizhou, Guangdong, China</span></li>
          </ul>'''
    )

    return f'''<!DOCTYPE html>
<html lang="{lang_info["hreflang"]}"{dir_attr}>
{head_html}
<body>
{header_html}

  <main>
    <div class="breadcrumb">
      <div class="container breadcrumb-inner">
        <a href="index.html">{esc_text(tr("Home", lang_code))}</a>
        <span>/</span>
        <strong>{esc_text(mc("privacy_link", lang_code))}</strong>
      </div>
    </div>

    <section class="section section--surface">
      <div class="container">
        <article class="privacy-article">
          <span class="kicker">BOYUAN LEGAL</span>
          <h1 class="h2" style="margin-top:8px;">{esc_text(mc("privacy_h1", lang_code))}</h1>
          <p class="mono text-xs muted" style="margin-top:6px;">{esc_text(mc("privacy_updated", lang_code))}</p>

          <h2>{esc_text(mc("privacy_s1_h", lang_code))}</h2>
          <p>{esc_text(mc("privacy_s1_p", lang_code))}</p>

          <h2>{esc_text(mc("privacy_s2_h", lang_code))}</h2>
          <p>{esc_text(mc("privacy_s2_p", lang_code))}</p>

          <h2>{esc_text(mc("privacy_s3_h", lang_code))}</h2>
          <p>{esc_text(mc("privacy_s3_p", lang_code))}</p>

          <h2>{esc_text(mc("privacy_s4_h", lang_code))}</h2>
          <p>{esc_text(mc("privacy_s4_p", lang_code))}</p>
{contact_list}
        </article>
      </div>
    </section>
  </main>

{footer_html}
</body>
</html>
'''

def extract_breadcrumbs(root_node, lang_code, page):
    bc = find_first(root_node, lambda n: n.tag == "div" and "breadcrumb-inner" in (n.get_attr("class") or "").split())
    if not bc: return []
    items, pos = [], 1
    page_dir = posixpath.dirname(page)
    for c in bc.children:
        if isinstance(c, Node) and c.tag == "a":
            href = (c.get_attr("href") or "").split("#")[0].split("?")[0]
            resolved = posixpath.normpath(posixpath.join(page_dir, href))
            if resolved in (".", ""): resolved = "index.html"
            items.append({"@type": "ListItem", "position": pos, "name": norm(c.text()), "item": canonical_url(lang_code, resolved)})
            pos += 1
        elif isinstance(c, Node) and c.tag == "strong":
            items.append({"@type": "ListItem", "position": pos, "name": norm(c.text()), "item": canonical_url(lang_code, page)})
            pos += 1
    return items

def extract_faqs_from_dom(root_node):
    faqs = []
    for det in find_all(root_node, lambda n: n.tag == "details" and "faq-item" in (n.get_attr("class") or "").split()):
        summ = find_first(det, lambda n: n.tag == "summary")
        ans = find_first(det, lambda n: n.tag == "p")
        if summ and ans:
            q_span = find_first(summ, lambda n: n.tag == "span" and "faq-plus" not in (n.get_attr("class") or "").split())
            q = norm(q_span.text() if q_span else summ.text())
            a = norm(ans.text())
            if q and a:
                faqs.append({"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}})
    return faqs

def thai_selection_path(root, page):
    """Connect the Thai fluid choice and MT specs to sizing and the quote form."""
    links = Node("p", [("data-guide-action", None), ("class", "text-sm"), ("style", "margin:14px 0")])
    links.raw_html = (
        '<a class="text-link" style="text-transform:none;text-decoration:underline" data-action="tool" href="../tools/mtc-power-calculator.html">คำนวณกำลังฮีตเตอร์ (kW)</a>'
        '<br><a class="text-link" style="text-decoration:underline" data-action="case" href="../cases/electronics-housings.html">ตัวอย่างงานฉีดตัวเรือนอิเล็กทรอนิกส์</a>'
    )
    if page != GUIDE_PATH:
        form = find_first(root, lambda n: n.tag == "form" and "form-card" in (n.get_attr("class") or "").split())
        heading = find_first(form, lambda n: n.tag == "h3")
        note = Node("p", [("class", "text-sm"), ("style", "margin-top:10px")])
        note.children = ["ระบุอุณหภูมิที่ต้องการพร้อมจุดวัด เช่น ผิวแม่พิมพ์หรือน้ำขาออกจากเครื่อง หากมีหลายวงจร ให้แจ้งอัตราการไหลที่ต้องการของแต่ละวงจร (ลิตร/นาที) เพื่อให้ตรวจสอบปั๊มได้ด้วย"]
        pos = form.children.index(heading) + 1
        form.children.insert(pos, note)
        specs = find_first(root, lambda n: n.get_attr("id") == "specs")
        find_first(specs, lambda n: n.get_attr("class") == "container").children.append(links)
        return

    article = find_first(root, lambda n: n.tag == "article")
    find_first(article, lambda n: n.tag == "h1").children = ["เครื่องควบคุมอุณหภูมิแม่พิมพ์ เลือกแบบน้ำหรือแบบน้ำมันดี?"]
    intro = find_first(article, lambda n: n.get_attr("data-i18n-html") == "guide_intro")
    intro.remove_attr("data-i18n-html")
    intro.raw_html = (
        "ถ้าวงจรแม่พิมพ์รองรับอุณหภูมิและแรงดันของน้ำที่ต้องใช้ ให้พิจารณา<strong>แบบน้ำ</strong>ก่อน "
        "ถ้าเกินพิกัด ให้เทียบ<strong>แบบน้ำมัน</strong>โดยตรวจช่วงใช้งานของน้ำมันและความเข้ากันได้ของซีลกับน้ำมันชนิดนั้น"
    )
    example = Node("p")
    example.raw_html = (
        "สมมติว่าแบบระบุ <strong>150°C</strong> ให้ถามก่อนว่าวัดตรงไหน "
        "ถ้าเป็นค่าที่ผิวโพรงแม่พิมพ์ ให้ระบุด้วยว่าวัดช่วงไหนของรอบฉีด อย่านำค่านี้ไปตั้งเป็นอุณหภูมิขาออกของเครื่องโดยตรง "
        "ถ้าเป็นอุณหภูมิน้ำขาออก ให้ขอพิกัดแรงดันที่อุณหภูมินี้ของแม่พิมพ์ สาย ข้อต่อ และซีลก่อนเลือกรุ่น"
    )
    article.children.insert(article.children.index(intro) + 1, example)
    # The table reports specific heat in kJ/(kg·K), not a rate of heat transfer.
    cell = find_first(article, lambda n: n.tag == "td" and n.text() == "อัตราการถ่ายเทความร้อน")
    cell.children = ["ความจุความร้อนจำเพาะโดยประมาณ"]
    box = find_first(article, lambda n: n.get_attr("class") == "callout-box")
    box.set_attr("data-guide-action", None)
    buttons = find_first(box, lambda n: n.tag == "div" and n is not box)
    box.children.insert(box.children.index(buttons), links)
    find_first(buttons, lambda n: n.tag == "a" and n.get_attr("href")).set_attr("data-action", "product")
    quote = Node("button", [("type", "button"), ("class", "btn btn-outline btn-sm"),
                            ("data-action", "quote"), ("data-quote", "เทียบ MTC แบบน้ำกับแบบน้ำมัน")])
    quote.children = ["ส่งข้อมูลแม่พิมพ์เพื่อขอราคา"]
    buttons.children.append(quote)


def localize_buyer_copy(root, lang, page):
    if (lang, page) in TH_SELECTION:
        thai_selection_path(root, page)
    copy = SEO_11["buyer_copy"][lang]
    if page == "resources/index.html":
        find_first(root, lambda n: n.tag == "h1").children = [copy["guide"]]
        return
    if page not in copy["headings"]:
        return
    home = page == "index.html"
    h1 = find_first(root, lambda n: n.tag == "h1")
    h1.children = [copy["headings"][page]]
    parent = find_first(root, lambda n: h1 in n.children)
    lead = next(n for n in parent.children[parent.children.index(h1)+1:]
                if isinstance(n, Node) and n.tag == "p")
    lead.children = [copy["leads"][page]]
    for btn in find_all(parent, lambda n: n.tag == "button" and n.get_attr("data-quote")):
        if "PDF" in btn.text() or "PDF" in btn.get_attr("data-quote"):
            btn.children = [copy["catalog" if home else "pdf"]]
        elif "btn-lg" in (btn.get_attr("class") or "").split():
            btn.children = [copy["cta"]]
    if home:
        if lang in ("vi", "th"):
            actions = find_first(parent, lambda n: n.get_attr("class") == "hero-actions")
            kind, title = ("zalo", "Mở mã QR Zalo") if lang == "vi" else ("line", "เปิด QR Code LINE")
            qr = Node("button", [("type","button"), ("class","btn btn-ghost-dark"), ("data-qr-zoom",kind)])
            qr.children = [title]
            actions.children.append(qr)
        faq = find_first(root, lambda n: n.get_attr("class") == "faq-list")
        item = Node("details", [("class", "faq-item")])
        summary, label, plus, answer = Node("summary"), Node("span"), Node("span", [("class","faq-plus")]), Node("p")
        label.children, plus.children = [copy["question"]], ["+"]
        summary.children = [label, plus]
        for key in copy["leads"]:
            if key != page:
                link = Node("a", [("href", key), ("class","text-link")])
                link.children = [copy["headings"][key]]
                answer.children.extend([link, " — ", copy["leads"][key], " ", Node("br")])
        item.children = [summary, answer]
        faq.children.append(item)

def build_core_jsonld(root_node, lang_info, page, title, desc):
    lang_code = lang_info["code"]
    hreflang = lang_info["hreflang"]
    url = canonical_url(lang_code, page)
    meta = CORE_PAGE_META[page]
    img_url = f"{BASE_URL}/assets/images/{meta['img']}"
    logo_url = f"{BASE_URL}/assets/images/logo.png"
    logo_obj = {"@type": "ImageObject", "url": logo_url, "width": 512, "height": 512}
    org_name = "博远制冷设备有限公司" if lang_code == "zh" else "BoYuan Refrigeration Equipment Co., Ltd."
    schema_tel = "+86-158-1831-3531" if lang_code == "zh" else "+86-135-2792-4231"
    org_node = {
        "@type": ["Organization", "LocalBusiness"],
        "@id": f"{BASE_URL}/#organization",
        "name": org_name,
        "alternateName": ["BoYuan", "博远制冷设备", "BoYuan Machinery"],
        "url": f"{BASE_URL}/",
        "logo": logo_obj,
        "image": f"{BASE_URL}/assets/images/gallery-building.jpg",
        "description": desc,
        "foundingDate": "2006",
        "telephone": schema_tel,
        "email": SITE_EMAIL,
        "numberOfEmployees": {"@type": "QuantitativeValue", "minValue": 200},
        "address": {
            "@type": "PostalAddress",
            "streetAddress": "5F, Building 2, No. 9 Kechuang Avenue, Lilin Town, Zhongkai High-tech Zone",
            "addressLocality": "Huizhou",
            "addressRegion": "Guangdong",
            "postalCode": "516035",
            "addressCountry": "CN"
        },
        "geo": {"@type": "GeoCoordinates", "latitude": 22.976, "longitude": 114.234},
        "areaServed": ["CN", "US", "KR", "MX", "VN", "TH", "ID", "MY", "IN", "SA", "AE", "TR", "DE", "ES"],
        "knowsAbout": [
            "Mold Temperature Controller",
            "Industrial Process Chiller",
            "Plastic Granulator & Crusher",
            "Injection Molding Auxiliary Equipment"
        ],
        "contactPoint": {
            "@type": "ContactPoint",
            "contactType": "sales",
            "telephone": schema_tel,
            "email": SITE_EMAIL,
            "availableLanguage": ["zh", "en", "ko", "es", "vi", "th", "id", "ms", "hi", "ar", "tr"]
        }
    }
    if lang_code != "zh":
        org_node["sameAs"] = [FB_URL]

    if page == "index.html":
        faqs = extract_faqs_from_dom(root_node)
        graph = [
            org_node,
            {
                "@type": "WebSite",
                "@id": f"{BASE_URL}/#website",
                "name": "BoYuan Refrigeration Equipment",
                "alternateName": "博远制冷设备",
                "url": f"{BASE_URL}/",
                "inLanguage": hreflang,
                "publisher": {"@id": f"{BASE_URL}/#organization"}
            }
        ]
        if faqs:
            graph.append({"@type": "FAQPage", "mainEntity": faqs})
        return {"@context": "https://schema.org", "@graph": graph}

    graph = []
    bcs = extract_breadcrumbs(root_node, lang_code, page)
    if bcs:
        graph.append({"@type": "BreadcrumbList", "itemListElement": bcs})

    if page in FLAGSHIP_SPECS:
        ps = FLAGSHIP_SPECS[page]
        h1 = find_first(root_node, lambda n: n.tag == "h1")
        prod_name = norm(h1.text()) if h1 else title
        gallery_abs = [f"{BASE_URL}/assets/images/{im}" for im in ps.get("images", [meta["img"]])]
        prod_node = {
            "@type": "Product",
            "name": prod_name,
            "sku": ps["sku"],
            "mpn": ps["sku"],
            "category": ps["category"],
            "image": gallery_abs,
            "description": desc,
            "url": url,
            "brand": {"@type": "Brand", "name": "BoYuan"},
            "manufacturer": {"@type": "Organization", "@id": f"{BASE_URL}/#organization", "name": org_name, "url": f"{BASE_URL}/"},
            "countryOfOrigin": {"@type": "Country", "name": "China"},
            "additionalProperty": [{"@type": "PropertyValue", "name": k, "value": v} for k, v in ps["props"]]
        }
        graph.append(prod_node)
        graph.append(make_faq_jsonld(B1_MASTER["flagship_faqs"][page], lang_code))
    elif page == "resources/water-vs-oil-mtc-guide.html":
        h1 = find_first(root_node, lambda n: n.tag == "h1")
        graph.append({
            "@type": "Article",
            "headline": norm(h1.text()) if h1 else title,
            "description": desc,
            "image": [img_url, f"{BASE_URL}/assets/images/mtc-dual.jpg"],
            "inLanguage": hreflang,
            "datePublished": "2026-03-15",
            "dateModified": TH_SELECTION_DATE if (lang_code, page) in TH_SELECTION else ("2026-12-18" if page == GUIDE_PATH else LASTMOD),
            "mainEntityOfPage": {"@type": "WebPage", "@id": url},
            "author": {"@type": "Organization", "name": "BoYuan Thermal Engineering Team", "url": canonical_url(lang_code, "factory.html")},
            "publisher": {"@type": "Organization", "@id": f"{BASE_URL}/#organization", "name": org_name, "logo": logo_obj}
        })
        graph.append(make_faq_jsonld(guide_questions(lang_code), lang_code))
    else:
        page_type = {"products/index.html": "CollectionPage", "applications.html": "CollectionPage", "factory.html": "AboutPage", "resources/index.html": "CollectionPage", "contact.html": "ContactPage"}.get(page, "WebPage")
        graph.append({"@type": page_type, "name": title, "description": desc, "url": url, "inLanguage": hreflang})
        if page in ("factory.html", "contact.html"):
            graph.append(org_node)

    return {"@context": "https://schema.org", "@graph": graph}

def upgrade_core_imgs_scripts_links(root_node, lang_code, page):
    depth = page_depth(lang_code, page)
    site_root = "../" * depth
    lang_rel = "../" if "/" in page else ""
    hero_marked = False

    def wrap_imgs(parent):
        nonlocal hero_marked
        new_children = []
        for c in parent.children:
            if not isinstance(c, Node):
                new_children.append(c)
                continue
            if c.tag == "picture" or c.raw_html is not None:
                new_children.append(c)
                continue
            if c.tag == "img":
                src = c.get_attr("src") or ""
                bn = os.path.basename(src)
                if bn == "favicon.svg":
                    c.set_attr("src", src.replace("favicon.svg", "logo.png?v=2"))
                    c.set_attr("alt", "BoYuan Logo")
                    c.set_attr("width", "38")
                    c.set_attr("height", "38")
                    c.set_attr("decoding", "async")
                    new_children.append(c)
                    continue
                if bn in IMG_DIMS:
                    w, h = IMG_DIMS[bn]
                    c.set_attr("width", str(w))
                    c.set_attr("height", str(h))
                c.set_attr("decoding", "async")
                if bn != "favicon.svg":
                    is_lcp = (
                        (page == "index.html" and bn == "workshop-hero.jpg" and not hero_marked) or
                        (page.startswith("products/") and c.get_attr("id") == "pdMainImg") or
                        (page.startswith("lp/") and not hero_marked and "factory-line" not in bn)
                    )
                    if is_lcp:
                        hero_marked = True
                        c.set_attr("fetchpriority", "high")
                        c.remove_attr("loading")
                    elif not c.has_attr("loading"):
                        c.set_attr("loading", "lazy")
                if src.endswith(".jpg"):
                    c.set_attr("src", src + IMG_V)
                    pic = Node("picture")
                    pic.children = [Node("source", [("srcset", src[:-4] + ".webp" + IMG_V), ("type", "image/webp")]), c]
                    new_children.append(pic)
                else:
                    new_children.append(c)
                continue
            wrap_imgs(c)
            new_children.append(c)
        parent.children = new_children

    body = find_first(root_node, lambda n: n.tag == "body")
    if body:
        wrap_imgs(body)
        # Replace legacy .float-wa with PC floating dock on ALL languages (zh -> orange WeChat QR card; non-zh -> WhatsApp + LINE QR + Zalo QR + Facebook)
        wa_float_msg = (
            "您好，我想咨询博远制冷设备工程师关于模温机/冷水机选型与报价。"
            if lang_code == "zh" else
            tr("Hi, I would like to talk to a BoYuan engineer about equipment sizing and pricing.", lang_code)
        )
        replaced_dock = False
        for idx, ch in enumerate(body.children):
            if isinstance(ch, Node) and ch.tag == "a" and "float-wa" in (ch.get_attr("class") or "").split():
                dock = Node("root")
                dock.children = [pc_float_dock_html(site_root, lang_code, ch.get_attr("data-wa-msg") or wa_float_msg, is_lp=False)]
                body.children[idx] = dock
                replaced_dock = True
                break
        if not replaced_dock:
            dock = Node("root")
            dock.children = ["\n", pc_float_dock_html(site_root, lang_code, wa_float_msg, is_lp=False), "\n"]
            body.children.append(dock)
        scripts = find_all(body, lambda n: n.tag == "script" and n.get_attr("src"))
        for sc in scripts:
            sc.set_attr("defer", None)
            src_v = sc.get_attr("src") or ""
            if src_v.endswith("assets/js/site-config.js"):
                sc.set_attr("src", src_v + "?v=20261224")
            elif src_v.endswith("assets/js/i18n.js"):
                sc.set_attr("src", src_v + "?v=20261224")
            elif src_v.endswith("assets/js/main.js"):
                sc.set_attr("src", src_v + "?v=20261226")
        if lang_code not in ("en", "zh"):
            locale_src = f"{site_root}assets/js/locales/{lang_code}.js" + ('?v=20261226' if lang_code == 'ko' else '')
            if not any(sc.get_attr("src") == locale_src for sc in scripts):
                for idx, ch in enumerate(body.children):
                    if isinstance(ch, Node) and ch.tag == "script" and "i18n.js" in (ch.get_attr("src") or ""):
                        body.children.insert(idx, Node("script", [("src", locale_src), ("defer", None)]))
                        body.children.insert(idx + 1, "\n  ")
                        break

    en_href = clean_rel_href(site_root, "en", page)
    zh_href = clean_rel_href(site_root, "zh", page)
    for a in find_all(root_node, lambda n: n.tag == "a"):
        href = a.get_attr("href") or ""
        if "lp/" in href and not page.startswith("lp/"):
            a.set_attr("rel", "nofollow")
        if a.has_attr("data-lang-link"):
            t = a.get_attr("data-lang-link")
            if t == "en":
                a.set_attr("href", en_href)
                a.set_attr("class", "lang-switch-btn active" if lang_code == "en" else "lang-switch-btn")
                if lang_code == "en": a.set_attr("aria-current", "page")
                else: a.remove_attr("aria-current")
            elif t == "zh":
                a.set_attr("href", zh_href)
                a.set_attr("class", "lang-switch-btn active" if lang_code == "zh" else "lang-switch-btn")
                if lang_code == "zh": a.set_attr("aria-current", "page")
                else: a.remove_attr("aria-current")

    for sw in find_all(root_node, lambda n: n.tag == "div" and "lang-switch" in (n.get_attr("class") or "").split()):
        zh_node = find_first(sw, lambda n: n.tag == "a" and n.get_attr("data-lang-link") == "zh")
        en_node = find_first(sw, lambda n: n.tag == "a" and n.get_attr("data-lang-link") == "en")
        if zh_node and en_node:
            sw.children = ["\n            ", zh_node, "\n            ", en_node, "\n          "]

    if not page.startswith("lp/"):
        footer = find_first(root_node, lambda n: n.tag == "footer")
        if footer:
            f_cont = find_first(footer, lambda n: n.tag == "div" and "container" in (n.get_attr("class") or "").split())
            if f_cont:
                if lang_code != "zh":
                    soc_nav = Node("div", [("class", "footer-langs"), ("style", "border-top:0;margin-top:8px;padding-top:6px;")])
                    soc_nav.raw_html = (
                        f'<span>Email: <a data-email-display href="mailto:{SITE_EMAIL}">{SITE_EMAIL}</a></span> '
                        f'<button type="button" class="footer-qr-btn" data-qr-zoom="whatsapp">WhatsApp QR (<span data-wa-display>{WA_DISPLAY}</span>)</button> '
                        f'<button type="button" class="footer-qr-btn" data-qr-zoom="line">LINE QR (ID: <span data-line-id>{LINE_ID}</span>)</button> '
                        f'<button type="button" class="footer-qr-btn" data-qr-zoom="zalo">Zalo QR (<span data-zalo-name>{ZALO_NAME}</span> · ID: <span data-zalo-id>{ZALO_ID}</span>)</button> '
                        f'<a data-fb-link href="{FB_URL}" target="_blank" rel="noopener noreferrer">Facebook</a>'
                    )
                    f_cont.children.extend(["\n      ", soc_nav])
                # Add Batch 2 Calculators + Export Markets quick links in footer when ready
                if B2_MASTER:
                    b2_nav = Node("div", [("class", "footer-langs"), ("style", "border-top:0;margin-top:8px;padding-top:6px;")])
                    b2_nav.raw_html = (
                        f'<span>{esc_text(tr("Free Engineering Sizing Tools", lang_code))}:</span> '
                        f'<a href="{lang_rel}tools/mtc-power-calculator.html">{esc_text(tr("MTC kW Power Calculator", lang_code))}</a> '
                        f'<a href="{lang_rel}tools/chiller-sizing-calculator.html">{esc_text(tr("Chiller Sizing Calculator", lang_code))}</a> '
                        f'<span style="margin-left:8px;">{esc_text(tr("Global Export Markets", lang_code))}:</span> '
                        f'<a href="{lang_rel}markets/mexico-latam.html">{esc_text(tr("Mexico & LatAm", lang_code))}</a> '
                        f'<a href="{lang_rel}markets/middle-east.html">{esc_text(tr("Middle East & MENA", lang_code))}</a> '
                        f'<a href="{lang_rel}markets/southeast-asia.html">{esc_text(tr("Southeast Asia", lang_code))}</a> '
                        f'<a href="{lang_rel}markets/india.html">{esc_text(tr("India", lang_code))}</a> '
                        f'<a href="{lang_rel}markets/turkey.html">{esc_text(tr("Türkiye", lang_code))}</a> '
                        f'<a href="{lang_rel}privacy.html" style="margin-left:8px;">{esc_text(mc("privacy_link", lang_code))}</a>'
                    )
                    f_cont.children.extend(["\n      ", b2_nav])
                lang_nav = Node("nav", [("class", "footer-langs"), ("aria-label", "Language versions")])
                links_html = []
                for li in LANGUAGES:
                    h = clean_rel_href(site_root, li["code"], page)
                    cls = ' class="active" aria-current="page"' if li["code"] == lang_code else ""
                    links_html.append(f'<a href="{esc_attr(h)}" hreflang="{li["hreflang"]}" data-footer-lang="{li["code"]}"{cls}>{esc_text(li["label"])}</a>')
                lang_nav.raw_html = "\n        " + "\n        ".join(links_html) + "\n      "
                f_cont.children.extend(["\n      ", lang_nav, "\n    "])

        # Add Calculators & Export Markets links into topbar when Batch 2 is active
        if B2_MASTER:
            tb_links = find_first(root_node, lambda n: n.tag == "div" and "topbar-links" in (n.get_attr("class") or "").split())
            if tb_links:
                calc_a = Node("a", [("href", f"{lang_rel}tools/mtc-power-calculator.html")])
                calc_a.children = [tr("Calculators", lang_code)]
                mkt_a = Node("a", [("href", f"{lang_rel}markets/mexico-latam.html")])
                mkt_a.children = [tr("Export Markets", lang_code)]
                tb_links.children = ["\n          ", calc_a, "\n          ", mkt_a] + tb_links.children

from pathlib import Path
CASE_PAGE = "cases/index.html"
CASE_DETAILS = ["cases/"+slug+".html" for slug in """mexico-automotive vietnam-packaging turkey-oem saudi-housewares precision-connectors door-panels engine-plastics electronics-housings appliances aluminum-casting rubber-seals sheet-rollers optical-lenses mold-leaks packaging-cooling central-cooling pet-blowing laser-cooling cnc-spindles auto-parts chemical-cooling extrusion-baths food-packaging phased-expansion electronic-sprues bumpers pet-bottles film-trim plastic-pallets color-change""".split()]
CASE_LINES = Path(__file__).with_name("cases.txt").read_text(encoding="utf8").splitlines()
CASE_COPY = {row.split("|")[0]: (row.split("|")[1:], names.split("|"))
             for row, names in zip(CASE_LINES[::2], CASE_LINES[1::2])}
CASE_PRODUCTS = """high-temp-water-mtc-180c dual-zone-mold-temperature-controller oil-mold-temperature-controller-200c water-mold-temperature-controller-120c water-mold-temperature-controller-120c die-casting-mold-temperature-controller high-temp-oil-mtc-300c-350c extrusion-roller-temperature-controller water-mold-temperature-controller-120c negative-pressure-mold-temperature-controller tropical-48c-industrial-chiller water-cooled-screw-chiller air-cooled-box-chiller air-cooled-box-chiller water-cooled-box-chiller air-cooled-screw-chiller low-temp-glycol-chiller water-cooled-box-chiller air-cooled-box-chiller industrial-chiller soundproof-plastic-granulator heavy-duty-plastic-crusher pet-bottle-blow-molding-granulator film-sheet-edge-trim-granulator central-plastic-granulator beside-the-press-granulator""".split()
CASE_NOTES = """玻纤增强材料先查牌号允许的模温，再核对加压水路的耐温、耐压及流量。|Check resin grade, required flow and hot-water circuit pressure ratings.
分别记录动模与定模温度，比较门板两侧收缩及脱模后的翘曲。|Log both mold halves separately and compare door panel warpage after ejection.
按模具重量、预热时间和材料牌号核算功率，校核导热油适温范围。|Size heating from mold mass and warm-up time. Verify the oil temperature range.
换色后记录首件合格所需时间，并对比各批次表面光泽。|Compare time to the first acceptable part and surface gloss after color changes.
冷水机负责散热，模温机调节各模具温度。核对同时开机时的冷却负荷。|Size shared cooling at peak production and regulate each mold separately.
分别计算启动预热与连续压铸散热需求，检查分区回路。|Separate start-up heating from steady casting heat removal and check each zone.
按硫化周期检查型腔温差，核对热油循环流量。|Compare cavity temperatures through the cure cycle and verify oil flow.
按辊速与板材厚度分区调温，检查横向厚度偏差。|Set roller zones by line speed and sheet thickness. Check cross-web variation.
检查循环水洁净度，比较镜片透明度及残余应力。|Check water cleanliness, lens clarity and residual stress.
先停机排查漏点。负压循环仅在工程评估后采用，不能替代维修。|Stop and inspect leaks first. Negative pressure does not replace mold repairs.
以冷凝器实际进风温度查制冷量，排查热风回流。|Check capacity at the condenser inlet temperature and prevent air recirculation.
16台机组示例：假设总水量600 L/min、温差5℃，水侧负荷约209 kW。按同时率和实际工况复核。|Example for 16 presses at 600 L/min total and a 5°C water differential gives about 209 kW. Check simultaneous loads.
按瓶模周期核算冷量，并核对车间露点，预防模具结露。|Check bottle cycle time and dew point to prevent condensation.
先向激光器厂家核实水质、温度稳定性与报警联锁要求。|Confirm coolant purity, stability and interlocks with the laser manufacturer.
核对主轴所需介质、流量和温差，再检查加工热漂移。|Confirm spindle coolant compatibility, flow and thermal drift limits.
无冷却塔时预留风冷机排风空间并校核峰值环境温度。|Without a tower, plan exhaust clearance and verify peak ambient ratings.
按最低液温选择防冻液浓度，并修正流量和泵压。|Check glycol concentration at minimum fluid temperature and correct pump sizing.
记录线速度变化时的水槽温度和型材尺寸。|Monitor bath temperature and profile dimensions as line speed changes.
隔离工艺冷却回路，核实清洁要求和接触材料规范。|Separate process cooling and check hygiene and contact material requirements.
分期核算基础负荷与扩建峰值，预留管径和电力容量。|Compare base and expansion loads and reserve pipe and electrical capacity.
核实每小时水口量、允许回料比例及机旁噪声要求。|Check sprue throughput, permitted regrind ratio and noise at the press.
对比最大件尺寸与进料口，试料确认是否需要预切。|Compare bumper dimensions with the feed opening and trial pre-cutting.
先分离瓶盖和标签，确认清洗线要求的碎片尺寸。|Separate caps and labels and match flake size to the washing line.
根据边料宽度和牵引速度设计进料，试验防缠绕效果。|Match feed to trim width and speed and test for rotor wrapping.
确认托盘尺寸、壁厚和金属异物，评估预破碎需求。|Inspect pallet thickness, dimensions and metal contamination before pre-shredding.
换色时清理料斗、刀室及筛网，检查首批回料是否混色。|Clean the hopper, chamber and screen between colors and inspect the first batch.""".splitlines()

def publish_cases(li, folder):
    lang = li["code"]
    (title, guide, note, cta, *groups), names = CASE_COPY[lang]
    assert len(names) == len(CASE_PRODUCTS) == len(CASE_NOTES) == 26
    prefix = "/" if lang == "zh" else f"/{lang}/"
    def cards(file):
        return re.findall(r'<article class="case-card">.*?</article>', (folder/file).read_text(encoding="utf8"), re.S)
    records = cards("factory.html") + cards("index.html")[2:]
    assert len(records) == 4
    records = [re.sub(r'(<div class="case-top"><span>.*?</span>)<span>.*?</span>', r'\1', x) for x in records]
    narratives = {
        "zh": [
            "这家汽车二级供应商需要改善保险杠饰件的流痕、熔接痕和光泽一致性。车间的12台注塑机覆盖350至800吨，改造时用12台MT-12W替换老旧温控设备，按当地440V、60Hz供电配置。项目记录显示，模温波动控制在±0.1℃以内，成型周期缩短15%，不良率下降6.5%。",
            "胡志明市新建的薄壁包装车间有16台注塑机。冷却与水口料处理采用两组设备：4台30HP风冷机提供循环冷却，6台静音粉碎机在机边处理水口。项目记录的水口料在线回收率为98%，投资回收期18个月。回收比例不等于食品接触制品允许的回用比例。",
            "伊斯坦布尔经销商需要用同一品牌供应模温机、冷水机和粉碎机。三条产品线统一采用蓝灰双色外壳和经销商铭牌，随设备配置易损件包，方便当地售后。项目年供货量超过60台，曾有整柜返单10天发运的记录，具体交期按订单确认。",
            "家居制品工厂需要在夏季高温下同时处理工艺制冷和模具加热。项目采用加大冷凝器的热带版冷水机，配套300℃油式模温机，通过远程视频指导调试。48℃指冷水机的环境工况，300℃指模温机的温度等级。双方在第二年签订区域代理合作协议。"],
        "en": [
            "A Monterrey Tier 2 supplier was addressing flow marks, weld lines and uneven gloss on bumper trim. Twelve MT-12W water units replaced older controllers on 350–800 tonne presses with 440 V, 60 Hz power. Project figures show mold temperature fluctuations within ±0.1°C, a 15% shorter cycle and a reported 6.5% reduction in rejects.",
            "A new thin-wall packaging shop in Ho Chi Minh City paired 16 presses with four 30 HP air-cooled chillers and six soundproof granulators. Cooling water served the presses while sprues were processed at the machine. Reported sprue recovery was 98%, with an 18-month payback. Food-contact reuse limits must be checked separately.",
            "An Istanbul distributor wanted a consistent brand across controllers, chillers and granulators. Blue-gray cabinets, local nameplates and wear-part kits supported local servicing. Annual supply exceeded 60 units. One repeat container order shipped in ten days. Lead times depend on configuration.",
            "A Saudi housewares plant needed process cooling and mold heating through the summer. Oversized condensers addressed the 48°C ambient design condition, while a separate oil controller was rated for 300°C. Engineers guided commissioning by video. A regional distribution agreement followed in year two."]
    }
    if lang in narratives:
        records = [re.sub(r"<p>.*?</p>", f"<p>{text}</p>", record, count=1, flags=re.S)
                   for text, record in zip(narratives[lang], records)]
    data_dir = Path(__file__).parent
    ui = next(x.split("|")[1:] for x in (data_dir/"case-ui.txt").read_text(encoding="utf8").splitlines() if x.startswith(lang+"|"))
    focus = next((x.split("|")[1:] for x in (data_dir/"case-focus.txt").read_text(encoding="utf8").splitlines() if x.startswith(lang+"|")), [])
    assert len(focus) == (0 if lang in ("zh","en") else 26)
    countries = json.loads((data_dir/"regions.json").read_text(encoding="utf8"))[lang]
    markets = "MX VN TR SA KR TH IN MY VN ID TR BR KR - AE IN TH VN KR MX TR MY ID PK VN TH IN MX ID MY".split()
    industry = [0,1,5,3,2,0,0,2,3,4,4,4,2,5,1,5,1,2,2,0,4,4,1,3,2,0,1,4,4,5]
    categories = ["0","12","012","10"] + ["0"]*10 + ["1"]*10 + ["2"]*6
    url = canonical_url(lang, CASE_PAGE)
    items, tiles = [], []
    css = """<style>
    .library{background:#f3f6fa;color:#102842;padding:44px 0 64px;overflow-wrap:anywhere}
    .library h1{font-size:clamp(1.8rem,4vw,3rem);line-height:1.2;margin:15px 0}
    .library h2{font-size:1.32rem;line-height:1.35;margin:12px 0}
    .library p,.library li{line-height:1.75;margin:10px 0}
    .libgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,315px),1fr));gap:20px}
    .library article,.libfilters{background:white;padding:22px;border:1px solid #dbe3ec;border-radius:16px;min-width:0}
    .library article:not([hidden]){display:flex;flex-direction:column;scroll-margin-top:110px}
    .library article img{width:100%;height:174px;object-fit:contain;margin-bottom:16px}
    .libfilters{display:flex;flex-wrap:wrap;gap:12px;align-items:center;margin:24px 0}
    .libfilters select{flex:1 1 190px;min-width:0;max-width:100%;border:1px solid #c1ceda;border-radius:8px;padding:12px;background:white;color:#102842;font:inherit}
    .libtag{font-size:.86rem;font-weight:700;color:#16547c}
    .libdetail{max-width:850px;margin:auto;background:white;padding:clamp(18px,4vw,42px);border-radius:18px}
    .libdetail ul{list-style:disc;padding-inline-start:20px}
    .libdetail img{width:100%;height:230px;object-fit:contain}
    </style>"""
    def save(page, heading, description, schema, body, image):
        head = build_head_html(li,page,heading+" | BoYuan",description,image,"website",schema)
        head = head.replace("</head>",css+"</head>")
        doc = f'<!DOCTYPE html>\n<html lang="{li["hreflang"]}" dir="{li["dir"]}">\n{head}\n<body>{shared_header_html(li,page)}<main class="library"><div class="container">{body}</div></main>{shared_footer_and_modals_html(li,page)}</body></html>'
        target = folder/page
        target.parent.mkdir(exist_ok=True)
        target.write_text(apply_boyuan_branding(doc,lang),encoding="utf8")
    for i, page in enumerate(CASE_DETAILS):
        real = i < 4
        market = countries.get(markets[i],"")
        sector = ui[9+industry[i]]
        tag = ui[3 if real else 4]
        meta = " · ".join(filter(None,[tag,market,sector]))
        ids = categories[i]
        if real:
            record = records[i]
            name = re.search(r'<h3>(.*?)</h3>',record,re.S)[1]
            intro = re.search(r'<p>(.*?)</p>',record,re.S)[1]
            setup = re.search(r'class="case-equip">(.*?)</div>',record,re.S)[1]
            paths = ["mold-temperature-controller industrial-chiller plastic-granulator".split()[int(j)] for j in ids]
        else:
            name = names[i-4]
            paths = [CASE_PRODUCTS[i-4]]
        links = []
        for slug in paths:
            path = "products/"+slug+".html"
            product = (folder/path).read_text(encoding="utf8")
            label = re.search(r'<h1[^>]*>(.*?)</h1>',product,re.S)[1]
            links.append(f'<a class="text-link" href="{prefix}{path}">{label} →</a>')
        photo = re.search(r'pd-main-stage.*?assets/images/([\w-]+)\.',product,re.S)
        pic = (photo[1] if photo and not real else ["mtc-water","chiller-air","granulator-heavy"][int(ids[0])])
        if not (folder.parents[0] if lang!="zh" else folder).joinpath("assets/images/"+pic+".jpg").exists():
            pic = ["mtc-water","chiller-air","granulator-heavy"][int(ids[0])]
        img = f'<img src="/assets/images/{pic}.jpg" loading="lazy" alt="{esc_attr(groups[int(ids[0])])}">'
        technical = ""
        if not real:
            setup = label
            bullets = re.findall(r'<li>(.*?)</li>',product.partition('<ul class="pd-bullets">')[2].partition("</ul>")[0],re.S)
            intro = CASE_NOTES[i-4].split("|")[int(lang=="en")] if lang in ("zh","en") else focus[i-4]+" · "+bullets.pop(0)
            technical = "<ul>"+"".join(f"<li>{b}</li>" for b in bullets[:3])+"</ul>"
        heading = name if real else name+" · "+groups[int(ids[0])]
        detail_url = canonical_url(lang,page)
        plain = lambda t: html_mod.unescape(re.sub("<[^>]+>","",t)).strip()
        items.append(dict(position=i+1,name=plain(heading),url=detail_url,**{"@type":"ListItem"}))
        anchor = f"project-{i+1}" if real else f"use-{i+1}"
        cardurl = prefix+page
        tiles.append(f'''<article id="{anchor}" data-sector="{industry[i]}" data-device="{ids}">
        <a href="{cardurl}" aria-label="{esc_attr(plain(heading))}">{img}</a>
        <span class="libtag">{i+1:02} / {meta}</span><h2><a href="{cardurl}">{name}</a></h2><p>{setup}</p>
        <a class="text-link" style="margin-top:auto" href="{cardurl}">{ui[7]} →</a></article>''')
        criteria = "".join(f"<li>{groups[int(j)]} · {ui[16+int(j)]}</li>" for j in ids)
        disclaimer = "" if real else f"<p>{ui[15]}</p>"
        detail = f'''<div class="libdetail"><a class="text-link" href="{prefix}cases/#{anchor}">← {title}</a>
        <p class="libtag">{meta}</p><h1>{heading}</h1>{disclaimer}
        <h2>{ui[5]}</h2><p>{intro}</p>
        <h2>{ui[2]}</h2><p>{setup}</p>{img}{technical}
        <h2>{ui[6]}</h2><ul>{criteria}</ul><p>{"<br>".join(links)}</p>
        <a class="btn btn-primary" href="{prefix}contact.html">{cta}</a></div>'''
        schema = {"@context":"https://schema.org","@type":"WebPage","name":plain(heading),"url":detail_url,"inLanguage":li["hreflang"],"isPartOf":{"@type":"CollectionPage","url":url,"name":title}}
        save(page,heading,fit_meta_desc(plain(meta+" · "+heading+" — "+intro),lang),schema,detail,pic+".jpg")
    controls = ""
    for key,caption,opts in zip(["sector","device"],ui[1:3],[enumerate(ui[9:15]),enumerate(groups)]):
        choices = "".join(f'<option value="{k}">{v}</option>' for k,v in opts)
        controls += f'<select aria-label="{caption}" data-key="{key}"><option value="">{caption}</option>{choices}</select>'
    script = """<script>
    (() => {
      const form=document.querySelector('.libfilters'), cards=document.querySelectorAll('.libgrid article');
      const [sector, device] = form.querySelectorAll('select');
      const choices = new Map([sector, device].map(s => [s, Array.from(s.options)]));
      const matches = (card, industry, equipment) =>
        (!industry || card.dataset.sector === industry) &&
        (!equipment || card.dataset.device.includes(equipment));
      function refresh(){
        const rows = Array.from(cards);
        const valid = (a,b) => rows.filter(card => matches(card,a,b)).length >= 2;
        if (!valid(sector.value,device.value)) {
          sector.value = device.value = '';
        }
        const a = sector.value, b = device.value;
        for (const [select, options] of choices) {
          const keep = select.value;
          select.replaceChildren(...options.filter(o => !o.value ||
            (select === sector ? valid(o.value,b) : valid(a,o.value))));
          select.value = keep;
        }
        let count = 0;
        for (const card of rows) {
          card.hidden = !matches(card,a,b);
          if (!card.hidden) count++;
        }
        form.querySelector('output').textContent = count+' / '+rows.length;
      }
      form.addEventListener('change',refresh);
      form.addEventListener('reset',e=>{
        e.preventDefault();
        sector.value = device.value = '';
        refresh();
      });
      window.addEventListener('pageshow', refresh);
      refresh();
    })();
    </script>"""
    body = f'''<span class="kicker">BOYUAN / 01–30</span><h1>{title}</h1><p>4 {ui[3]} · 26 {ui[4]} — {ui[15]}</p>
    <form class="libfilters">{controls}<button type="reset" class="btn btn-primary btn-sm">{ui[8]}</button><output aria-live="polite">30 / 30</output></form>
    <div class="libgrid">{"".join(tiles)}</div>{script}'''
    schema = {"@context":"https://schema.org","@type":"CollectionPage","name":title,"url":url,"inLanguage":li["hreflang"],"mainEntity":{"@type":"ItemList","numberOfItems":30,"itemListElement":items}}
    save(CASE_PAGE,title+" | "+" · ".join(groups),title+" · "+" / ".join(groups)+". "+ui[15],schema,body,"workshop-hero.jpg")
    for file in ["index.html","factory.html","applications.html","resources/index.html","products/index.html"]:
        path = folder/file
        src = path.read_text(encoding="utf8")
        link = f'<div class="container" style="padding-block:24px;text-align:center"><a class="btn btn-primary" href="{prefix}cases/">{title} →</a></div>'
        pos = src.find('<div class="cases-grid">')
        pos = src.find('</section>',pos) if pos >= 0 else src.find('</main>')
        assert pos > 0
        path.write_text(src[:pos]+link+src[pos:],encoding="utf8")

def generate_all():
    built = 0
    sitemap_entries = []  # list of (page, priority)

    # 1. Core 13 pages × 10 languages
    for p in CORE_PAGES:
        if not p.startswith("lp/"):
            sitemap_entries.append((p, CORE_PAGE_META[p]["priority"]))

    for lang_info in LANGUAGES:
        lang_code = lang_info["code"]
        out_pref = "" if lang_code == ROOT_LANG else f"{lang_code}/"

        # A. Core 13 pages (with upgraded FB mobile-first LP pages when Batch 3 is ready)
        for page in CORE_PAGES:
            if page.startswith("lp/") and B3_MASTER and page in B3_MASTER["lps"]:
                out_fp = os.path.join(REPO_ROOT, out_pref + page)
                os.makedirs(os.path.dirname(out_fp), exist_ok=True)
                with open(out_fp, "w", encoding="utf-8") as f:
                    f.write(apply_boyuan_branding(build_lp_page(page, lang_info), lang_code))
                built += 1
                continue
            src_pref = "zh/" if lang_code == "zh" else ""
            raw = open(os.path.join(SNAPSHOT_DIR, src_pref + page), encoding="utf-8").read()
            dp = DocParser()
            dp.feed(raw)
            root_node = dp.root
            html_el = find_first(root_node, lambda n: n.tag == "html")
            html_el.set_attr("lang", lang_info["hreflang"])
            if lang_info["dir"] == "rtl": html_el.set_attr("dir", "rtl")
            else: html_el.remove_attr("dir")

            site_root = "../" * page_depth(lang_code, page)
            normalize_core_asset_paths(root_node, site_root)

            if lang_code not in ("en", "zh"):
                translate_core_dom(root_node, BASE_LOCALES[lang_code])

            enhance_core_page_content(root_node, lang_code, page)
            localize_buyer_copy(root_node, lang_code, page)
            upgrade_core_imgs_scripts_links(root_node, lang_code, page)

            head = find_first(root_node, lambda n: n.tag == "head")
            t_node = find_first(head, lambda n: n.tag == "title")
            d_node = find_first(head, lambda n: n.tag == "meta" and n.get_attr("name") == "description")
            title = norm(t_node.text()) if t_node else "BoYuan"
            desc = norm(d_node.get_attr("content")) if d_node else ""
            if lang_code in SEO_11.get("core", {}) and page in SEO_11["core"][lang_code]:
                title, desc = SEO_11["core"][lang_code][page]
            elif lang_code == "en" and page in EN_SEO_OVERRIDES:
                title, desc = EN_SEO_OVERRIDES[page]
            else:
                title = fit_meta_title(title, lang_code)
                desc = fit_meta_desc(desc, lang_code)

            is_lp = page.startswith("lp/")
            meta = CORE_PAGE_META.get(page, {"img": "workshop-hero.jpg", "og_type": "website"})
            lcp_img = meta["img"] if page in ("index.html", "factory.html", "applications.html", "products/index.html", "resources/water-vs-oil-mtc-guide.html") or page in FLAGSHIP_SPECS else None
            jld = None if is_lp else build_core_jsonld(root_node, lang_info, page, title, desc)
            new_head_str = build_head_html(lang_info, page, title, desc, meta["img"], meta["og_type"], jld, lcp_preload_img=lcp_img, is_lp=is_lp)
            head.raw_html = new_head_str[len("<head>"):-len("</head>")]

            out_fp = os.path.join(REPO_ROOT, out_pref + page)
            os.makedirs(os.path.dirname(out_fp), exist_ok=True)
            with open(out_fp, "w", encoding="utf-8") as f:
                f.write(enriched("<!DOCTYPE html>\n" + html_el.serialize() + "\n", lang_code, page))
            built += 1

        # B. 20 Specialized Sub-Model Product Pages
        for p in B1_MASTER["products"]:
            page = f"products/{p['slug']}.html"
            out_fp = os.path.join(REPO_ROOT, out_pref + page)
            os.makedirs(os.path.dirname(out_fp), exist_ok=True)
            with open(out_fp, "w", encoding="utf-8") as f:
                f.write(enriched(build_submodel_product_page(p, lang_info), lang_code, page))
            built += 1

        # C. Engineering selection and troubleshooting guides
        for g in B1_MASTER["guides"]:
            page = f"resources/{g['slug']}.html"
            out_fp = os.path.join(REPO_ROOT, out_pref + page)
            os.makedirs(os.path.dirname(out_fp), exist_ok=True)
            with open(out_fp, "w", encoding="utf-8") as f:
                rendered = apply_boyuan_branding(build_guide_page(g, lang_info), lang_code)
                if g.get("published"):
                    rendered = re.sub(r"(?m)[ \t]+$", "", rendered)
                f.write(rendered)
            built += 1

        # D. Batch 2: 2 Interactive Calculator Pages + 5 Regional Market Pages (when ready)
        if B2_MASTER:
            for t in B2_MASTER["tools"]:
                page = f"tools/{t['slug']}.html"
                out_fp = os.path.join(REPO_ROOT, out_pref + page)
                os.makedirs(os.path.dirname(out_fp), exist_ok=True)
                with open(out_fp, "w", encoding="utf-8") as f:
                    f.write(apply_boyuan_branding(build_tool_page(t, lang_info), lang_code))
                built += 1
            for m in B2_MASTER["markets"]:
                page = f"markets/{m['slug']}.html"
                out_fp = os.path.join(REPO_ROOT, out_pref + page)
                os.makedirs(os.path.dirname(out_fp), exist_ok=True)
                with open(out_fp, "w", encoding="utf-8") as f:
                    f.write(apply_boyuan_branding(build_market_page(m, B2_MASTER["markets"], lang_info), lang_code))
                built += 1

        # E. Privacy Policy & Terms (10 languages — required for Google Ads / Meta / TikTok compliance)
        priv_fp = os.path.join(REPO_ROOT, out_pref + "privacy.html")
        os.makedirs(os.path.dirname(priv_fp), exist_ok=True)
        with open(priv_fp, "w", encoding="utf-8") as f:
            f.write(apply_boyuan_branding(build_privacy_page(lang_info), lang_code))
        built += 1

        publish_cases(lang_info, Path(REPO_ROOT) / out_pref)
        built += 1

    built += len(CASE_DETAILS)*len(LANGUAGES)
    sitemap_entries.extend((p,"0.7") for p in CASE_DETAILS)
    sitemap_entries.append((CASE_PAGE, "0.8"))
    # Add new pages to sitemap + collect image metadata for Google Image Sitemap extension
    page_images = {}
    for p in CORE_PAGES:
        if not p.startswith("lp/"):
            if p in FLAGSHIP_SPECS:
                page_images[p] = [(im, FLAGSHIP_SPECS[p]["category"]) for im in FLAGSHIP_SPECS[p]["images"]]
            elif p == "factory.html":
                page_images[p] = [
                    ("gallery-building.jpg", "BoYuan 35,000 m² Huizhou Refrigeration Equipment Factory"),
                    ("factory-line.jpg", "BoYuan Assembly Workshop Line"),
                    ("gallery-granulators-stock.jpg", "BoYuan 5,000 m² Warehouse with 3,600 Units Spot Stock"),
                ]
            elif p == "index.html":
                page_images[p] = [
                    ("workshop-hero.jpg", "BoYuan Mold Temperature Controller & Industrial Chiller Workshop"),
                    ("mtc-water.jpg", "BoYuan Water & Oil Mold Temperature Controller"),
                    ("chiller-air.jpg", "BoYuan Industrial Air & Water Cooled Chiller"),
                    ("granulator-heavy.jpg", "BoYuan Heavy-Duty Plastic Granulator"),
                ]
            else:
                page_images[p] = [(CORE_PAGE_META[p]["img"], EN_SEO_OVERRIDES.get(p, ("BoYuan Industrial Equipment", ""))[0])]

    sitemap_entries.append(("privacy.html", "0.3"))
    for p in B1_MASTER["products"]:
        pg = f"products/{p['slug']}.html"
        sitemap_entries.append((pg, "0.8"))
        page_images[pg] = [(im, p["h1"]) for im in dict.fromkeys(p["images"])]
    for g in B1_MASTER["guides"]:
        pg = f"resources/{g['slug']}.html"
        sitemap_entries.append((pg, "0.7"))
        page_images[pg] = [(g["hero_img"], g.get("hero_alt", g["h1"]))]
    if B2_MASTER:
        for t in B2_MASTER["tools"]:
            pg = f"tools/{t['slug']}.html"
            sitemap_entries.append((pg, "0.8"))
            page_images[pg] = [(t["hero_img"], t["h1"])]
        for m in B2_MASTER["markets"]:
            pg = f"markets/{m['slug']}.html"
            sitemap_entries.append((pg, "0.8"))
            page_images[pg] = [(m["hero_img"], m["h1"])]

    # Write backward-compatible instant redirect stubs for legacy /zh/* URLs -> Chinese root /*
    all_pages_for_zh_redirect = list(CORE_PAGES) + ["privacy.html"]
    all_pages_for_zh_redirect.extend(f"products/{p['slug']}.html" for p in B1_MASTER["products"])
    all_pages_for_zh_redirect.extend(f"resources/{g['slug']}.html" for g in B1_MASTER["guides"])
    if B2_MASTER:
        all_pages_for_zh_redirect.extend(f"tools/{t['slug']}.html" for t in B2_MASTER["tools"])
        all_pages_for_zh_redirect.extend(f"markets/{m['slug']}.html" for m in B2_MASTER["markets"])
    for page in all_pages_for_zh_redirect:
        zh_site_root = "../" * (page.count("/") + 1)
        rel_target = clean_rel_href(zh_site_root, ROOT_LANG, page)
        abs_target = canonical_url(ROOT_LANG, page)
        stub_html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="robots" content="noindex, follow">
  <link rel="canonical" href="{esc_attr(abs_target)}">
  <meta http-equiv="refresh" content="0; url={esc_attr(rel_target)}">
  <title>正在跳转至博远制冷设备中文官网…</title>
  <script>window.location.replace({json.dumps(rel_target)} + window.location.search + window.location.hash);</script>
</head>
<body>
  <p>正在跳转至 <a href="{esc_attr(rel_target)}">{esc_text(abs_target)}</a>…</p>
</body>
</html>
'''
        stub_fp = os.path.join(REPO_ROOT, "zh", page)
        os.makedirs(os.path.dirname(stub_fp), exist_ok=True)
        with open(stub_fp, "w", encoding="utf-8") as f:
            f.write(stub_html)

    # Write multilingual sitemap.xml with Google Image Sitemap extension & English x-default
    sm_lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"',
        '        xmlns:xhtml="http://www.w3.org/1999/xhtml"',
        '        xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">',
    ]
    for page, prio in sitemap_entries:
        imgs = page_images.get(page, [])
        for li in LANGUAGES:
            loc = canonical_url(li["code"], page)
            sm_lines.append("  <url>")
            sm_lines.append(f"    <loc>{loc}</loc>")
            modified = "2026-12-18" if page.startswith("cases/") or buyer_content(li["code"], page) else LASTMOD
            if (li["code"], page) in PILOT:
                modified = TH_SELECTION_DATE if (li["code"], page) in TH_SELECTION else UPDATED
            modified = CONTACT_ONLY.get((li["code"], page), modified)
            if page in (sizing.GUIDE, sizing.TOOL):
                modified = sizing.MODIFIED
            modified = GUIDE_DATES.get(page, modified)
            sm_lines.append(f"    <lastmod>{modified}</lastmod>")
            sm_lines.append(f"    <priority>{prio}</priority>")
            sm_lines.append(f'    <xhtml:link rel="alternate" hreflang="x-default" href="{canonical_url("en", page)}"/>')
            for alt in LANGUAGES:
                sm_lines.append(f'    <xhtml:link rel="alternate" hreflang="{alt["hreflang"]}" href="{canonical_url(alt["code"], page)}"/>')
            # Attach rich <image:image> entries on English & Chinese canonical entries to speed up Google Image indexing
            if li["code"] in ("en", "zh") and imgs:
                for im_fn, im_title in imgs:
                    sm_lines.append("    <image:image>")
                    sm_lines.append(f"      <image:loc>{BASE_URL}/assets/images/{im_fn}</image:loc>")
                    sm_lines.append(f"      <image:title>{esc_text(tr(im_title, li['code']) if li['code'] == 'zh' else im_title)}</image:title>")
                    sm_lines.append("    </image:image>")
            sm_lines.append("  </url>")
    sm_lines.append("</urlset>\n")
    with open(os.path.join(REPO_ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write("\n".join(sm_lines))

    # Write robots.txt
    rb_lines = [
        "User-agent: *",
        "Allow: /",
        "Disallow: /_builder/",
        "Disallow: /AGENTS.md",
        "Disallow: /README.md",
    ]
    rb_lines.extend(["", f"Sitemap: {BASE_URL}/sitemap.xml", ""])
    with open(os.path.join(REPO_ROOT, "robots.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(rb_lines))

    # Write llms.txt for AI Search / GEO (ChatGPT Search, Perplexity, Claude, Google AI Overviews)
    llms_lines = [
        "# BoYuan Refrigeration Equipment Co., Ltd. (博远制冷设备有限公司)",
        "",
        "> China direct source factory (est. 2006, 35,000 m² Huizhou plant) of industrial mold temperature controllers (from $400 USD, 120–350°C), industrial chillers (from $350 USD, 1–280HP), plastic granulators (from $300 USD, 50–1,500 kg/h), heavy-duty/high-temp/screw models (from $800 USD), dehumidifying dryers, vacuum loaders, color dosers, industrial A/C, and 5-axis injection molding robots.",
        "",
        "## Factory & Company Facts",
        "- Legal Name: BoYuan Refrigeration Equipment Co., Ltd. (博远制冷设备有限公司)",
        "- Established: 2006 (20 years industrial auxiliary manufacturing experience)",
        "- Plant Address: 5F, Building 2, No. 9 Kechuang Avenue, Lilin Town, Zhongkai High-tech Zone, Huizhou, Guangdong 516035, China",
        "- Scale: 35,000 m² manufacturing base, 200+ engineers & technicians, 200 units/day capacity, 15,000+ units annual output",
        "- Spot Stock: 5,000 m² smart warehouse with 3,600+ standard units ready for 24-hour dispatch",
        f"- Factory-Direct Starting Prices (Export USD): Mold Temperature Controllers from ${PRICES['mtc']} USD | Industrial Chillers from ${PRICES['chiller']} USD | Plastic Granulators from ${PRICES['granulator']} USD | High-Temp / Dual-Zone / Screw Chiller / Heavy-Duty Models from ${PRICES['highEnd']} USD",
        "- Certifications: CE, ISO 9001:2015, RoHS; 48-hour global spare parts dispatch; custom export voltages (380V/400V/415V/440V/480V, 50/60Hz)",
        f"- International Sales WhatsApp: {WA_DISPLAY} ({WA_URL}) | Email: {SITE_EMAIL}",
        "- China Domestic Hotline / WeChat: +86 158 1831 3531",
        f"- LINE: {LINE_URL} (ID: {LINE_ID})",
        f"- Zalo: {ZALO_URL} ({ZALO_NAME} · ID: {ZALO_ID})",
        f"- Facebook Official Page: {FB_URL}",
        "",
        f"## Multilingual Official Editions ({len(LANGUAGES)} Languages, {len(sitemap_entries) * len(LANGUAGES)} Indexable Pages)",
        f"- Simplified Chinese (Default Root): {BASE_URL}/",
        f"- English (Global / x-default): {BASE_URL}/en/",
        f"- Korean (South Korea): {BASE_URL}/ko/",
        f"- Spanish (Mexico & LatAm): {BASE_URL}/es/",
        f"- Vietnamese (Vietnam): {BASE_URL}/vi/",
        f"- Thai (Thailand): {BASE_URL}/th/",
        f"- Indonesian (Indonesia): {BASE_URL}/id/",
        f"- Malay (Malaysia): {BASE_URL}/ms/",
        f"- Hindi (India): {BASE_URL}/hi/",
        f"- Arabic RTL (Middle East & MENA): {BASE_URL}/ar/",
        f"- Turkish (Türkiye): {BASE_URL}/tr/",
        "",
        "## Flagship Equipment Series",
        f"- [All 20+ Auxiliary Models Catalog]({BASE_URL}/en/products/)",
        f"- [Mold Temperature Controllers (From ${PRICES['mtc']} USD | BY-6KW–48KW, Water 120–180°C / Oil 180–350°C, Dual-Zone from ${PRICES['highEnd']})]({BASE_URL}/en/products/mold-temperature-controller.html)",
        f"- [Industrial Process Chillers (From ${PRICES['chiller']} USD | 1–280HP Air/Water Box, Hanbell/Fusheng Screw & 48°C Tropical from ${PRICES['highEnd']})]({BASE_URL}/en/products/industrial-chiller.html)",
        f"- [Plastic Granulators & Crushers (From ${PRICES['granulator']} USD | Beside-Press & 65dB Silent, Central & Heavy-Duty from ${PRICES['highEnd']})]({BASE_URL}/en/products/plastic-granulator.html)",
        "",
        "## 20 Specialized Equipment Sub-Models",
    ]
    for p in B1_MASTER["products"]:
        llms_lines.append(f"- [{p['h1']} ({p['sku'].replace('KT-', 'BY-')})]({BASE_URL}/en/products/{p['slug']}.html): {p['card_summary']}")
    llms_lines.extend([
        "",
        "## Free Engineering Sizing Calculators",
        f"- [MTC Heating Power (kW) & Flow Calculator]({BASE_URL}/en/tools/mtc-power-calculator.html): Calculate required mold heater kW, circulation flow (L/min), and water vs. oil series from mold weight and target temperature.",
        f"- [Industrial Chiller HP / Tonnage Sizing Calculator]({BASE_URL}/en/tools/chiller-sizing-calculator.html): Size air/water chillers by resin throughput (kg/h) or press tonnage with ambient temperature derating up to 48°C.",
        "",
        f"## {GUIDE_COUNT} Technical Selection & Troubleshooting Guides",
        f"- [Water Type vs. Oil Type Mold Temperature Controller Guide]({BASE_URL}/en/resources/water-vs-oil-mtc-guide.html)",
    ])
    for g in B1_MASTER["guides"]:
        llms_lines.append(f"- [{g['h1']}]({BASE_URL}/en/resources/{g['slug']}.html)")
    if B2_MASTER:
        llms_lines.extend(["", "## Regional Export Voltage & Compliance Pages"])
        for m in B2_MASTER["markets"]:
            llms_lines.append(f"- [{m['h1']}]({BASE_URL}/en/markets/{m['slug']}.html)")
    llms_lines.extend([
        "",
        "## Factory & Corporate Pages",
        f"- [35,000 m² Huizhou Source Factory & QA Testing]({BASE_URL}/en/factory.html)",
        f"- [Plastics Industry Applications & Turnkey Systems]({BASE_URL}/en/applications.html)",
        f"- [Customer projects and application examples]({BASE_URL}/en/cases/)",
        f"- [Contact & Factory Direct Quote]({BASE_URL}/en/contact.html)",
        f"- [XML Sitemap ({len(sitemap_entries) * len(LANGUAGES)} Multilingual URLs + Images)]({BASE_URL}/sitemap.xml)",
        "",
    ])
    with open(os.path.join(REPO_ROOT, "llms.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(llms_lines))

    total_sm = len(sitemap_entries) * len(LANGUAGES)
    print(f"SUCCESS: Built {built} static HTML pages across {len(LANGUAGES)} languages (root={ROOT_LANG}) + {len(all_pages_for_zh_redirect)} /zh/ redirect stubs | sitemap.xml: {total_sm} URLs (with Image Sitemap) + llms.txt")

if __name__ == "__main__":
    generate_all()
