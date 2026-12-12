# Changelog

All notable changes to this project are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versioning is [SemVer](https://semver.org/).

## [1.0.0] — 2026-12-12

### Added

- `templates/astro-starter/` — a standalone, buildable Astro 7.5.1 bilingual B2B site:
  - six pages per locale (home, products, projects, about, FAQ, contact) plus dynamic product detail routes and a branded 404
  - `Seo.astro` emitting canonical, hreflang plus `x-default`, Open Graph, Twitter card and page-level JSON-LD (Organization / Product / BreadcrumbList / FAQPage)
  - `InquiryForm.astro` with Web3Forms submit, honeypot, status region and automatic `mailto:` fallback when no access key is configured
  - industrial design system in a single `global.css` (no Tailwind, no UI kit, no third-party fonts)
  - `public/_headers`, `public/_redirects`, generated `sitemap-index.xml` and `robots.txt`
  - GitHub Actions workflow deploying `dist/` to Cloudflare Pages
- `scripts/scaffold_astro.py` — copies the template, substitutes brand placeholders, adds locale page trees, optionally installs and builds
- `scripts/gh_api.py`, `scripts/cloudflare_api.py`, `scripts/creds.py`, `scripts/process_images.py` — repo provisioning, Pages automation, credential storage, image pipeline
- `SKILL.md` — ten gated stages with a mandatory local build gate
- `references/00`, `04`, `07`, `09` rewritten for Astro 7; `01`, `02`, `03`, `05`, `06`, `08`, `10` ported from the Hugo edition
- `assets/ui-preview/` — four standalone HTML homepage concepts (industrial, catalog, bold, apple-minimal)

### Changed from the Hugo edition

- Build verification moved from "cloud only" to a local `npm install && npm run build` gate
- Content moved from Markdown front matter to typed data files, so a missing translation falls back to English instead of rendering empty
- GitHub operations go through the REST API (no `gh` CLI dependency); Cloudflare Pages build target is `npm run build` → `dist`

### Verified

- Clean `npm ci` (190 packages) then `npm run build`: 29 pages across `en` / `zh` / `vi`
- No horizontal overflow at a 500 px viewport
