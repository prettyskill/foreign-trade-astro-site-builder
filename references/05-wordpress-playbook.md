# WordPress 外贸站专家手册（方案 D 专属）

## 能力边界（必须先跟客户讲清楚）

AI 无法远程点击 WordPress 后台。本技能在 WordPress 方案下能做的和不能做的：

**能做**
- 生成完整的主题子主题源码、functions.php、自定义模板、CSS，托管 GitHub
- 生成一键安装脚本（WP-CLI 脚本），客户在服务器上跑一条命令完成插件安装与配置
- 生成全站双语文案（英/中）并导出为可批量导入的 WXR/CSV
- 生成 Elementor 页面模板 JSON，客户在后台一键导入
- 生成 wp-config 安全加固片段、.htaccess、伪静态规则
- 输出每一步的分步图文操作手册

**不能做**
- 远程登录客户服务器执行命令（除非客户提供 SSH 且明确授权，且需逐条确认）
- 在 WordPress 可视化后台里拖拽排版
- 代客户购买域名、服务器、备案

因此方案 D 的交付方式是：**源码 + 自动化脚本 + 逐步操作手册**，客户按手册执行，遇到问题回来问。

## 服务器最低要求

| 项 | 最低 | 推荐 |
|---|-----|------|
| CPU / 内存 | 1核 1G | 2核 4G |
| PHP | 8.0 | 8.2 |
| MySQL / MariaDB | 5.7 / 10.4 | 8.0 / 10.11 |
| Web Server | Apache / Nginx | LiteSpeed（配 LiteSpeed Cache 效果最好） |
| 磁盘 | 20G SSD | 40G SSD |
| 面板 | 无 | 宝塔国际版 / aaPanel / CyberPanel |

海外访问优先选新加坡、香港（中国）、洛杉矶节点；同时全站套 Cloudflare 免费 CDN。

## 插件清单（外贸刚需，宁缺毋滥）

装太多插件是 WordPress 站变慢和被黑的头号原因。以下是精简后的必装清单：

| 类别 | 插件 | 版本要求 | 作用 | 备注 |
|-----|------|---------|------|------|
| 主题 | **Astra** | 免费版 | 轻量外贸主题基座 | 不装 Astra Pro，免费版够用 |
| 页面构建 | **Elementor** | 免费版 | 可视化排版 | 客户后期自己改页面全靠它 |
| 多语言 | **Polylang** | 免费版 | 中英双语 | 优先 Polylang 而非 WPML（WPML 收费且更重） |
| 询盘 | **Contact Form 7** | 最新 | 询盘表单 | 配 Flamingo 存档提交记录 |
| 询盘存档 | **Flamingo** | 最新 | 表单数据落库，防邮件丢失 | CF7 官方配套，必装 |
| 邮件送达 | **WP Mail SMTP** | 最新 | 走 SMTP 发信，避免进垃圾箱 | **不装这个询盘邮件大概率收不到** |
| WhatsApp | **Click to Chat** | 最新 | 悬浮 WhatsApp 按钮 | 比 Joinchat 更轻 |
| SEO | **Rank Math SEO** | 免费版 | Meta / Sitemap / Schema / 面包屑 | 免费版功能强于 Yoast 免费版 |
| 缓存 | **LiteSpeed Cache**（LiteSpeed 服务器）<br>或 **WP Super Cache**（Apache/Nginx） | 最新 | 页面缓存 | 按服务器类型二选一，**不要同时装两个缓存插件** |
| 图片优化 | **ShortPixel** 或 **EWWW Image Optimizer** | 免费版 | 自动转 WebP + 压缩 | 免费额度够中小站 |
| 备份 | **UpdraftPlus** | 免费版 | 定时备份到 Google Drive | 必须配置好远程存储，本地备份等于没备份 |
| 安全 | **Wordfence Security** | 免费版 | 防火墙 + 登录防爆破 + 恶意文件扫描 | 免费版足够 |

**明确不装**：任何"一键优化大师"类国产插件、多个 SEO 插件并存、多个缓存插件并存、来源不明的破解版付费插件（外贸站被黑八成源于此）。

## WP-CLI 一键安装脚本

生成 `deploy/setup-wordpress.sh`，客户 SSH 到服务器后跑一遍：

```bash
#!/bin/bash
set -e
# 在 WordPress 根目录执行

echo "==> 安装主题"
wp theme install astra --activate

echo "==> 安装插件"
wp plugin install \
  elementor polylang contact-form-7 flamingo wp-mail-smtp \
  click-to-chat-for-whatsapp seo-by-rank-math \
  litespeed-cache shortpixel-image-optimiser \
  updraftplus wordfence \
  --activate

echo "==> 基础设置"
wp option update blogname "{{BRAND_FULL}}"
wp option update blogdescription "{{TAGLINE}}"
wp option update timezone_string "Asia/Shanghai"
wp rewrite structure '/%postname%/' --hard
wp rewrite flush --hard

echo "==> 删除默认内容"
wp post delete 1 --force 2>/dev/null || true   # Hello World
wp post delete 2 --force 2>/dev/null || true   # Sample Page
wp plugin delete akismet hello 2>/dev/null || true
wp theme delete twentytwentythree twentytwentyfour 2>/dev/null || true

echo "==> 创建页面结构（英文）"
for p in "Home" "About Us" "Products" "Projects" "FAQ" "Contact Us"; do
  wp post create --post_type=page --post_title="$p" --post_status=publish
done

echo "==> 设置静态首页"
HOME_ID=$(wp post list --post_type=page --title="Home" --field=ID | head -1)
wp option update show_on_front page
wp option update page_on_front "$HOME_ID"

echo "==> 配置 Polylang 双语"
wp pll lang create English en en_US 2>/dev/null || true
wp pll lang create 中文 zh zh_CN 2>/dev/null || true
wp pll option default_lang en

echo "==> 完成。接下来请手动完成："
echo "   1. WP Mail SMTP 填写 SMTP 账号密码"
echo "   2. Contact Form 7 导入询盘表单模板"
echo "   3. Elementor 导入页面模板 JSON"
echo "   4. Rank Math 运行 Setup Wizard"
echo "   5. UpdraftPlus 绑定远程存储"
```

若服务器没有 WP-CLI，脚本开头加安装：

```bash
curl -O https://raw.githubusercontent.com/wp-cli/builds/gh-pages/phar/wp-cli.phar
chmod +x wp-cli.phar && sudo mv wp-cli.phar /usr/local/bin/wp
```

## GitHub 托管范围（方案 D）

WordPress 的 `wp-content/uploads`（媒体库）和数据库不适合进 Git。托管这些：

```
<repo-root>/
├── wp-content/
│   ├── themes/
│   │   └── astra-child/           # 子主题，所有定制代码放这
│   │       ├── style.css
│   │       ├── functions.php
│   │       ├── header.php
│   │       ├── footer.php
│   │       ├── page-templates/
│   │       └── assets/
│   └── mu-plugins/
│       └── site-config.php        # 站点级强制配置（不会被误停用）
├── deploy/
│   ├── setup-wordpress.sh
│   ├── nginx.conf                 # 或 .htaccess
│   └── wp-config-snippet.php      # 安全加固片段（不含真实密钥）
├── elementor-templates/
│   ├── home.json
│   ├── about.json
│   └── products.json
├── content/
│   ├── en/                        # 英文文案 Markdown，供人工/批量导入
│   └── zh/
├── docs/
│   └── deployment-guide.md
└── .gitignore                     # 排除 wp-config.php / uploads / 所有核心文件
```

`.gitignore` 必须包含：

```
wp-config.php
wp-content/uploads/
wp-content/cache/
wp-content/upgrade/
wp-content/plugins/
wp-admin/
wp-includes/
/*.php
!index.php
.env.local
```

## 子主题 functions.php 关键片段

```php
<?php
// 加载父主题样式
add_action('wp_enqueue_scripts', function () {
    wp_enqueue_style('astra-parent', get_template_directory_uri() . '/style.css');
    wp_enqueue_style('astra-child', get_stylesheet_uri(), ['astra-parent'], '1.0.0');
});

// 移除 WordPress 版本号（安全）
remove_action('wp_head', 'wp_generator');

// 禁用 XML-RPC（外贸站被爆破的主要入口）
add_filter('xmlrpc_enabled', '__return_false');

// 禁用 Emoji 脚本（提速）
remove_action('wp_head', 'print_emoji_detection_script', 7);
remove_action('wp_print_styles', 'print_emoji_styles');

// 询盘表单提交后附带来源页面，方便判断客户从哪个产品页来的
add_filter('wpcf7_posted_data', function ($data) {
    $data['source_page'] = $_SERVER['HTTP_REFERER'] ?? 'direct';
    return $data;
});

// 图片自动加 alt（用文件名兜底，避免 SEO 扣分）
add_filter('wp_get_attachment_image_attributes', function ($attr, $attachment) {
    if (empty($attr['alt'])) {
        $attr['alt'] = get_the_title($attachment->ID) . ' - {{BRAND_SHORT}}';
    }
    return $attr;
}, 10, 2);
```

## 安全加固（wp-config.php 追加）

```php
define('DISALLOW_FILE_EDIT', true);      // 禁用后台代码编辑器
define('WP_AUTO_UPDATE_CORE', 'minor');  // 自动打小版本安全补丁
define('WP_POST_REVISIONS', 5);          // 限制修订版本，防数据库膨胀
define('EMPTY_TRASH_DAYS', 7);
define('FORCE_SSL_ADMIN', true);
```

另外必做：
- 后台登录地址改掉（WPS Hide Login 插件），`/wp-admin` 每天被扫上千次
- 管理员用户名绝不用 `admin`
- 开启 Wordfence 的登录失败锁定
- 数据库表前缀改掉（不用默认 `wp_`）

## 询盘表单模板（Contact Form 7）

```
<label>Your Name *
  [text* your-name placeholder "John Smith"]</label>
<label>Company
  [text company placeholder "Company Name"]</label>
<label>Country/Region *
  [text* country placeholder "United States"]</label>
<label>Business Email *
  [email* your-email placeholder "john@company.com"]</label>
<label>WhatsApp / Phone
  [tel whatsapp placeholder "+1 234 567 8900"]</label>
<label>Product of Interest
  [text product]</label>
<label>Estimated Quantity
  [text quantity placeholder "e.g. 5000 pcs"]</label>
<label>Your Requirements
  [textarea your-message x5]</label>
[hidden source_page]
[submit "Send Inquiry"]
```

邮件模板 Subject 建议：`[New Inquiry] {{BRAND}} - [country] - [product]`，方便邮箱里按国家和产品过滤。

## 交付前检查清单

- [ ] 后台登录地址已修改并记录在交付文档
- [ ] SMTP 已配置，实测收到询盘邮件（自己填一次表单验证）
- [ ] Flamingo 里能看到提交记录
- [ ] Polylang 中英切换正常，六大页面双语齐全
- [ ] Rank Math Sitemap 可访问（`/sitemap_index.xml`）
- [ ] 缓存插件已开启且页面正常（清缓存后再验证一次）
- [ ] UpdraftPlus 已绑定远程存储并跑通一次完整备份
- [ ] Wordfence 已完成初次扫描，无高危项
- [ ] SSL 已生效，全站 https，无混合内容警告
- [ ] 移动端实机打开正常
- [ ] Lighthouse Performance ≥ 70（WordPress 达到 90 很难，70 是合理目标）
