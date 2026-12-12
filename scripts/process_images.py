#!/usr/bin/env python3
"""外贸站图片标准化流水线。

功能: 按分类缩放 -> 转 WebP -> 生成 JPG 兜底 -> 规范命名 -> 归档 -> 出报告

分类判定由 AI 完成后通过 --map 传入(脚本不做内容识别)。
未在 map 中的文件归入 misc 并保留原文件名(转 slug)。

用法:
  process_images.py --src <原始目录> --out <public/images> [--map map.json] [--report r.md]
  process_images.py --src <原始目录> --out <out> --dry-run     # 只出清单不处理

map.json 格式:
  {"IMG_2031.jpg": {"cat": "product", "name": "towel-set-01"},
   "厂房.png":     {"cat": "factory", "name": "workshop-overview"}}
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
import unicodedata
from pathlib import Path

# 各分类的最长边上限与 WebP 质量
CATEGORY_RULES = {
    "banner":      {"max_side": 1920, "quality": 82},
    "product":     {"max_side": 1200, "quality": 82},
    "factory":     {"max_side": 1600, "quality": 82},
    "case":        {"max_side": 1600, "quality": 82},
    "certificate": {"max_side": 1400, "quality": 90},   # 证书要能看清文字
    "logo":        {"max_side": 800,  "quality": 95},   # Logo 保清晰
    "team":        {"max_side": 1200, "quality": 82},
    "misc":        {"max_side": 1400, "quality": 82},
}

SRC_EXT = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff"}

# 质检阈值(机器可判定的部分, 视觉判定由 AI 完成)
MIN_LONG_SIDE = 800
WARN_LONG_SIDE = 1200


def slugify(text: str) -> str:
    """中文/特殊字符文件名转安全 slug。"""
    text = unicodedata.normalize("NFKD", text)
    text = text.encode("ascii", "ignore").decode()
    text = re.sub(r"[^\w\s-]", "", text).strip().lower()
    text = re.sub(r"[\s_]+", "-", text)
    text = re.sub(r"-{2,}", "-", text).strip("-")
    return text or "image"


def human(n: int) -> str:
    return f"{n / 1024:.1f} KB" if n < 1024 * 1024 else f"{n / 1024 / 1024:.2f} MB"


def main() -> int:
    ap = argparse.ArgumentParser(
        description="外贸站图片标准化流水线",
        formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__,
    )
    ap.add_argument("--src", required=True, help="客户原始素材目录")
    ap.add_argument("--out", required=True, help="输出目录, 通常是 public/images")
    ap.add_argument("--map", help="AI 判定的分类映射 JSON")
    ap.add_argument("--report", help="报告输出路径(Markdown)")
    ap.add_argument("--no-jpg-fallback", action="store_true", help="不生成 JPG 兜底副本")
    ap.add_argument("--dry-run", action="store_true", help="只列清单不处理")
    a = ap.parse_args()

    src = Path(a.src).resolve()
    out = Path(a.out).resolve()
    if not src.is_dir():
        print(f"[ERROR] 源目录不存在: {src}", file=sys.stderr)
        return 1

    # Pillow 检测
    try:
        from PIL import Image, ImageOps  # type: ignore
        has_pil = True
    except ImportError:
        has_pil = False
        if not a.dry_run:
            print("[WARN] 未安装 Pillow, 降级为「只分类归档不压缩」模式。", file=sys.stderr)
            print("       完整功能请安装:", file=sys.stderr)
            print("       python "
                  "-m venv .venv", file=sys.stderr)
            print("       .venv/Scripts/python.exe "
                  "-m pip install Pillow", file=sys.stderr)
            print("", file=sys.stderr)

    cat_map: dict = {}
    if a.map:
        mp = Path(a.map)
        if mp.exists():
            cat_map = json.loads(mp.read_text(encoding="utf-8"))
        else:
            print(f"[WARN] map 文件不存在, 全部归入 misc: {mp}", file=sys.stderr)

    images = sorted(p for p in src.rglob("*") if p.is_file() and p.suffix.lower() in SRC_EXT)
    if not images:
        print(f"[INFO] 源目录未找到图片: {src}")
        return 0

    print(f"发现 {len(images)} 张图片\n")

    rows: list[dict] = []
    counters: dict[str, int] = {}
    total_in = total_out = 0

    for img_path in images:
        orig_name = img_path.name
        size_in = img_path.stat().st_size
        total_in += size_in

        entry = cat_map.get(orig_name) or cat_map.get(str(img_path.relative_to(src)).replace("\\", "/")) or {}
        cat = entry.get("cat", "misc")
        if cat not in CATEGORY_RULES:
            cat = "misc"
        rule = CATEGORY_RULES[cat]

        base = entry.get("name") or slugify(img_path.stem)
        counters[cat] = counters.get(cat, 0) + 1
        stem = f"{cat}-{base}" if not base.startswith(cat) else base

        row = {
            "orig": orig_name, "cat": cat, "size_in": size_in,
            "dim_in": "-", "dim_out": "-", "size_out": 0,
            "new": f"{stem}.webp", "status": "", "note": "",
        }

        if not has_pil:
            # 降级: 只复制归档
            if not a.dry_run:
                dest_dir = out / cat
                dest_dir.mkdir(parents=True, exist_ok=True)
                dest = dest_dir / f"{stem}{img_path.suffix.lower()}"
                shutil.copy2(img_path, dest)
                row["new"] = f"{cat}/{dest.name}"
                row["size_out"] = size_in
                total_out += size_in
            row["status"] = "COPIED"
            row["note"] = "未安装 Pillow, 仅归档未压缩"
            rows.append(row)
            print(f"  [COPY] {orig_name} -> {cat}/{stem}{img_path.suffix.lower()}")
            continue

        try:
            with Image.open(img_path) as im:
                im = ImageOps.exif_transpose(im)      # 修正手机拍照的旋转
                w, h = im.size
                row["dim_in"] = f"{w}x{h}"
                long_side = max(w, h)

                if long_side < MIN_LONG_SIDE:
                    row["status"] = "REJECT"
                    row["note"] = f"长边仅 {long_side}px, 低于 {MIN_LONG_SIDE}px 下限"
                    rows.append(row)
                    print(f"  [REJECT] {orig_name}  ({w}x{h} 分辨率不足)")
                    continue

                if long_side < WARN_LONG_SIDE and cat in ("banner", "product"):
                    row["note"] = f"长边 {long_side}px 偏小, 建议客户提供更大原图"

                if a.dry_run:
                    row["status"] = "DRYRUN"
                    rows.append(row)
                    print(f"  [DRY] {orig_name}  {w}x{h}  -> {cat}/{stem}.webp")
                    continue

                # 缩放
                if long_side > rule["max_side"]:
                    ratio = rule["max_side"] / long_side
                    nw, nh = int(w * ratio), int(h * ratio)
                    im = im.resize((nw, nh), Image.LANCZOS)
                else:
                    nw, nh = w, h
                row["dim_out"] = f"{nw}x{nh}"

                dest_dir = out / cat
                dest_dir.mkdir(parents=True, exist_ok=True)

                # WebP 主文件
                webp_im = im.convert("RGBA") if im.mode in ("RGBA", "LA", "P") else im.convert("RGB")
                webp_path = dest_dir / f"{stem}.webp"
                webp_im.save(webp_path, "WEBP", quality=rule["quality"], method=6)
                size_out = webp_path.stat().st_size

                # JPG 兜底
                if not a.no_jpg_fallback and cat != "logo":
                    jpg_im = im.convert("RGB")
                    jpg_path = dest_dir / f"{stem}.jpg"
                    jpg_im.save(jpg_path, "JPEG", quality=rule["quality"], optimize=True, progressive=True)

                row["size_out"] = size_out
                row["new"] = f"{cat}/{stem}.webp"
                row["status"] = "OK"
                total_out += size_out
                pct = (1 - size_out / size_in) * 100 if size_in else 0
                print(f"  [OK] {orig_name}  {w}x{h} -> {nw}x{nh}  "
                      f"{human(size_in)} -> {human(size_out)}  (-{pct:.0f}%)  {cat}/{stem}.webp")

        except Exception as exc:
            row["status"] = "ERROR"
            row["note"] = str(exc)[:80]
            print(f"  [ERROR] {orig_name}: {exc}", file=sys.stderr)

        rows.append(row)

    ok = sum(1 for r in rows if r["status"] in ("OK", "COPIED"))
    rejected = sum(1 for r in rows if r["status"] == "REJECT")
    errored = sum(1 for r in rows if r["status"] == "ERROR")

    print(f"\n{'=' * 60}")
    print(f"处理完成: 成功 {ok} / 机器拒收 {rejected} / 出错 {errored}")
    if total_in and total_out:
        print(f"体积: {human(total_in)} -> {human(total_out)}  (-{(1 - total_out / total_in) * 100:.0f}%)")
    print(f"输出目录: {out}")
    print(f"{'=' * 60}")
    print("\n提示: 机器只判定了分辨率与格式。清晰度、水印、画面整洁度、行业相关性")
    print("      需要 AI 用 Read 工具逐张目视判定, 标准见 references/02-asset-ingest.md")

    if a.report:
        rp = Path(a.report)
        rp.parent.mkdir(parents=True, exist_ok=True)
        lines = [
            "# 图片处理报告", "",
            f"- 源目录: `{src}`",
            f"- 输出目录: `{out}`",
            f"- 总计 {len(rows)} 张 | 成功 {ok} | 机器拒收 {rejected} | 出错 {errored}",
        ]
        if total_in and total_out:
            lines.append(f"- 体积 {human(total_in)} → {human(total_out)} "
                         f"(压缩 {(1 - total_out / total_in) * 100:.0f}%)")
        lines += [
            "", "## 明细", "",
            "| 原文件名 | 分类 | 原尺寸 | 输出尺寸 | 原体积 | 输出体积 | 新文件名 | 状态 | 备注 |",
            "|---|---|---|---|---|---|---|---|---|",
        ]
        for r in rows:
            lines.append(
                f"| {r['orig']} | {r['cat']} | {r['dim_in']} | {r['dim_out']} | "
                f"{human(r['size_in'])} | {human(r['size_out']) if r['size_out'] else '-'} | "
                f"`{r['new']}` | {r['status']} | {r['note']} |"
            )
        lines += [
            "", "## 后续待办", "",
            "- [ ] AI 目视复检: 清晰度 / 水印 / 画面整洁 / 行业相关性 / B2B 调性",
            "- [ ] 对照页面素材需求表, 列出缺口",
            "- [ ] 缺口按优先级填补: 回问客户 → 免费商用图库 → AI 生成(需告知积分)",
            "- [ ] 每个图位在交付文档中留一条 AI 配图 Prompt 作为替换预案",
        ]
        rp.write_text("\n".join(lines), encoding="utf-8")
        print(f"\n报告已写入: {rp}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
