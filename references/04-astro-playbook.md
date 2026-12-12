# Astro 7 静态站专家手册

本手册对应 `templates/astro-starter/`，所有结论都在本机实测过（Node 26 / Astro 7.5.1 / npm 11）。
**写代码前先读完这一页，不要凭 Astro 4/5 的记忆改 v7 项目。**

---

## 第一铁律：本地必须构建验证

```
npm install → npm run build → 检查 dist/
```

Hugo 版可以「只写源码交给云端构建」，Astro 版不行：

- Astro 7 的 **Rust 编译器不容错**——少一个闭合标签就是构建失败，不是警告。
- 构建失败发生在客户端时，你已失去信任；发生在你机器上，只是修两行。

`npm run build` 通过 = 可以推。没通过 = 不许推。

---

## 第二铁律：不引第三方 UI 框架与在线字体

模板是零外部请求的：不装 Tailwind、不装 UI 库、不 `@import` Google Fonts。

- 首屏 LCP 与国内访问速度靠这个决定。
- 要品牌字体 → 下载 woff2 放 `public/fonts/`，`@font-face` 自托管，`font-display: swap`。
- 要 Tailwind → `npx astro add tailwind`，但必须重跑构建确认 CSS 输出体积，别把 3KB CSS 变成 40KB。

---

## Astro 7 与旧版本的实质差异（会咬人的）

| 变更 | 影响 | 处理 |
|---|---|---|
| Rust 编译器成为唯一编译器 | 未闭合标签报错；非法嵌套（`<div>` 在 `<p>` 里）不再自动纠正 | 所有非空标签写闭合；`<img>` `<br>` `<hr>` `<input>` `<meta>` `<link>` 可自闭合 |
| Vite 8 | CSS 由 Lightning CSS 压缩，可能删掉旧浏览器前缀 | 需要老浏览器支持时设 `vite.build.cssTarget` |
| `compressHTML` 默认 `'jsx'` | 行内元素间的空白被当 JSX 处理，可能吞空格 | 模板里显式 `compressHTML: true`（HTML 规则） |
| Sätteri 取代 remark/rehype 作默认 Markdown 管线 | `@astrojs/markdown-remark` 不再自动安装；remark 插件需迁到 Sätteri 或显式装回 | 本模板不用 Markdown 正文（内容在 `src/data/*.ts`），不受影响 |
| 高级路由默认开启，`src/fetch.ts` 成为保留文件名 | 项目里若有同名文件会被当路由配置处理 | 不要建 `src/fetch.ts` |
| `@astrojs/db` 已移除 | 旧的数据库集成不可用 | 询盘走 Web3Forms / Supabase REST，不用 Astro DB |

`astro.config.mjs` 里不要出现已废弃的 `experimental.*` 开关（logger / rustCompiler / advancedRouting 等已转正或改成顶层字段）。

---

## 目录结构（模板实际结构）

```
astro-starter/
├── astro.config.mjs          # site / i18n / sitemap / compressHTML
├── package.json              # astro ^7.5.1 + @astrojs/sitemap ^3.7.8，node >=22.23.4
├── public/
│   ├── _headers             # Cloudflare Pages 安全头与缓存
│   ├── _redirects           # 老站 301 迁移
│   ├── robots.txt           # 指向 sitemap-index.xml
│   ├── favicon.svg
│   └── images/{banner,product,case,factory,certificate,logo,team,misc}/
├── src/
│   ├── consts.ts            # 品牌、联系方式、统计数字、hero、图片路径
│   ├── i18n.ts              # LOCALES / LABELS（每语种一套文案）/ pick / switchLangPath
│   ├── data/
│   │   ├── products.ts      # 产品（含参数表、亮点、应用）
│   │   ├── projects.ts      # 案例（容积/压力/温度/台数/年份）
│   │   └── faq.ts           # FAQ（长尾流量）
│   ├── styles/global.css    # 单文件设计系统（无框架）
│   ├── layouts/BaseLayout.astro
│   ├── components/
│   │   ├── Seo.astro        # title/desc/canonical/hreflang/OG/JSON-LD
│   │   ├── Header.astro Footer.astro WhatsAppFloat.astro
│   │   ├── InquiryForm.astro ProductCard.astro Breadcrumbs.astro
│   │   └── pages/           # 页面级组件：Home/Products/ProductDetail/Projects/About/Faq/Contact
│   └── pages/
│       ├── index.astro      # / → 302 /en/
│       ├── 404.astro
│       ├── en/{index,products/index,products/[slug],projects/index,about/index,faq/index,contact/index}.astro
│       └── zh/…            # 与 en 一一对应
└── .github/workflows/deploy.yml
```

**为什么页面是「真语言目录 + 薄壳包页面组件」而不是 `[lang]` 动态路由？**
Astro 的 i18n 中间件按 `locales` 校验路由，真实目录（`pages/en/`、`pages/zh/`）是最不会出错的形态；每个 `pages/<lang>/*.astro` 只有 3–5 行，真实实现在 `components/pages/`，改一处全语种生效。

---

## astro.config.mjs 关键项

```js
export default defineConfig({
  site: 'https://example.com',     // 必须：sitemap、canonical 都依赖它
  compressHTML: true,              // Astro 7 默认 'jsx' 会吞空格
  trailingSlash: 'always',
  build: { format: 'directory' },  // /en/about/index.html
  i18n: {
    locales: ['en', 'zh'],
    defaultLocale: 'en',
    routing: { prefixDefaultLocale: true, redirectToDefaultLocale: true },
  },
  integrations: [sitemap({ i18n: {...}, filter: (p) => !p.includes('/404') })],
});
```

- `prefixDefaultLocale: true` → 所有 URL 带语种前缀，`/en/about/`。默认语种也要前缀，否则 hreflang 不对称。
- `redirectToDefaultLocale: true` → `/` 自动 302 到 `/en/`；`src/pages/index.astro` 里再写一次 `Astro.redirect('/en/')` 作为静态兜底。
- `sitemap` 必须配 `site`，否则构建报错；`filter` 排除 404，避免被收录。

---

## i18n：三个必须自测的点

1. **语言切换双向可用**：`switchLangPath(pathname, to)` 只替换第一段语种，其余路径保留。测 `/en/products/jacketed-reactor/` → `/zh/products/jacketed-reactor/`。
2. **hreflang 互指**：`Seo.astro` 遍历 `LOCALES` 输出 `<link rel="alternate" hreflang>`，外加 `x-default` 指向默认语种。
3. **数据回退**：`pick(field, lang)` 找不到该语种就回落 `field.en`，所以新增语种时数据没翻完也不会渲染出 `undefined`。

新增语种四步：`src/i18n.ts` 的 `LOCALES` 与 `LABELS` → `astro.config.mjs` 的 `locales` → 复制 `src/pages/en/` 改 `lang="..."` → 数据文件补字段（可选）。

---

## SEO 落地的四件事（都在 `Seo.astro`）

1. **唯一 title 与 description**：每页传 `title`/`description`，模板不生成模板化标题（不出现「Home | Brand」这种没关键词的写法）。
2. **canonical**：`new URL(Astro.url.pathname, Astro.site)`，永远以 site 为基准，避免预览域名进 canonical。
3. **OG/Twitter**：`og:image` 用页面图，缺省用 `/images/banner/og-default.svg`（1200×630）。
4. **JSON-LD 按页注入**：`BaseLayout` 收 `jsonLd` 数组，页面自己组装 —— Organization（首页）/ Product（详情）/ BreadcrumbList（内页）/ FAQPage（FAQ）。

`Breadcrumbs.astro` 自己也会输出 BreadcrumbList 的 JSON-LD；如果页面已经手动传了，用它 `jsonLd={false}` 关掉，别输出两份。

---

## 数据结构：为什么不用 content collections

本模板把内容放在 `src/data/*.ts`，而不是 `src/content/` + `content.config.ts`：

- Astro 7 换了 Markdown 管线（Sätteri），collection loader 相关行为仍在演进；数据文件是纯 TypeScript，**升级 Astro 不会坏**。
- 双语字段 `{ en, zh }` 直接写在一条数据里，比「同名文件放不同目录」更难漏翻。
- 参数表本来就是结构化的（label/value 数组），Markdown 反而不方便。

代价：长文正文（博客）不适合放这里。客户要博客时，另加 `src/content/blog/` + Sätteri 支持的 Markdown，别改现有数据层。

---

## 询盘表单（`InquiryForm.astro`）

- 走 Web3Forms：`POST https://api.web3forms.com/submit`，`access_key` 来自 `consts.ts` 的 `web3formsKey`。
- **没配 key 时自动回退 `mailto:`**，并把已填内容拼进正文——绝不能让客户白填一遍。
- 反垃圾：隐藏 `botcheck` 字段（人看不见、爬虫会填）。
- 提交结果用 `role="status"` 输出，不用 alert。
- 需要自带后台时 → 方案 C，改走 Supabase REST（`rest/v1/inquiries` + RLS），见 `07-deploy-github.md`。

---

## 性能红线（交付前自查）

- 位图长边 ≤1600px、WebP、<200KB；`logo` 用 SVG。
- 首屏图 `loading="eager"` + `fetchpriority="high"`，其余 `loading="lazy"`（模板默认 lazy）。
- 不引第三方字体/CDN 脚本；跟踪代码（GA4/GTM/Clarity）按客户要求后置，放 `</body>` 前。
- `dist/` 内 CSS 总量 <30KB、首页 HTML <60KB。

---

## 构建报错速查

| 报错 | 原因 | 处理 |
|---|---|---|
| `Unexpected token` / 元素未闭合 | Rust 编译器不容错 | 找未闭合标签；`<p><div></div></p>` 这类非法嵌套改成 `<div>` |
| `Astro.site is undefined` / sitemap 失败 | `astro.config.mjs` 没配 `site` | 补 `site: 'https://domain'` |
| 某语种 404 | `pages/<lang>/` 缺对应页面，或 `locales` 与目录名不一致 | 目录名必须与 `locales` 项完全一致（`zh` 不是 `cn`） |
| 空白被吞（`helloworld`） | `compressHTML` 为 `'jsx'` | 设 `compressHTML: true`，或行内元素间加 `{" "}` |
| `ECONNRESET` / 安装卡住 | npm registry | 确认 `npm config get registry` 是 npmmirror |
| `EBADENGINE` | Node < 22.23.4 | 升级 Node；本机 26.x 正常 |
| `Cannot find module 'astro:content'` | 用了 collection 但没装管线 | 本模板不用 collection；别引入 |
| 页面里 `Astro.props.lang` 是 undefined | 薄壳没传 prop | `pages/<lang>/*.astro` 里 `<Home lang="en" />` 必须传 |

---

## 常见改造需求对应做法

| 需求 | 做法 |
|---|---|
| 加一页「认证 / 设备清单」 | `components/pages/Certs.astro` + `pages/en/certs/index.astro` + `pages/zh/...` + 导航数组加一项 |
| 加博客 | `src/content/blog/` + `pages/[lang]/blog/[slug].astro`，正文走 Markdown，列表页进 `src/data/` 索引 |
| 加客户 Logo 墙 | `public/images/logo/*.svg` + `Home.astro` 里加一段 grid，alt 写客户名 |
| 表单要进数据库 | 方案 C：Supabase 建 `inquiries` 表 + RLS，`InquiryForm` 双写（Web3Forms 兜底通知） |
| 要中文/越南文搜索 | 静态站用 Pagefind（`npx pagefind --site dist`），产物在 `dist/pagefind/` |
