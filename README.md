# BoYuan Refrigeration Equipment Official Website (`moldtempsys.com`)

Multilingual B2B static website for **BoYuan Refrigeration Equipment Co., Ltd. (博远制冷设备有限公司)** — source manufacturer of industrial mold temperature controllers (120–350°C), industrial chillers (1–280HP), plastic granulators (50–1,500 kg/h), and complete plastics auxiliary equipment.

- **Live Site**: https://moldtempsys.com/
- **Languages (11)**: `zh` (root `/`), `en` (`/en/`), `ko` (`/ko/`), `es` (`/es/`), `vi` (`/vi/`), `th` (`/th/`), `id` (`/id/`), `ms` (`/ms/`), `hi` (`/hi/`), `ar` (`/ar/`, RTL), `tr` (`/tr/`)
- **Total Pages**: 616 active static HTML pages + 56 `/zh/` redirect stubs + `sitemap.xml` (583 indexable URLs + Image Sitemap) + `llms.txt`

## Quick Rebuild & Deploy

> **For AI coding agents (Antigravity, Cursor, Claude Code, Windsurf, Trae, etc.)**: Please read [`AGENTS.md`](./AGENTS.md) first before making any edits.

```bash
# Rebuild all 616 pages, sitemap.xml, robots.txt, and llms.txt (Python 3 stdlib, Pillow optional)
python3 _builder/build_full_site.py

# Push to main to auto-deploy via GitHub Pages
git add -A && git commit -m "Update site" && git push origin main
```
