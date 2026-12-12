# foreign-trade-astro-site-builder

**外贸 B2B 双语官网建站技能（Astro 7 版）** —— 从「一句话需求 + 客户资料」到可上线的英文/中文（可扩多语种）外贸官网，全流程总控，含可编译的站点模板。

> 本仓库是 [lesu66/foreign-trade-site-builder](https://github.com/lesu66/foreign-trade-site-builder)（Hugo + WordPress 版，MIT）的 **Astro 化重构版**：架构换成 Astro 7 静态站，构建改为本地可验证，语气与内容基线来自原版手册，技术实现全部重写。

## 这是什么

一个 Hermes / Claude 类 agent 的**技能包**：`SKILL.md` 是总控流程（十阶段闸门），`references/` 是 11 份专家手册，`scripts/` 是可执行脚本，`templates/astro-starter/` 是一套**实测能构建通过**的 Astro 7 双语站模板。

给 agent 一句话：「帮我用 Astro 搭一个机械配件的外贸官网，部署到 Cloudflare Pages」——它会按十阶段推进，每个闸门等你确认。

## 为什么改成 Astro

| | Hugo 版 | 本版（Astro） |
|---|---|---|
| 构建验证 | 本地无 Hugo 二进制，只能交给云端 | **本地 `npm install && npm run build` 即可验证**，推之前就知道能不能成 |
| 数据层 | `content/*.md` + `hugo.toml` | `src/data/*.ts` 强类型数据，双语字段写在一起，难漏翻 |
| 组件 | Go template partials | `.astro` 组件 + TypeScript，IDE 有补全 |
| 路由 | `contentDir` + weight | 文件路由 + `i18n.routing`，hreflang 自动互指 |
| 扩展 | 改主题模板 | 装 npm 包（Pagefind 搜索、图片优化等） |
| 运行时 | 纯静态 | 纯静态（默认零 JS，除导航与表单两段内联脚本） |

## 快速开始

```bash
git clone <this-repo>
python scripts/scaffold_astro.py \
  --out D:/sites/acme \
  --brand "ACME Chemical Equipment Co., Ltd." --short ACME \
  --domain acme-reactors.com --keyword "chemical reactor" \
  --email sales@acme-reactors.com --phone "+86 138 0000 0000" --whatsapp 8613800001234 \
  --locales en,zh --install --build

cd D:/sites/acme && npm run dev     # http://localhost:4321/en/
```

产物结构：

```
acme/
├── astro.config.mjs        # site / i18n / sitemap
├── src/consts.ts           # 品牌、联系方式、统计数字、hero
├── src/i18n.ts             # 语种 + 界面文案（en/zh/vi/ru/es/ar 已内置）
├── src/data/               # products / projects / faq
├── src/components/         # Header/Footer/InquiryForm/Seo/Breadcrumbs
├── src/pages/{en,zh}/      # 每语种六页 + 产品详情动态路由
├── public/                 # _headers / _redirects / robots.txt / images
└── .github/workflows/      # Cloudflare Pages 部署
```

## 十阶段流程

```
1 立项 → 2 资料与凭据 → 3 资料解析 → 4 需求深挖 → 5 UI 预览确认
→ 6 Astro 源码生成 → 7 构建验证 → 8 仓库与部署 → 9 验收 → 10 交付
```

任一闸门未通过，后续阶段不执行。详见 `references/00-workflow-gates.md`。

## 目录

```
SKILL.md                     总控（十阶段 + 铁律 + 环境适配）
references/
  00-workflow-gates.md       十阶段状态机与闸门
  01-intake-questions.md     资料清单 + 6 题需求题库
  02-asset-ingest.md         多源资料解析与图片流水线
  03-ui-preview.md           四套预览的用法与确认流程
  04-astro-playbook.md       Astro 7 专家手册（坑与约定）
  05-wordpress-playbook.md   WordPress 方案 D（可选）
  06-copywriting-b2b.md      B2B 英文文案手册
  07-deploy-github.md        GitHub 托管与 CF Pages/Vercel/Supabase 部署
  08-seo-rules.md            SEO/性能/合规 100 条
  09-delivery-doc.md         交付文档规范 + 七大台账
  10-credentials.md          凭据管理与销毁
scripts/
  scaffold_astro.py          站点生成器（复制模板+替换占位符+多语种+可选构建）
  gh_api.py                  GitHub REST API（建仓/推送/敏感串扫描）
  cloudflare_api.py          Cloudflare Pages（建项目/设变量/部署/绑域名）
  creds.py                   凭据管理（set/get/check/list/purge）
  process_images.py          图片标准化（尺寸/WebP/分类/质检报告）
templates/astro-starter/     实测可构建的 Astro 7 双语站模板
assets/ui-preview/           四套单文件 HTML 首页预览
```

## 实测环境

Node 26.13 / npm 11（registry 用 npmmirror）/ Astro 7.5.1 / @astrojs/sitemap 3.7.8。
`astro build` 产出 20 个页面（2 语种 × 6 页 + 3 产品 × 2 语种 + 404 + index），36 秒。

## License

MIT。文本与流程基线来自 [lesu66/foreign-trade-site-builder](https://github.com/lesu66/foreign-trade-site-builder)（© 2026 lesu66, MIT），Astro 实现与手册重写部分同样以 MIT 发布。
