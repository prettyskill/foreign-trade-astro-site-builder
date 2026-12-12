# GitHub 托管与部署手册（Astro 版）

前提：**不用 gh CLI**（本机未登录）。所有 GitHub 操作走 `scripts/gh_api.py`（REST API），凭据存 `~/.ftsb-credentials/`。

---

## 一、凭据

```bash
python scripts/creds.py set --project acme --key GITHUB_PAT        --value ghp_xxx   # repo 权限即可
python scripts/creds.py set --project acme --key CLOUDFLARE_API_TOKEN --value xxx     # Pages:Edit
python scripts/creds.py set --project acme --key CLOUDFLARE_ACCOUNT_ID --value xxx
python scripts/creds.py check --project acme        # 校验方案必填项是否齐备
python scripts/creds.py list                        # 脱敏回显
```

规则：

- **绝不写进仓库、绝不写进文档、绝不在回显里出现完整值**（一律 `ghp_****abcd`）。
- 推送前脚本会自动扫 `ghp_` / `sk-` / `service_role` / `CLOUDFLARE_API_TOKEN=` 等模式。
- 交付末尾询问客户是否 `creds.py purge`（物理销毁）。

---

## 二、建仓与推送

```bash
# 1. 建仓库（私有/公开由 --private 决定）
python scripts/gh_api.py create-repo --project acme --name acme-site --private

# 2. 只扫描不推送（先看会推什么、有没有敏感串）
python scripts/gh_api.py scan --project acme --dir D:/sites/acme

# 3. 推送
python scripts/gh_api.py push-dir --project acme --dir D:/sites/acme --message "feat: init astro site"
```

注意：

- **`git push` 必须在前台执行**。Hermes 的后台/无 TTY 上下文里 `git push` 会 `fatal: could not read Username`（凭据管理器需要弹窗）。用 `gh_api.py` 时 token 在请求头里，不受此限。
- `push-dir` 会跳过 `.gitignore` 匹配项与 `node_modules/`、`dist/`、`.astro/`。
- `dist/` **不进仓库**：产物由云端构建。

---

## 三、方案 A · Cloudflare Pages（首选）

### A1. 控制台 Git 集成（最稳，推荐给客户自己维护）

Pages → Create project → Connect to Git → 选仓库：

| 项 | 值 |
|---|---|
| Framework preset | Astro |
| Build command | `npm run build` |
| Build output directory | `dist` |
| 环境变量 | `NODE_VERSION=22` |

push 到 main 自动部署，1–3 分钟上线。

### A2. API 全自动（无人值守）

```bash
python scripts/cloudflare_api.py verify-token --project acme
python scripts/cloudflare_api.py create-pages-project --project acme --repo acme/acme-site
python scripts/cloudflare_api.py set-build-var --project acme --name NODE_VERSION --value 22
python scripts/cloudflare_api.py trigger-deploy --project acme
python scripts/cloudflare_api.py list-deployments --project acme
python scripts/cloudflare_api.py add-domain --project acme --domain www.acme.com
```

> 首次使用需在控制台授权一次 GitHub App（Workers & Pages → 连接 Git）。脚本会提示。

### A3. GitHub Actions 兜底

模板已带 `.github/workflows/deploy.yml`（wrangler-action）。仓库里配：

- Secrets：`CLOUDFLARE_API_TOKEN`、`CLOUDFLARE_ACCOUNT_ID`
- Variable：`CF_PAGES_PROJECT`

---

## 四、方案 B · Vercel

1. Import Git Repository → Framework 自动识别 Astro。
2. Build Command `npm run build`，Output `dist`，Node 22。
3. 环境变量：无（Web3Forms key 在 `src/consts.ts`，属公开 key，可入库；介意就改用 Vercel 环境变量 + `import.meta.env`）。

---

## 五、方案 C · Cloudflare Pages + Supabase（要自己的询盘后台）

### 5.1 建表

```sql
create table public.inquiries (
  id uuid primary key default gen_random_uuid(),
  created_at timestamptz default now(),
  name text not null,
  company text,
  country text not null,
  email text not null,
  phone text,
  product text,
  quantity text,
  message text not null,
  source_page text
);

alter table public.inquiries enable row level security;

-- 只允许匿名插入，不允许匿名读（读走 service_role）
create policy "anon can insert" on public.inquiries
  for insert to anon with check (true);
```

### 5.2 前端

把 `src/components/InquiryForm.astro` 的提交目标改成 Supabase REST，**保留 Web3Forms 双写**（一个进库、一个发邮件通知）：

```js
fetch(`${SB_URL}/rest/v1/inquiries`, {
  method: 'POST',
  headers: { apikey: SB_KEY, Authorization: `Bearer ${SB_KEY}`, 'Content-Type': 'application/json', Prefer: 'return=minimal' },
  body: JSON.stringify(payload),
});
```

`SB_URL` / `SB_KEY` 用 `import.meta.env.PUBLIC_SUPABASE_URL` / `PUBLIC_SUPABASE_ANON_KEY`，在 CF Pages 里配环境变量。**anon key 是公开的，service_role key 永不进前端。**

### 5.3 客户看询盘

Supabase 控制台的 Table Editor 即可；要更好用，另建只读页面走 service_role（服务端），别在前端暴露。

---

## 六、自定义域名与 DNS

| 场景 | 做法 |
|---|---|
| 域名在 Cloudflare | Pages → Custom domains → 一键绑；`add-domain` 脚本可代劳 |
| 域名在别处 | 加 CNAME 指向 `<project>.pages.dev`，套 CDN 时开 Full (strict) |
| 要 www 与裸域都通 | 裸域用 Cloudflare 的 Redirect Rule 或 `_redirects`（静态站不支持裸域 CNAME flattening 以外的做法） |

---

## 七、推送前强制检查（逐条打勾）

- [ ] `gh_api.py scan` 无敏感命中
- [ ] 没有 `node_modules/`、`dist/`、`.astro/` 被跟踪
- [ ] `package-lock.json` **要进仓库**（云端 `npm ci` 依赖它）
- [ ] `.env` 类文件未入库（模板 `.gitignore` 已覆盖）
- [ ] `astro.config.mjs` 的 `site` 是生产域名，不是 localhost
- [ ] 交付前 `npm run build` 在本地最后一次是绿的

---

## 八、常见故障

| 现象 | 原因 | 处理 |
|---|---|---|
| Cloudflare 构建失败 `Cannot find module 'astro'` | 用了 `npm ci` 但没有 lock 文件，或 lock 与 package.json 不一致 | 本地重跑 `npm install` 提交 lock |
| 构建时 `EBADENGINE` | 云端 Node < 22.23.4 | 环境变量 `NODE_VERSION=22`（或 24） |
| 上线后所有页面 404 | 输出目录填了 `public`（旧 Hugo 习惯），Astro 产物在 `dist` | 改 `dist` |
| 子路径页 404，首页正常 | `trailingSlash` 与 Pages 行为不一致 | 保持模板的 `trailingSlash: 'always'` + `build.format: 'directory'` |
| 中文页显示豆腐块/错字 | 字体未含中文，或 `dir` 配错 | 模板用系统字体栈，含 `Noto Sans SC` / `Microsoft YaHei` |
| 表单提交 403 | Web3Forms key 无效或未激活域名 | 换 key；或先留空让表单走 `mailto` 回退 |
| 部署成功但样式丢失 | `_headers` 里把 CSS 缓存成不可变，改样式后没换文件名 | 只对 `/_astro/*` 用 immutable，别对 `/*.css` 全量 |
| `push` 报 403 `Permission ... denied to <A>`，但仓库属于 `<B>` | HTTPS remote 用的是 Windows 凭据管理器里 A 账号的令牌 | 改用该仓库所有者的 SSH remote（`git@github.com:<B>/<repo>.git`）；先 `ssh -T git@github.com` 确认返回的是哪个账号 |

---

## 九、上线后验证（发客户前自己先跑）

```bash
for u in / /en/ /zh/ /en/products/ /zh/products/hydrogenation-reactor/ /en/about/ /en/contact/ /sitemap-index.xml /robots.txt; do
  printf "%s -> %s\n" "$u" "$(curl -s -o /dev/null -w '%{http_code}' https://acme.com$u)"
done
```

- [ ] 全部 200（`/` 是 301/302 到 `/en/` 也算过）
- [ ] `curl -s https://acme.com/en/ | grep -c "hreflang"` ≥ 3
- [ ] PageSpeed 移动端 ≥ 90
- [ ] 手机上点一遍：导航展开、产品详情、表单提交
