# __BRAND_FULL__ — website source

外贸 B2B 双语官网（英文主站 + 中文副站），Astro 7 静态架构，构建产物是纯 HTML/CSS/JS，可直接放 Cloudflare Pages / Vercel / 任意对象存储。

| 项 | 值 |
|---|---|
| 架构 | Astro 7（静态输出，零运行时） |
| 部署方案 | __PLAN__ |
| 生产域名 | https://__DOMAIN__ |
| 核心关键词 | __KEYWORD__ |
| 语种 | `src/i18n.ts` 的 `LOCALES` |
| 询盘表单 | Web3Forms（无后端） |

## 本地开发

```bash
npm install
npm run dev        # http://localhost:4321/en/
npm run build      # 产出 dist/
npm run preview    # 预览构建产物
```

## 内容在哪改

| 想改什么 | 改哪个文件 |
|---|---|
| 品牌名、电话、邮箱、WhatsApp、统计数字、hero 文案 | `src/consts.ts` |
| 界面文案（导航、按钮、表单提示）与语种 | `src/i18n.ts` + `astro.config.mjs` 的 `i18n.locales` |
| 产品（含参数表、应用场景） | `src/data/products.ts` |
| 案例（容积/压力/温度/台数/年份） | `src/data/projects.ts` |
| FAQ | `src/data/faq.ts` |
| 照片 | `public/images/{product,case,banner,factory,certificate,logo}/` |
| URL 迁移（老站 301） | `public/_redirects` |
| 安全响应头 / 缓存 | `public/_headers` |

## 新增一个产品

1. 在 `src/data/products.ts` 的数组里加一条（`slug` 唯一，双语字段写 `{ en, zh }`）
2. 图片放 `public/images/product/<slug>.webp`，并把该条的 `image` 指过去
3. `git push` —— 自动生成 `/en/products/<slug>/` 与 `/zh/products/<slug>/`，并进 sitemap

## 新增语种

1. `src/i18n.ts`：`LOCALES` 加一项，`LABELS` 补一套文案
2. `astro.config.mjs`：`i18n.locales` 加一项
3. 复制 `src/pages/en/` → `src/pages/<locale>/`，把每页的 `lang="en"` 改成新语种
4. 数据文件里的双语字段补上新语种（缺省会回落英文）

## 部署

### Cloudflare Pages（推荐）

**方式一 · Git 集成（最省事）**

Pages → Create project → 连本仓库 →
- Build command: `npm run build`
- Build output directory: `dist`
- 环境变量：`NODE_VERSION=22`

**方式二 · GitHub Actions**

仓库 Secrets 填 `CLOUDFLARE_API_TOKEN`、`CLOUDFLARE_ACCOUNT_ID`，Variable 填 `CF_PAGES_PROJECT`，push 到 main 自动部署（见 `.github/workflows/deploy.yml`）。

### Vercel

框架预设选 Astro，Build 命令 `npm run build`，输出 `dist`。

## 设计约束（别破坏）

- **不引第三方字体与 CSS 框架**：当前零外部请求，首屏 LCP 靠这个。要换字体请自托管。
- **Astro 7 的 Rust 编译器不容错**：所有非空标签必须闭合，非法嵌套不会被自动纠正。
- **SEO 三件套在 `Seo.astro`**：canonical / hreflang（每语种自动互指）/ OG / JSON-LD。改标题结构时别把它删了。
- **表单没有 key 也不能白填**：`InquiryForm.astro` 在 `web3formsKey` 为空时自动回退 `mailto:`。
