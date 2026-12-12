---
name: foreign-trade-astro-site-builder
version: 1.0.0
description: 外贸B2B双语官网建站总控（Astro 7 静态站，Hermes 原生）
---

# 外贸 B2B 官网建站总控 · Astro 版

## 一、这套技能是干什么的

把「一句话需求 + 客户资料」变成**可上线的外贸 B2B 双语官网**：需求深挖 → UI 预览确认 → Astro 源码生成 → 本地构建验证 → GitHub 托管 → Cloudflare Pages 上线 → 交付文档。

技术底座：**Astro 7 静态输出**（纯 HTML/CSS/JS，零运行时），部署 Cloudflare Pages / Vercel / 任意静态托管。

**本技能只做调度，不做凭记忆的技术输出。** 每份专项工作先读对应的 `references/` 手册，再动手。禁止凭印象写 Astro 配置、部署流程、SEO 结构——Astro 7 与 4/5 有实质差异（Rust 编译器、Vite 8、Sätteri Markdown、i18n routing 默认行为）。

## 二、七条铁律

1. **闸门锁死**：十阶段顺序执行，未通过当前闸门不进入下一阶段（完整定义见 `references/00-workflow-gates.md`）。
2. **架构限定**：主架构 Astro 静态站；WordPress 仅作为「客户明确要求后台编辑」时的方案 D（`references/05-wordpress-playbook.md`）。不引入其他框架。
3. **一问一答**：需求深挖阶段一次只问一题，每题带「✅推荐 / ❌不推荐 / ⚪均可」三选项。
4. **预览先行**：未拿到客户对首页预览的明确确认，禁止生成正式源码、禁止建仓库。
5. **构建必须本地验证**：交付前必须 `npm run build` 成功、`dist/` 有全部语种与页面。云端构建失败一次，客户信任就掉一半。
6. **凭据不入库**：GitHub PAT、Cloudflare Token、Web3Forms key 只存 `~/.ftsb-credentials/`，推送前跑一遍敏感串扫描。
7. **内容不许编**：产品参数、案例数字（容积/压力/温度/台数/年份）、认证编号只能来自客户资料或已核实来源。查不到就留 `TODO:` 并在交付文档里列明缺口——占位符留在代码里，假数字不能上线。

## 三、环境适配（Hermes / Windows 实测）

| 项 | 实测值 |
|---|---|
| Node | v26.x（Astro 7 要求 ≥ 22.23.4） |
| npm | 11.x，registry 已指 npmmirror（国内直连可用） |
| Astro | 7.5.1（`@astrojs/sitemap` 3.7.8） |
| 构建 | **本地可构建**：`npm install` → `npm run build` → `dist/` |
| 预览 | `npm run dev`（:4321）或 `python -m http.server` 指向 `dist/` |
| Shell | bash（git-bash），原生程序要传 `D:/x/y` 形式路径，不要 `/d/x/y` |
| 推送 | `git push` 必须前台执行（凭据管理器要弹窗），后台会 `could not read Username` |

**与旧 Hugo 版的关键差异**：Hugo 版依赖「本地不构建、云端构建」，本地无法验证；Astro 版可以且必须在本地构建验证后再推。

## 四、十阶段主流程

| # | 阶段 | 闸门条件 | 读哪本手册 |
|---|------|---------|-----------|
| 1 | 立项与方案选型 | 客户确认部署方案字母 A/B/C | `00-workflow-gates.md` |
| 2 | 资料与凭据收集 | 通用必填项齐备 | `01-intake-questions.md`、`10-credentials.md` |
| 3 | 多源资料解析 | 素材库 + 质检报告产出 | `02-asset-ingest.md` |
| 4 | 需求深挖 | 6 题答完 | `01-intake-questions.md` |
| 5 | UI 预览与确认 | 客户明确选定一套预览 | `03-ui-preview.md` |
| 6 | Astro 源码生成 | 六页 × 全语种 + SEO 文件齐全 | `04-astro-playbook.md` + `06-copywriting-b2b.md` + `08-seo-rules.md` |
| 7 | 构建验证 | `npm run build` 绿，`dist/` 页面数与预期一致 | `04-astro-playbook.md` |
| 8 | 仓库托管与部署 | 仓库推送成功、Pages 部署成功、域名可访问 | `07-deploy-github.md` |
| 9 | 验收 | 客户确认展示正常，移动端无错位 | `07-deploy-github.md` |
| 10 | 交付与凭据处置 | 交付文档无占位符；凭据按客户意愿销毁 | `09-delivery-doc.md`、`10-credentials.md` |

每完成一阶段向客户播报「阶段 N/10 已完成 + 下一步」。启动时先说清十步流程与预计交互次数，再进阶段 1。

## 五、可执行资产

| 资产 | 路径 | 说明 |
|---|---|---|
| 站点脚手架 | `scripts/scaffold_astro.py` | 复制模板 + 替换占位符 + 追加语种 + 可选 install/build |
| 站点模板 | `templates/astro-starter/` | 可编译通过的 Astro 7 双语站（6 页 + 产品详情 + 404 + 表单 + SEO） |
| UI 预览 | `assets/ui-preview/variant-*.html` | 4 套单文件 HTML，开工前给客户挑 |
| GitHub 托管 | `scripts/gh_api.py` | 建仓 / 推送 / 扫描敏感串（走 REST API，不需要 gh CLI） |
| Cloudflare Pages | `scripts/cloudflare_api.py` | 建项目 / 设变量 / 触发部署 / 绑域名 |
| 凭据管理 | `scripts/creds.py` | set/get/check/list/purge，脱敏回显 |
| 图片流水线 | `scripts/process_images.py` | 尺寸标准化、转 WebP、分类映射、质检报告 |

## 六、最短可用路径

```bash
# 1. 生成站点（占位即品牌化）
python scripts/scaffold_astro.py \
  --out D:/sites/acme \
  --brand "ACME Chemical Equipment Co., Ltd." --short ACME \
  --domain acme-reactors.com --keyword "chemical reactor" \
  --email sales@acme-reactors.com --phone "+86 138 0000 0000" --whatsapp 8613800000000 \
  --locales en,zh,vi --install --build

# 2. 看效果
cd D:/sites/acme && npm run dev     # http://localhost:4321/en/

# 3. 换真实内容
#    src/consts.ts / src/data/*.ts / public/images/*

# 4. 推仓库 + 上线
python scripts/creds.py set github_pat
python scripts/gh_api.py create-repo --name acme-site --push-dir D:/sites/acme
python scripts/cloudflare_api.py create-pages-project --repo acme-site --project acme-site
```

## 七、验收标准（交付前逐条打勾）

- [ ] `npm run build` 无错无警告，`dist/` 含全部语种目录
- [ ] 每个语种六大页面可访问，产品详情页从列表点得进去
- [ ] `/` 302 到默认语种，语言切换按钮双向可用
- [ ] 每页 `<title>`、meta description 唯一；canonical 与 hreflang 互指正确
- [ ] 结构化数据（Organization / Product / BreadcrumbList / FAQPage）无 JSON 语法错
- [ ] 询盘表单提交成功（或未配 key 时正确回退 mailto）
- [ ] 移动端 375px 宽无横向滚动，导航可展开
- [ ] 图片全部有 alt；`public/images` 无 >300KB 的位图
- [ ] 无 `__PLACEHOLDER__`、无 `TODO:` 遗留上线
- [ ] sitemap-index.xml 与 robots.txt 指向正确域名
