# 交付文档规范

交付物 = **`docs/PROJECT-HANDOVER.md`（一份）** + 仓库权限 + 部署账号归属说明。
标准：客户拿到这份文档，不看你的聊天记录也能自己加产品、改电话、换图、上线。

**红线：交付文档里不许出现 `TODO:`、`__PLACEHOLDER__`、`待补充`。** 缺的东西列为「已知缺口」，写清缺什么、谁补、影响什么。

---

## 一、文档骨架（照抄这个结构）

```markdown
# <品牌> 官网交付文档

## 1. 一句话说明
这个站是什么架构、部署在哪、谁负责什么。

## 2. 线上地址与账号归属
| 项 | 值 | 归属 |
| 生产域名 | | 客户 |
| Cloudflare 账号 | | 客户（必须） |
| GitHub 仓库 | | 客户（必须） |
| Web3Forms key | | 客户 |

## 3. 技术栈与构建
Astro 7 / Node 22 / `npm run build` → `dist` / 零运行时、零第三方字体

## 4. 内容维护台账
## 5. 图片台账
## 6. 表单与询盘流转台账
## 7. SEO 台账
## 8. 部署与回滚台账
## 9. 已知缺口与建议
## 10. 常用操作手册（改电话/加产品/加语种/换图/接后台）
```

---

## 二、内容维护台账（表 1）

| 内容 | 文件 | 谁改 | 改了影响哪 |
|---|---|---|---|
| 品牌名/电话/邮箱/WhatsApp/统计数字/hero | `src/consts.ts` | 客户或你 | 全站页头页脚、Schema、OG |
| 界面文案（导航、按钮、表单提示） | `src/i18n.ts` | 你 | 所有页面对应位置 |
| 产品（含参数表） | `src/data/products.ts` | 客户 | 产品列表、详情页、sitemap、表单下拉 |
| 案例 | `src/data/projects.ts` | 客户 | 首页案例区、案例页 |
| FAQ | `src/data/faq.ts` | 客户 | FAQ 页 + FAQPage 结构化数据 |
| 语种 | `src/i18n.ts` + `astro.config.mjs` | 你 | 全站路由 |

## 三、图片台账（表 2）

| 目录 | 用途 | 规格 | 现有数量 |
|---|---|---|---|
| `public/images/banner/` | hero、og | 1600×1200 / 1200×630，WebP <200KB | |
| `public/images/product/` | 产品卡与详情 | 1200×900，WebP <150KB | |
| `public/images/case/` | 案例 | 1200×900，WebP <150KB | |
| `public/images/factory/` | 车间/设备 | 1600 长边 | |
| `public/images/certificate/` | 证书扫描 | 1000 宽，PNG 可 | |
| `public/images/logo/` | logo | SVG 优先 | |

写清：**哪些是客户真实照片，哪些仍是占位图**（`placeholder-*.svg`）。占位图必须在这一栏点名。

## 四、表单与询盘流转台账（表 3）

| 项 | 值 |
|---|---|
| 提交地址 | Web3Forms（`api.web3forms.com/submit`） |
| access key 存放 | `src/consts.ts` → `web3formsKey` |
| 收件邮箱 | |
| 回退机制 | key 为空时自动 `mailto:`，内容不丢 |
| 反垃圾 | 隐藏 `botcheck` 字段 |
| 是否双写数据库 | 否 / Supabase `inquiries` |
| 客户查看询盘方式 | 邮箱 / Supabase Table Editor |
| 测试记录 | 日期 + 提交结果 + 收到邮件截图 |

## 五、SEO 台账（表 4）

| 项 | 值 |
|---|---|
| 每页 title 模板 | `<关键词> \| <品牌简写>`（产品页 `<产品名> \| <品牌简写>`） |
| sitemap | `/sitemap-index.xml`（构建时自动生成） |
| robots | `public/robots.txt`，指向 sitemap |
| hreflang | `Seo.astro` 自动输出，含 `x-default` |
| 结构化数据 | Organization / Product / BreadcrumbList / FAQPage |
| 已提交搜索引擎 | Google Search Console? Bing? Yandex?（列状态） |
| 跟踪代码 | GA4 / GTM / Clarity 是否已埋、在哪个文件 |
| 关键词分配表 | 每页目标词 → 落地页（一张表，避免自相残杀） |

## 六、部署与回滚台账（表 5）

| 项 | 值 |
|---|---|
| 部署方式 | CF Pages Git 集成 / Actions / wrangler |
| 构建命令 / 输出 | `npm run build` / `dist` |
| Node 版本 | 22 |
| 回滚 | Pages → Deployments → 选上一个版本 → Rollback |
| 域名与 DNS | Cloudflare / 第三方，CNAME 指向 |
| 构建失败谁看 | 邮箱告警设置截图 |

## 七、已知缺口（表 6）

必须如实列，例：

| 缺口 | 影响 | 谁补 | 建议时间 |
|---|---|---|---|
| 无真实车间照片，hero 用占位图 | 转化率偏低 | 客户拍 6 张 1600px 照片 | 上线后 2 周内 |
| 案例仅 3 个，其中 2 个匿名 | 说服力弱 | 客户提供可公开案例 | 下季度 |
| 无阿拉伯语站，但有中东询盘 | 中东流量流失 | 加 `ar` 语种 | 视询盘量 |

## 八、常用操作手册（写成人话，客户照着能做）

### 改电话 / 邮箱 / WhatsApp
1. 打开 `src/consts.ts`
2. 改 `email` / `phone` / `whatsapp`（whatsapp 只写数字含国家码，如 `8613800001234`）
3. `git commit && git push`，1–3 分钟自动上线

### 加一个产品
1. `src/data/products.ts` 数组里加一条（`slug` 唯一，双语字段 `{ en, zh }`）
2. 图片放 `public/images/product/<slug>.webp`，把该条 `image` 指过去
3. push —— 自动生成 `/en/products/<slug>/`、`/zh/products/<slug>/` 并进 sitemap

### 加一个语种（例：越南语）
1. `src/i18n.ts`：`LOCALES` 加 `'vi'`，`LABELS` 补一套（模板已内置 vi 文案）
2. `astro.config.mjs`：`i18n.locales` 加 `'vi'`
3. 复制 `src/pages/en/` → `src/pages/vi/`，把 `lang="en"` 改成 `lang="vi"`
4. 数据文件补 `vi` 字段（缺省回落英文，所以先上线再补翻译也不会崩）

### 换图
文件名保持不变，直接覆盖 → 图片引用不用改。（改了文件名才要改 `src/data/*.ts` 或 `consts.ts` 的 `IMG`）

### 询盘进数据库
见 `07-deploy-github.md` 方案 C。

---

## 九、交付验收清单（和客户一起打勾）

- [ ] 域名能打开，`/en/` `/zh/` 都是 200
- [ ] 手机上导航能展开、产品详情能进出、表单能提交
- [ ] 提交一条测试询盘，客户邮箱收到了
- [ ] `sitemap-index.xml` 打开正常，包含全部页面
- [ ] 仓库权限已转到客户账号（或加入客户为 Admin）
- [ ] Cloudflare 账号是客户的（**不是你的**）
- [ ] 交付文档无 `TODO:` / 无占位符
- [ ] 已知缺口已书面告知客户
- [ ] 本地凭据已按客户意愿 `creds.py purge`

---

## 十、AI 可接管声明

文档末尾写一段，告诉客户「下一个人/下一个 AI 从哪开始」：

```markdown
## 接手需读的三份文件
1. src/consts.ts —— 全站品牌与联系方式的唯一来源
2. src/data/*.ts —— 全部内容数据（双语）
3. references/04-astro-playbook.md —— Astro 7 的坑与约定

改动后必须：npm run build 通过 → 再 push。构建失败不要推。
```
