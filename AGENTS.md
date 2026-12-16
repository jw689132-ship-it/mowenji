# AGENTS.md — BoYuan Refrigeration Equipment (`moldtempsys.com`)

This file is the authoritative handover & engineering handbook for any AI coding agent or developer continuing work on this repository (`jw689132-ship-it/mowenji`). **Read this file completely before modifying anything.**

---

## 1. Project Overview

- **Company**: BoYuan Refrigeration Equipment Co., Ltd. (`博远制冷设备有限公司`)
- **Factory Address**: 5F, Building 2, No. 9 Kechuang Avenue, Lilin Town, Zhongkai High-tech Zone, Huizhou, Guangdong 516035, China (`广东省惠州市仲恺高新区沥林镇科创大道9号（2号厂房）5楼`)
- **Factory Facts**: Established 2006 (20 yrs experience), 35,000 m² manufacturing base, 200+ engineers & technicians, 200 units/day capacity, 15,000+ annual output, 5,000 m² warehouse with 3,600 standard units in stock (24h dispatch), CE / ISO 9001:2015 / RoHS.
- **Production Domain**: `https://moldtempsys.com/` (GitHub Pages on branch `main`, HTTPS enforced, custom domain in `CNAME`, `.nojekyll` enabled).
- **Architecture**: Static **11-language** B2B SEO site (**616 active pages + 56 `/zh/` redirect stubs + `404.html` = 673 HTML files**):
  - **Root (`/`)**: Simplified Chinese (`zh`, `zh-CN`) — default root language with 4-provider parallel Geo-IP auto-switching (`assets/js/i18n.js`).
  - **10 International Editions**: `/en/` (`x-default`), `/ko/` (한국어), `/es/`, `/vi/`, `/th/`, `/id/`, `/ms/`, `/hi/`, `/ar/` (RTL), `/tr/`.
  - **Legacy `/zh/*` Redirects**: 56 instant `window.location.replace` + canonical redirect stubs pointing to root `/*`.
  - **56 Pages per Language**:
    - 10 core pages (`index.html`, `applications.html`, `factory.html`, `contact.html`, `products/index.html`, 3 flagship product pages, `resources/index.html`, `resources/water-vs-oil-mtc-guide.html`)
    - 3 mobile-first ad landing pages (`lp/*.html`, `noindex, nofollow`, disallowed in `robots.txt`)
    - 20 specialized sub-model product pages (`products/<slug>.html`)
    - 15 engineering selection & troubleshooting guides (`resources/<slug>.html`)
    - 2 interactive calculators (`tools/mtc-power-calculator.html`, `tools/chiller-sizing-calculator.html`)
    - 5 regional export market pages (`markets/*.html`)
    - 1 privacy policy page (`privacy.html`)

---

## 2. CRITICAL NON-NEGOTIABLE RULES (DO NOT BREAK!)

### Rule A — Chinese Root (`/`, 56 Pages) Strict Isolation
- **Contact method**: **WeChat QR (`assets/images/wechat-qr.webp`) + Phone (`158-1831-3531`) ONLY**.
- **PC right-side floating dock**: Always-visible floating WeChat QR card (`.pc-float-qr-card`, no hover needed).
- **Button color & deduplication**: Brand orange (`#EA580C`) buttons; NEVER render duplicate adjacent WeChat consultation buttons.
- **STRICTLY FORBIDDEN on Chinese UI**: ZERO WhatsApp, ZERO LINE, ZERO Zalo, ZERO Facebook links, ZERO inquiry forms (`lead-form`), and ZERO USD prices (`product-price-box` / `pd-price-card` / `lp-price-pill`).

### Rule B — All 10 Non-Chinese Languages (`en, ko, es, vi, th, id, ms, hi, ar, tr` — 560 Pages)
- **Unified Email**: `lyl312849@gmail.com` everywhere (ZERO legacy `sales@boyuan-cooling.com` or `sales@krontherm.com`).
- **WhatsApp**: `+86 135 2792 4231` (`https://wa.me/8613527924231?s=p`), with scannable QR (`assets/images/whatsapp-qr.jpg`/`.webp`) on hover/click across non-ZH pages.
- **Facebook Official Page**: `https://www.facebook.com/share/1Px76ThkbB/?mibextid=wwXIfr` (external link allowed & expected).
- **LINE QR & Zalo QR Interaction (CRITICAL UX RULE)**:
  - **LINE**: `assets/images/line-qr.webp` (`640×640`), ID: `ZYuceMzYcw`.
  - **Zalo**: `assets/images/zalo-qr.webp?v=2` (`640×640` clean cropped white-bg square), Account Name: `Lý Ngọc Linh`, ID: `1nq85luob3xya`.
  - **NEVER add clickable outbound `href="https://line.me/..."` or `href="https://zaloapp.com/..."` links!** Clicking QR codes must NOT redirect desktop buyers to LINE/Zalo's official website.
  - **REQUIRED interaction**: Desktop mouse hover displays enlarged QR popup (`.qr-hover-pop` / `.intl-qr-pop`); click/tap on both PC and mobile opens the in-page centered QR Zoom Lightbox (`#qrZoomModal` via `data-qr-zoom="line|zalo"` in `assets/js/main.js`) with a one-click **Copy ID** button.
- **Real Factory-Direct Export Pricing (Non-Chinese 10 Languages ONLY)**:
  - Maintained in `assets/js/site-config.js` (`prices: { mtc: 400, chiller: 350, granulator: 300, highEnd: 800 }`): standard MTC `$400+`, standard Chiller `$350+`, standard Granulator `$300+`, high-end models (180°C pressurized water, 350°C thermal oil, dual-zone, die casting, extrusion TCU, negative pressure, screw chillers, 48°C tropical, low-temp glycol, central/heavy/film granulators) `$800+`. Keep visible and meta prices synced. Do not fabricate offers from model counts or assert inventory without verified data.
- **Google Sheets Webhook & Zero-Loss Form Mode**:
  - `assets/js/main.js` natively supports Google Apps Script Web App (`https://script.google.com/macros/s/.../exec`) via CORS-preflight-free `Content-Type: text/plain;charset=utf-8` + explicit JSON acknowledgement for leads, logs full organic+UTM session attribution & optional channel clicks (`trackClicksToSheet: true`), and provides a zero-loss pre-filled WhatsApp + Email dispatch fallback whenever `formEndpoint` is blank (never silently swallowing leads).
- **Centralized Frontend Config**: `assets/js/site-config.js` holds phone/email/social IDs/prices/video URLs/webhook URL. Keep constants in `_builder/build_full_site.py` in sync with `assets/js/site-config.js`.

### Rule C — Google SEO, Geo-IP & Verification Permanence
- **Google Search Console Verification**: NEVER remove `<meta name="google-site-verification" content="fccVFhGfjtQw5V2XIYR3fuqi130REZJwgJzENyDpag4">` from the 11 language homepages (`build_head_html` in `_builder/build_full_site.py`).
- **Geo-IP Auto-Switching**: Maintained in `assets/js/i18n.js` (4 parallel HTTPS Geo-IP providers racing + timezone/browser fallback; includes `KR → ko`, `VN → vi`, `TH → th`, `ID → id`, `MY → ms`, `IN → hi`, `TR → tr`, `MX/ES/LATAM → es`, `MENA → ar`, `CN/HK/TW/MO/SG → zh`). Supports `?geo=KR` / `?geo=VN` query override for testing.
- **Keep Infrastructure Files Intact**: `CNAME` (`moldtempsys.com`), `.nojekyll`, `404.html`, `site.webmanifest`, `robots.txt` (must disallow `/_builder/`, `/AGENTS.md`, `/README.md`, with LP pages crawlable for noindex), `sitemap.xml` (583 URLs + 12 `hreflang` alternates each + Google Image Sitemap), and `llms.txt`.
- **Cache Busting**: Whenever editing `assets/css/styles.css` or `assets/js/*.js`, bump the `?v=YYYYMMDD` query string in `_builder/build_full_site.py` so CDN/browser caches refresh immediately.

---

## 3. Build & Deploy Workflow (Single Source of Truth)

**NEVER hand-edit generated `.html` pages directly** — they will be overwritten on the next build.

### Directory Map
```text
_builder/
  build_full_site.py          # Master 11-language static site generator (zero-dependency Python 3)
  seo_overrides_11lang.json   # Bespoke 11-language high-CTR Titles/Descriptions, Homepage H1s & Price Strips
  img_dims_cache.json         # Cached image dimensions (fallback if Pillow is not installed)
  multichannel_i18n.json      # Shared multi-channel, social QR, LP fast-strip, & privacy i18n (11 langs)
  brochure_catalog_i18n.json  # 8-series auxiliary equipment brochure showcase (zh/en/ko)
  src_snapshot/               # Clean source HTML templates for core pages (en + zh)
  locales_json/               # Base UI & core page translations (ko, es, vi, th, id, ms, hi, ar, tr)
  batch1/                     # 20 sub-models + 15 guides master English JSON + 10 language translations
  batch2/                     # 2 calculators + 5 regional markets master JSON + 10 language translations
  batch3/                     # 3 upgraded mobile LP pages master JSON + 10 language translations
assets/
  css/styles.css              # Master stylesheet
  js/site-config.js           # Central editable config (WhatsApp, email, LINE/Zalo IDs, FB, prices, videos, webhook)
  js/i18n.js                  # Geo-IP detection + language switcher + runtime localization helper
  js/main.js                  # Modals, QR zoom lightbox + Copy ID, filters, Google Sheets webhook forms, tracking
  js/calculators.js           # Interactive MTC kW & Chiller HP/tonnage calculators
  js/locales/*.js             # Runtime locale packs (9 non-en/zh languages, including ko.js)
  images/                     # WebP + JPG dual-format product, workshop, logo & QR assets
```

### Standard Rebuild & Publish Commands
```bash
# 1. Rebuild all 616 active pages + 56 /zh/ redirect stubs + sitemap.xml + robots.txt + llms.txt
python3 _builder/build_full_site.py

# 2. Verify JavaScript syntax
for f in assets/js/*.js assets/js/locales/*.js; do node --check "$f"; done

# 3. Commit & push to main (GitHub Pages deploys automatically to https://moldtempsys.com/ in ~30s)
git add -A
git commit -m "Describe your update"
git push origin main
```

---

## 4. Common Maintenance Recipes

- **Update email, WhatsApp, LINE ID, Zalo Name/ID, Facebook URL, or Video URLs**:
  1. Edit `assets/js/site-config.js`
  2. Update the matching constants (`SITE_EMAIL`, `LINE_ID`, `ZALO_NAME`, `ZALO_ID`, `FB_URL`) near line 335 of `_builder/build_full_site.py`
  3. Bump `?v=` cache-buster in `_builder/build_full_site.py`
  4. Run `python3 _builder/build_full_site.py` and push to `main`.
- **Replace a QR image (WeChat / LINE / Zalo)**:
  - Save both clean 1:1 `640×640` `.jpg` and `.webp` in `assets/images/`, verify scanability with `zbarimg`, increment `?v=` query on the image URL in `_builder/build_full_site.py` and `assets/js/main.js`, rebuild & push.
- **Add a new Technical Guide or Shipment Case Study (all 11 languages)**:
  - Add the English object to `_builder/batch1/master_batch1_en.json` and string IDs to `catalog_batch1.json` + all 10 files in `_builder/batch1/translations/`, update `LASTMOD` in `_builder/build_full_site.py`, rebuild & push (auto-adds to `sitemap.xml`, `llms.txt`, and `resources/index.html`).
- **Add a 12th Language (e.g., Japanese `ja` or German `de`)**:
  - Mirror the Korean (`ko`) implementation across: `LANGUAGES` / `PRICE_I18N` / loaders in `_builder/build_full_site.py`, `_builder/locales_json/<lang>.json`, `assets/js/locales/<lang>.js`, `_builder/batch{1,2,3}/translations/<lang>.json`, `_builder/multichannel_i18n.json`, `assets/js/i18n.js` (country/timezone map), and `404.html`.
