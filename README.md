# Foreign Trade Astro Site Builder

**A production-ready Astro 7 template + agent skill for B2B export websites.** Bilingual (English / 中文, plus vi / ru / es / ar), SEO-complete, zero third-party requests, built to turn traffic into inquiries instead of just looking good.

![Astro](https://img.shields.io/badge/Astro-7.5.1-FF5D01?logo=astro&logoColor=white)
![Node](https://img.shields.io/badge/Node-%E2%89%A522.23.4-339933?logo=node.js&logoColor=white)
![i18n](https://img.shields.io/badge/i18n-EN%20%7C%20ZH%20%7C%20VI%20%7C%20RU-0B3C5D)
![Runtime](https://img.shields.io/badge/runtime-zero%20JS%20by%20default-1C1F26)
![License](https://img.shields.io/badge/License-MIT-green)

An Astro 7 rewrite of [lesu66/foreign-trade-site-builder](https://github.com/lesu66/foreign-trade-site-builder) (Hugo + WordPress edition, MIT). Same battle-tested workflow and copy standards, new stack — and a build you can actually verify locally before you push.

---

## 🖼️ Preview

![Home page](docs/media/preview-home.png)

![Product listing](docs/media/preview-products.png)

<img src="docs/media/preview-mobile-vi.png" alt="Vietnamese mobile view" width="320">

*Screenshots show the template with placeholder brand data. Real photos and copy come from the client.*

---

## ✨ Features

- 🚀 **Astro 7 static output** — pure HTML/CSS/JS, no server, no hydration cost
- 🌍 **Route-based i18n** — `/en/`, `/zh/`, `/vi/` … with `hreflang`, `x-default` and a working language switcher
- 🔍 **SEO complete out of the box** — canonical, Open Graph, Twitter card, generated `sitemap-index.xml`, `robots.txt`, and four JSON-LD types (Organization / Product / BreadcrumbList / FAQPage)
- 🧱 **Data-driven content** — products, cases and FAQ in typed TypeScript; adding one product generates its pages in every locale
- 📝 **An RFQ form that never loses a lead** — Web3Forms submit, automatic `mailto:` fallback when no key is set, hidden honeypot, `role="status"` feedback
- 🎨 **Industrial design system** — one CSS file, CSS variables, mono numerals, hairline rules; no Tailwind, no UI kit, no Google Fonts
- 📱 **Responsive to 360px** — sticky header collapses to a hamburger, grids go single-column, spec tables stay readable
- 🖼️ **Engineering-drawing placeholders** — SVG stand-ins for product/case/hero photos, so a fresh project never shows broken images
- ⚙️ **Deploy-ready** — `_headers`, `_redirects` for legacy 301s, and a Cloudflare Pages GitHub Action

---

## 📄 Pages Included

| Route | Contents |
|---|---|
| `/{lang}/` | Hero with spec chips, stats band, product grid, capability block, case rows, FAQ teaser, RFQ form |
| `/{lang}/products/` | Product range with category kickers and summaries |
| `/{lang}/products/{slug}/` | Spec table, design notes, applications, related products, RFQ |
| `/{lang}/projects/` | Delivered projects with volume / pressure / temperature / units / year |
| `/{lang}/about/` | Company story, process flow, certification table |
| `/{lang}/faq/` | Long-tail Q&A with FAQPage structured data |
| `/{lang}/contact/` | Contact cards, response-time promise, RFQ form |
| `/404` | Branded 404 that routes visitors back into the funnel |

Pages are duplicated per locale by thin 3-line files that import a shared page component — edit the component once, every language follows.

---

## 🚀 Quick Start

### 1. Clone

```bash
git clone https://github.com/prettyskill/foreign-trade-astro-site-builder.git
cd foreign-trade-astro-site-builder
```

### 2. Generate a site from the template

```bash
python scripts/scaffold_astro.py \
  --out ../my-site \
  --brand "ACME Chemical Equipment Co., Ltd." \
  --short ACME \
  --domain acme-reactors.com \
  --keyword "chemical reactor" \
  --email sales@acme-reactors.com \
  --phone "+86 138 0000 0000" \
  --whatsapp 8613800001234 \
  --locales en,zh --install --build
```

Or copy `templates/astro-starter/` and edit it by hand — the template is standalone and builds as-is.

### 3. Run it

```bash
cd ../my-site
npm install
npm run dev      # http://localhost:4321/en/
npm run build    # → dist/
npm run preview
```

---

## 📁 Project Structure

```
foreign-trade-astro-site-builder/
├── SKILL.md                    # Agent playbook: ten gated stages, hard rules
├── references/                 # 11 expert manuals, loaded on demand
│   ├── 00-workflow-gates.md    # Stage machine and gate conditions
│   ├── 01-intake-questions.md  # Intake checklist + 6-question discovery
│   ├── 02-asset-ingest.md      # Multi-source asset parsing, image pipeline
│   ├── 03-ui-preview.md        # Preview variants and sign-off flow
│   ├── 04-astro-playbook.md    # Astro 7 specifics, pitfalls, error table
│   ├── 05-wordpress-playbook.md
│   ├── 06-copywriting-b2b.md   # B2B English copy rules
│   ├── 07-deploy-github.md     # GitHub + Cloudflare Pages / Vercel / Supabase
│   ├── 08-seo-rules.md         # 100 SEO / performance / compliance rules
│   ├── 09-delivery-doc.md      # Handover spec, seven ledgers
│   └── 10-credentials.md       # Credential storage and disposal
├── scripts/
│   ├── scaffold_astro.py       # Template → project generator
│   ├── gh_api.py               # GitHub REST: create repo, push, secret scan
│   ├── cloudflare_api.py       # Cloudflare Pages automation
│   ├── creds.py                # Credential set / get / check / purge
│   └── process_images.py       # Resize, WebP, classify, QC report
├── templates/astro-starter/    # The site itself
│   ├── astro.config.mjs        # site, i18n routing, sitemap
│   ├── src/consts.ts           # Brand, contacts, stats, hero — single source
│   ├── src/i18n.ts             # Locales + UI strings per language
│   ├── src/data/               # products.ts / projects.ts / faq.ts
│   ├── src/components/         # Seo, Header, Footer, InquiryForm, Breadcrumbs…
│   ├── src/pages/{en,zh}/      # Six pages per locale + dynamic product routes
│   └── public/                 # _headers, _redirects, robots.txt, images
└── assets/ui-preview/          # 4 standalone HTML homepage concepts
```

---

## 🎨 Customization

| Want to change | File |
|---|---|
| Brand name, phone, email, WhatsApp, stats, hero copy | `src/consts.ts` |
| Navigation labels, buttons, form placeholders | `src/i18n.ts` |
| Products and spec tables | `src/data/products.ts` |
| Projects and cases | `src/data/projects.ts` |
| FAQ | `src/data/faq.ts` |
| Photos | `public/images/{banner,product,case,factory,certificate,logo}/` |
| Design tokens (color, spacing, type) | `src/styles/global.css` → `:root` |
| Legacy URL migration | `public/_redirects` |
| Security headers, caching | `public/_headers` |

### Add a language

1. `src/i18n.ts` → add to `LOCALES` and `LABELS` (en / zh / vi / ru / es / ar already shipped)
2. `astro.config.mjs` → add to `i18n.locales`
3. Copy `src/pages/en/` → `src/pages/<locale>/`, change `lang="en"` in each file
4. Data files fall back to English per field, so partial translations never render `undefined`

---

## 🚢 Deployment

### Cloudflare Pages (recommended)

Git integration → build command `npm run build`, output directory `dist`, environment variable `NODE_VERSION=22`.
Or use the bundled workflow with `CLOUDFLARE_API_TOKEN`, `CLOUDFLARE_ACCOUNT_ID` and the `CF_PAGES_PROJECT` variable.

### Vercel

Framework preset **Astro**, build `npm run build`, output `dist`.

---

## 🧭 Using it as an agent skill

`SKILL.md` turns this repo into a playbook for Claude / Hermes-style agents: intake → asset parsing → discovery → UI sign-off → source generation → **local build gate** → repo + deploy → acceptance → handover.

Hard rules baked in:

1. Gates are locked — no stage runs ahead of client sign-off
2. Astro static only (WordPress is an optional plan D)
3. One question at a time during discovery
4. No source generation before preview approval
5. **`npm run build` must pass locally before pushing** — a red cloud build costs trust
6. Credentials never enter the repo; pre-push secret scan is mandatory
7. No invented numbers: specs, case figures and certificate IDs must come from the client or a verified source

---

## ✅ Verified

| Check | Result |
|---|---|
| Astro version | 7.5.1 (`@astrojs/sitemap` 3.7.8) |
| Clean `npm ci` + `npm run build` | 190 packages → **29 pages** (3 locales × 6 pages + 3 products, plus 404 and index) |
| Output tree | `en/ zh/ vi/ 404.html index.html sitemap-index.xml sitemap-0.xml robots.txt _headers _redirects` |
| Horizontal overflow at 500 px | none (`scrollWidth === innerWidth`) |
| Structured data | Organization / Product / BreadcrumbList / FAQPage parse clean |

---

## 📄 License

MIT — see [LICENSE](LICENSE).
Text, workflow and reference manuals are adapted from [lesu66/foreign-trade-site-builder](https://github.com/lesu66/foreign-trade-site-builder) (MIT). The Astro 7 template, the scripts, and manuals `00`, `04`, `07`, `09` are original to this repository.

---

<details>
<summary><strong>中文速览</strong></summary>

外贸 B2B 官网模板 + Agent 技能包。Astro 7 静态输出，英/中/越/俄/西/阿多语种，SEO 与结构化数据开箱即用，询盘表单在未配 key 时自动回退 `mailto`，不丢线索。

```bash
python scripts/scaffold_astro.py --out ../my-site \
  --brand "公司英文全称" --short 品牌简写 --domain 域名.com \
  --keyword "chemical reactor" --locales en,zh --install --build
```

改内容只碰四处：`src/consts.ts`（品牌与联系方式）、`src/i18n.ts`（界面文案与语种）、`src/data/*.ts`（产品/案例/FAQ）、`public/images/`（照片）。改完 `npm run build` 通过再推。

</details>
