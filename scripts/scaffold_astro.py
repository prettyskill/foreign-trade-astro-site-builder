#!/usr/bin/env python3
"""外贸 B2B 双语站脚手架：Astro 7 静态站生成器。

把 templates/astro-starter 复制到目标目录，替换 __PLACEHOLDER__ 占位符，
按 --locales 追加语种目录，然后（可选）本地 install + build 验证。

用法：
  python scaffold_astro.py --out D:/sites/acme --brand "ACME Chemical Equipment Co., Ltd." \
      --short ACME --domain acme-reactors.com --keyword "chemical reactor" \
      --email sales@acme-reactors.com --phone "+86 138 0000 0000" --whatsapp 8613800000000 \
      --locales en,zh [--install] [--build] [--force]

生成后仍需人工完成（脚本不代劳）：
  1. src/consts.ts 里的描述 / hero 文案改为真实卖点
  2. src/data/products.ts、projects.ts、faq.ts 换成客户真实产品与案例（数字必须真）
  3. public/images/ 下放真实照片，覆盖同名占位图
  4. 询盘表单 Web3Forms access key 写入 src/consts.ts 的 web3formsKey
"""
from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

# 与 src/i18n.ts 的 LABELS 对齐；这里没有的语言，脚本会拒绝生成
KNOWN_LOCALES = {"en", "zh", "vi", "ru", "es", "ar"}
SKIP_DIRS = {"node_modules", "dist", ".astro", ".git", "__pycache__"}


def slugify(text: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9]+", "-", text).strip("-").lower()
    return s or "site"


def copy_tree(src: Path, dst: Path) -> int:
    count = 0
    for item in src.rglob("*"):
        rel = item.relative_to(src)
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        target = dst / rel
        if item.is_dir():
            target.mkdir(parents=True, exist_ok=True)
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(item, target)
        count += 1
    return count


def substitute(dst: Path, mapping: dict[str, str]) -> list[str]:
    """按占位符替换全部文本文件，返回仍未替换的占位符清单。"""
    text_ext = {".astro", ".ts", ".mjs", ".json", ".svg", ".txt", ".md", ".yml", ".yaml", ".css", ".html"}
    leftovers: set[str] = set()
    for path in dst.rglob("*"):
        if not path.is_file() or path.suffix not in text_ext:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        original = text
        for key, value in mapping.items():
            text = text.replace(key, value)
        if text != original:
            path.write_text(text, encoding="utf-8", newline="\n")
        for m in re.finditer(r"__[A-Z0-9_]+__", text):
            leftovers.add(m.group(0))
    return sorted(leftovers)


def add_locales(dst: Path, locales: list[str]) -> list[str]:
    """为非 en/zh 语种复制页面目录（内容沿用英文，标记 TODO）。"""
    added: list[str] = []
    en_dir = dst / "src" / "pages" / "en"
    if not en_dir.exists():
        return added
    for loc in locales:
        if loc in ("en", "zh"):
            continue
        target = dst / "src" / "pages" / loc
        if target.exists():
            continue
        for item in en_dir.rglob("*"):
            rel = item.relative_to(en_dir)
            dest = target / rel
            if item.is_dir():
                dest.mkdir(parents=True, exist_ok=True)
                continue
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(
                item.read_text(encoding="utf-8").replace('lang="en"', f'lang="{loc}"'),
                encoding="utf-8",
                newline="\n",
            )
        added.append(loc)
    return added


def main() -> int:
    here = Path(__file__).resolve().parent
    default_tpl = here.parent / "templates" / "astro-starter"

    ap = argparse.ArgumentParser(
        description="Astro 7 外贸双语站脚手架",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    ap.add_argument("--out", required=True, help="生成目录")
    ap.add_argument("--brand", required=True, help="品牌英文全称")
    ap.add_argument("--short", required=True, help="品牌简写（用于 logo 与标题）")
    ap.add_argument("--brand-cn", default="", help="中文品牌名，缺省用简写")
    ap.add_argument("--domain", default="example.com", help="生产域名，不带 https://")
    ap.add_argument("--keyword", default="products", help="核心行业关键词")
    ap.add_argument("--email", default="", help="商务邮箱")
    ap.add_argument("--phone", default="", help="电话（含国家码）")
    ap.add_argument("--whatsapp", default="", help="WhatsApp 号码，纯数字含国家码，如 8613800000000")
    ap.add_argument("--address", default="", help="英文地址")
    ap.add_argument("--address-cn", default="", help="中文地址")
    ap.add_argument("--web3forms", default="", help="Web3Forms access key（留空则表单回退 mailto）")
    ap.add_argument("--desc", default="", help="站点 meta 描述（150–160 字符）")
    ap.add_argument("--hero-h1", default="", help="首页 H1")
    ap.add_argument("--hero-sub", default="", help="首页副标题")
    ap.add_argument("--locales", default="en,zh", help="语种列表，逗号分隔，默认 en,zh")
    ap.add_argument("--plan", default="A", choices=list("ABCabc"), help="部署方案 A=CF Pages B=Vercel C=CF Pages+Supabase")
    ap.add_argument("--template", default=str(default_tpl), help="模板目录")
    ap.add_argument("--install", action="store_true", help="生成后执行 npm install")
    ap.add_argument("--build", action="store_true", help="生成后执行 npm run build（隐含 --install）")
    ap.add_argument("--force", action="store_true", help="目标目录非空时仍继续")
    a = ap.parse_args()

    tpl = Path(a.template).resolve()
    if not (tpl / "package.json").exists():
        print(f"[ERROR] 模板目录无效：{tpl}", file=sys.stderr)
        return 2

    locales = [x.strip().lower() for x in a.locales.split(",") if x.strip()]
    unknown = [x for x in locales if x not in KNOWN_LOCALES]
    if unknown:
        print(f"[ERROR] 不支持的语言：{unknown}\n可选：{sorted(KNOWN_LOCALES)}", file=sys.stderr)
        return 2
    if "en" not in locales:
        print("[ERROR] en 必须包含在 --locales 里（默认语种）", file=sys.stderr)
        return 2

    out = Path(a.out).resolve()
    if out.exists() and any(out.iterdir()) and not a.force:
        print(f"[ERROR] 目标目录非空：{out}\n加 --force 覆盖生成。", file=sys.stderr)
        return 1

    brand_cn = a.brand_cn or a.short
    keyword = a.keyword.strip()
    desc = a.desc or (
        f"{a.brand} manufactures {keyword} to order: state your medium, pressure and temperature, "
        f"and we return a sized vessel, drawing and price within 12 working hours."
    )
    hero_h1 = a.hero_h1 or f"{keyword.title()} built to your process conditions"
    hero_sub = a.hero_sub or (
        f"We size vessel, material, agitation, heat transfer and sealing from your duty — "
        f"not from a catalogue page. {a.short} builds to ASME VIII Div.1 / GB/T 150."
    )

    mapping = {
        "__BRAND_FULL__": a.brand,
        "__BRAND_SHORT__": a.short,
        "__BRAND_CN__": brand_cn,
        "__SLUG__": slugify(a.short),
        "__DOMAIN__": a.domain,
        "__KEYWORD__": keyword,
        "__DESC__": desc,
        "__EMAIL__": a.email,
        "__PHONE__": a.phone,
        "__WHATSAPP__": a.whatsapp,
        "__ADDRESS__": a.address,
        "__ADDRESS_CN__": a.address_cn or a.address,
        "__WEB3FORMS__": a.web3forms,
        "__HERO_EYEBROW__": keyword.title(),
        "__HERO_H1__": hero_h1,
        "__HERO_SUB__": hero_sub,
        # 模板里写的是默认 ['en', 'zh']，按 --locales 整段替换
        "['en', 'zh']": "[" + ", ".join(f"'{x}'" for x in locales) + "]",
        "__PLAN__": a.plan.upper(),
    }

    copied = copy_tree(tpl, out)
    leftover = substitute(out, mapping)
    added = add_locales(out, locales)

    # 每个语种目录都要有页面，否则 i18n 会 404
    missing_pages = [
        loc for loc in locales if not (out / "src" / "pages" / loc / "index.astro").exists()
    ]

    print("[OK] Astro 站点已生成\n")
    print(f"  目录   : {out}")
    print(f"  品牌   : {a.brand} ({a.short})")
    print(f"  域名   : https://{a.domain}")
    print(f"  关键词 : {keyword}")
    print(f"  语种   : {', '.join(locales)}" + (f"（新增目录：{', '.join(added)}）" if added else ""))
    print(f"  方案   : {a.plan.upper()}")
    print(f"  文件   : {copied} 个\n")
    print("  src/consts.ts     品牌、联系方式、统计数字")
    print("  src/i18n.ts       界面文案（每语种一套）")
    print("  src/data/         products / projects / faq 内容数据")
    print("  src/components/   Header / Footer / InquiryForm / Seo / Breadcrumbs")
    print("  src/pages/<lang>/ 每语种六大页面 + 产品详情动态路由")
    print("  public/           _headers / _redirects / robots.txt / images")

    if leftover:
        print(f"\n[WARN] 仍有未替换占位符：{', '.join(leftover)}")
    if missing_pages:
        print(f"[WARN] 这些语种缺 index.astro：{', '.join(missing_pages)}")

    if a.build or a.install:
        npm = shutil.which("npm")
        if not npm:
            print("\n[ERROR] 找不到 npm，跳过依赖安装。", file=sys.stderr)
            return 1
        print("\n[RUN] npm install ...")
        r = subprocess.run([npm, "install", "--no-audit", "--no-fund"], cwd=out)
        if r.returncode != 0:
            return r.returncode
        if a.build:
            print("\n[RUN] npm run build ...")
            r = subprocess.run([npm, "run", "build"], cwd=out)
            if r.returncode != 0:
                return r.returncode
            dist = out / "dist"
            html = len(list(dist.rglob("*.html"))) if dist.exists() else 0
            print(f"\n[OK] 构建完成：dist/ 共 {html} 个 HTML")

    print("\n" + "=" * 62)
    print("接下来必须做的四件事（脚本不代劳）：")
    print("  1. src/consts.ts —— 改描述、hero 文案、统计数字为真实值")
    print("  2. src/data/*.ts —— 换真实产品/案例/FAQ（数字必须真，不能编）")
    print("  3. public/images/ —— 放真实照片覆盖占位图（WebP，长边 1600px，<200KB）")
    print("  4. src/consts.ts 的 web3formsKey —— 填 Web3Forms key，否则表单回退 mailto")
    print("=" * 62)
    return 0


if __name__ == "__main__":
    sys.exit(main())
