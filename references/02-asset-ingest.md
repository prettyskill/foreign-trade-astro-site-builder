# 多源资料智能解析手册（阶段 3）

目标：把客户丢过来的一堆杂乱文件，变成一份**可直接建站用的标准化素材库 + 缺口报告**。

## 环境准备（首次使用）

图片流水线依赖 Pillow。检查并安装到隔离 venv：

```bash
PY=python
VENV=.venv

# 若 venv 不存在则创建
[ -d "$VENV" ] || "$PY" -m venv "$VENV"
"$VENV/Scripts/python.exe" -m pip install -q Pillow
```

之后所有图片脚本用 `$VENV/Scripts/python.exe` 运行。`process_images.py` 在缺少 Pillow 时会给出明确提示并降级为「只分类不压缩」模式，不会崩溃。

---

## 一、图片素材质检与取舍

### 1.1 判定标准（AI 视觉审查 + 机器指标双重）

用 Read 工具直接查看图片，逐张按下表判定。**机器指标先过滤，AI 视觉再定夺。**

| 维度 | 保留 | 舍弃 |
|-----|------|------|
| 分辨率 | 长边 ≥ 1200px（Banner 需 ≥ 1920px） | 长边 < 800px，放大即糊 |
| 清晰度 | 主体边缘锐利、细节可辨 | 明显模糊、抖动、失焦 |
| 水印 | 无水印，或仅角落小 Logo（可裁切） | 大面积平铺水印、他人品牌水印、图库预览水印 |
| 画面整洁 | 背景干净或可抠图、无杂物 | 车间地面杂乱、有无关人员、有中文告示牌乱入 |
| 内容相关 | 产品/工厂/车间/仓库/认证/团队/装箱发货 | 聚餐照、风景照、截图、微信聊天记录、表情包 |
| B2B 调性 | 专业、真实、有质感 | 过度美颜、加了花哨滤镜、贴了促销标语 |
| 合规 | 客户自有版权 | 明显是从竞品站或百度图片扒的 |

**判定输出格式**（每张一行，写入报告）：

```
| 文件名 | 尺寸 | 判定 | 理由 | 归类 | 新文件名 |
|--------|------|------|------|------|----------|
| IMG_2031.jpg | 3024×4032 | ✅保留 | 产品主体清晰、白底、无水印 | product | product-towel-set-01.webp |
| WechatIMG9.jpg | 640×480 | ❌舍弃 | 分辨率不足、画面有杂物 | — | — |
```

### 1.2 标准化流水线

跑脚本自动完成压缩、转 WebP、重命名、归档：

```bash
$VENV/Scripts/python.exe scripts/process_images.py \
  --src "客户原始素材目录" \
  --out "项目目录/public/images" \
  --report "项目目录/content-source/image-report.md"
```

脚本行为：
- 按最长边限制缩放（banner 1920 / product 1200 / thumb 600 / logo 保持原尺寸）
- 转 WebP，质量 82（Logo 与证书用 90 保清晰）
- 输出目录按 `banner/ product/ factory/ certificate/ case/ logo/ misc/` 分类
- 同时保留一份 JPG 兜底副本（老浏览器与部分邮件客户端不支持 WebP）
- 生成尺寸清单与体积压缩比报告

**分类归属由 AI 判定后通过 `--map` 参数传入**（脚本不做内容识别）。格式：

```json
{"IMG_2031.jpg": {"cat": "product", "name": "towel-set-01"},
 "factory1.png": {"cat": "factory", "name": "workshop-overview"}}
```

### 1.3 文件命名规范（强制）

`<分类>-<语义英文描述>-<序号>.webp`，全小写、连字符分隔、不含中文、不含空格。

例：`product-ceramic-mug-350ml-01.webp`、`factory-injection-workshop-02.webp`、`cert-iso9001-2015.webp`

原因：中文文件名在 Cloudflare Pages / Vercel 上会被 URL 编码成乱码，且不利于图片 SEO。

### 1.4 缺图兜底

对照页面素材需求表，列出缺口：

| 页面 | 必需素材 | 数量 | 状态 |
|-----|---------|-----|------|
| Home | Hero Banner | 1 | 缺 |
| Home | 产品分类图 | 3–6 | 有 4 张 |
| Home | 工厂实力图 | 2–3 | 缺 |
| About | 厂区全景 | 1 | 有 |
| About | 生产线/质检 | 2–4 | 有 2 张 |
| About | 认证证书 | 全部 | 有 3 张 |
| Products | 每个产品主图 | 每品 1 张 | 缺 3 品 |
| Cases | 项目现场图 | 每案例 1–2 | 缺 |
| Contact | 办公/展厅 | 1 | 缺（可用纯色块+地图替代） |

缺口填补优先级：
1. **回问客户**：先问客户还有没有更多原图（很多客户第一次只发了一小部分）
2. **免费商用图库**：建议安装 `image-well` 技能搜 Openverse/Pexels/Unsplash，注意筛选 CC0/商用许可
3. **AI 生成**：最后手段。**必须先告知积分消耗**（每张约 5–10 积分）并获得明确同意，再调 ImageGen

### 1.5 AI 配图 Prompt 规范

外贸 B2B 场景的通用 Prompt 模板：

```
Professional industrial photography of <主体>, <场景/环境>,
clean modern factory setting, natural daylight from large windows,
shallow depth of field, high detail, commercial product photography,
neutral color grading, no text, no logo, no watermark, no people faces,
16:9 composition, 4K quality
```

要点：
- 必须带 `no text, no logo, no watermark` — 否则 AI 会生成乱码文字，一眼假
- 必须带 `no people faces` 或写明 `hands only` — 避免生成人脸带来的肖像权与恐怖谷问题
- 工业场景加 `natural daylight`、`clean` — 避免生成脏乱差车间
- Banner 用 16:9，产品图用 1:1，纵向模块用 4:5
- **每个生成的 Prompt 必须原样写入交付文档**，方便后期客户自己复现或替换

即使客户素材充足，也要在交付文档里为每个图位留一条 Prompt，作为素材替换预案。

---

## 二、文档素材解析

### 2.1 工具选择

| 格式 | 首选方式 | 备选 |
|-----|---------|------|
| PDF | Read 工具直接读（原生支持逐页文本+视觉） | `markitdown-skill` |
| 图片内文字 | Read 工具直接看 | `markitdown-skill` OCR / 腾讯云 OCR 技能 |
| Markdown / TXT | Read 工具 | — |
| Word / Excel / PPT | 建议安装 `markitdown-skill` 批量转 Markdown | 让客户导出为 PDF 后用 Read |

文档超过 3 个时，主动建议：「你上传的 Office 文档较多，安装 `markitdown-skill` 可以批量转换、准确率更高，要装吗？不装的话我逐个手动读也能完成，只是慢一些。」

### 2.2 提取目标（按文档类型）

| 文档类型 | 提取什么 | 落到哪里 |
|---------|---------|---------|
| 公司介绍 PPT/Word | 成立年份、厂区面积、员工数、年产能、出口国家、核心优势 | About 页 + Home 数据模块 |
| 产品手册 PDF | 产品名、型号、规格、材质、认证、应用场景、包装方式 | Products 页 |
| 参数表 Excel | 型号/尺寸/材质/MOQ/包装/价格区间 | Products 页参数表 + 产品数据源 |
| 报价单 | MOQ、付款方式、交期、贸易术语（FOB/CIF/EXW） | FAQ 页 + Products 页 |
| 资质 PDF | 证书名称、发证机构、编号、有效期 | About 页 Certifications 模块 |
| 案例台账 | 客户国家（可脱敏为"某中东五星酒店集团"）、项目规模、交付时间 | Projects & Cases 页 |

### 2.3 清洗规则

- 去掉页眉页脚、页码、"第X页共Y页"
- 去掉中文排版残留的全角空格与制表符
- 中文原文**不要直译**，交给 `06-copywriting-b2b.md` 重写为地道英文
- 涉及客户名称、报价的敏感信息，写入素材库时标记 `[SENSITIVE]`，上站前必须确认客户是否允许公开
- 提取结果写入 `content-source/extracted.md`，按 `## 来源文件名` 分节，保留溯源

---

## 三、竞品官网合规解析

### 3.1 工具选择

- 1–2 个竞品、只看首页 → 用 WebFetch，快
- 3 个以上竞品 / 需要抓整站结构 → 建议安装 `web-scraper` 技能
- 竞品站有反爬或需渲染 JS → 建议安装 `web-access` 或 `browser-use`

### 3.2 提取维度

```markdown
## 竞品：<域名>

### 站点结构
- 主导航项：Home / Products / About / Cases / Blog / Contact
- 首页模块顺序：Hero → 品类九宫格 → 数据条 → 工厂实力 → 认证墙 → 案例 → CTA → Footer
- 产品分类层级：一级 X 类 / 二级 Y 类
- 询盘入口位置与数量：首屏 1 + 每个产品卡 1 + 悬浮侧边 1 + Footer 1

### SEO 情报
- 首页 title / description 原文
- H1 用词
- 高频出现的行业关键词（列 10–15 个，带出现次数）
- URL 结构规律（/products/category/product-name 之类）

### 视觉风格
- 主色 / 辅色 / 强调色（取十六进制值）
- 字体族（英文正文用什么、标题用什么）
- 图片风格：白底产品图 / 场景图 / 实拍 vs 渲染
- 布局密度：留白多还是信息密集

### 商务表达
- CTA 按钮文案（"Get a Quote" / "Request Sample" / "Contact Us Now"）
- 信任背书方式（年数 / 客户数 / 认证 / 大客户 Logo 墙）
- 询盘表单字段清单
```

### 3.3 合规红线（必须遵守）

✅ 可以借鉴：信息架构、栏目逻辑、关键词方向、CTA 位置、表单字段设计、配色思路
❌ 严禁复制：任何一整句原文文案、产品描述、About 故事、图片、Logo、CSS 源码

分析报告写入 `content-source/competitor-analysis.md` 后，**基于分析重新原创**，不做改写式洗稿。

---

## 四、缺口报告与闸门播报

生成 `content-source/asset-gap-report.md`，并向客户播报一段人话总结：

```
素材解析完成：

📷 图片：收到 23 张，保留 16 张（已转 WebP 并分类），舍弃 7 张
   舍弃原因：4 张分辨率不足、2 张水印过重、1 张与业务无关
   缺口：Hero Banner ×1、工厂实力图 ×2、3 个产品主图、案例现场图 ×2

📄 文档：解析 4 份（产品手册 PDF、参数表 Excel、公司介绍 PPT、ISO 证书）
   已提取：企业数据 8 项、产品 24 个、认证 3 项、FAQ 素材 6 条

🔍 竞品：分析 2 个站点，提取关键词 14 个、结构模板 1 套

缺口将由 AI 兜底生成，所有 Prompt 会写进交付文档方便你后期替换真图。
现在进入需求深挖问答，共 6 题，一次一题。
```
