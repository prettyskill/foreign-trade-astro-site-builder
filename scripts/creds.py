#!/usr/bin/env python3
"""凭据安全管理 —— 外贸建站技能专用。

设计原则:
  1. 凭据存放在用户级目录, 物理上不在任何项目仓库内
  2. 任何输出一律脱敏, 完整值只在脚本内部使用
  3. 支持 --stdin 输入, 避免密钥进入 shell 历史
  4. 支持按项目/全量物理销毁

用法:
  creds.py set   --project P --key K (--value V | --stdin)
  creds.py get   --project P [--key K] [--raw]      # --raw 仅供其他脚本内部调用
  creds.py check --project P --plan A|B|C|D
  creds.py list
  creds.py purge --project P --confirm
  creds.py purge --all --confirm
"""
from __future__ import annotations

import argparse
import json
import os
import stat
import sys
from datetime import datetime, timezone, timedelta
from pathlib import Path

CRED_DIR = Path.home() / ".ftsb-credentials"
CRED_FILE = CRED_DIR / "credentials.json"
README_FILE = CRED_DIR / "README-SECURITY.txt"

WARNING = (
    "此文件包含可操作你 GitHub 仓库与服务器的敏感凭据。"
    "禁止转发他人、禁止上传网盘、禁止放入任何代码仓库。"
)

README_TEXT = """\
==========================================================
  外贸建站技能 · 本地凭据存储目录
==========================================================

本目录下的 credentials.json 保存了你在建站过程中提供的
GitHub 个人访问令牌(PAT)、API 密钥、服务器与数据库凭据。

【安全须知】

  1. 禁止把本文件或本目录转发给他人
  2. 禁止上传到任何网盘、云同步目录、聊天群
  3. 禁止放入任何 Git 仓库(即使是私有仓库)
  4. 建议对本文件夹开启 Windows 加密:
       右键 -> 属性 -> 高级 -> 勾选"加密内容以便保护数据"
  5. 建议给 GitHub PAT 设置 90 天有效期, 到期自动失效
  6. 如怀疑电脑被他人使用, 立即到 GitHub 后台吊销 PAT:
       Settings -> Developer settings -> Personal access tokens

【彻底销毁】

  在对话中发送: 清除本项目所有记忆与敏感密钥

  或手动执行:
    python creds.py purge --project <项目名> --confirm
    python creds.py purge --all --confirm

  注意: 删除本地文件不会让 GitHub PAT 失效,
        必须去 GitHub 后台点 Delete 才是真正吊销。

==========================================================
"""

# 敏感字段: 输出时必须脱敏
SENSITIVE_KEYS = {
    "GITHUB_PAT", "SUPABASE_SERVICE_ROLE", "SERVER_AUTH", "SERVER_PASSWORD",
    "DB_PASSWORD", "SSH_KEY", "SMTP_PASSWORD", "API_KEY",
    "CLOUDFLARE_API_TOKEN",
}

# 各方案必填字段
COMMON_REQUIRED = [
    "GITHUB_USER", "GITHUB_PAT", "GITHUB_REPO",
    "BRAND_FULL", "BRAND_SHORT", "PRIMARY_KEYWORD",
]
PLAN_REQUIRED = {
    # 方案 A/C 默认依赖 Cloudflare Pages, 需预收集 Cloudflare 凭据以实现全程无人值守部署
    "A": ["CLOUDFLARE_ACCOUNT_ID", "CLOUDFLARE_API_TOKEN"],
    "B": [],
    "C": ["CLOUDFLARE_ACCOUNT_ID", "CLOUDFLARE_API_TOKEN",
          "SUPABASE_URL", "SUPABASE_ANON_KEY"],
    "D": ["SERVER_HOST", "SERVER_PORT", "SERVER_USER", "SERVER_AUTH",
          "DB_NAME", "DB_USER", "DB_PASSWORD"],
}
SOFT_REQUIRED = ["DOMAIN"]

CST = timezone(timedelta(hours=8))


def now_iso() -> str:
    return datetime.now(CST).isoformat(timespec="seconds")


def mask(key: str, value: str) -> str:
    """脱敏显示。敏感字段只留首4后4。"""
    if key not in SENSITIVE_KEYS:
        return value
    if not value:
        return "(empty)"
    if len(value) <= 10:
        return value[:2] + "*" * 6
    return f"{value[:4]}{'*' * 4}...{value[-4:]}"


def ensure_dir() -> None:
    CRED_DIR.mkdir(parents=True, exist_ok=True)
    if not README_FILE.exists():
        README_FILE.write_text(README_TEXT, encoding="utf-8")
    # 尽力收紧权限(Windows 上 chmod 效果有限, 但不影响功能)
    try:
        os.chmod(CRED_DIR, stat.S_IRWXU)
    except OSError:
        pass


def load() -> dict:
    if not CRED_FILE.exists():
        return {"_warning": WARNING, "_updated": now_iso(), "projects": {}}
    try:
        data = json.loads(CRED_FILE.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"[ERROR] 凭据文件损坏, 无法解析: {exc}", file=sys.stderr)
        print(f"        文件位置: {CRED_FILE}", file=sys.stderr)
        print("        请手动检查或删除后重新录入。", file=sys.stderr)
        sys.exit(2)
    data.setdefault("projects", {})
    data["_warning"] = WARNING
    return data


def save(data: dict) -> None:
    ensure_dir()
    data["_updated"] = now_iso()
    CRED_FILE.write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    try:
        os.chmod(CRED_FILE, stat.S_IRUSR | stat.S_IWUSR)
    except OSError:
        pass


# ---------------------------------------------------------------- commands

def cmd_set(args: argparse.Namespace) -> int:
    if args.stdin:
        value = sys.stdin.read().strip()
    elif args.value is not None:
        value = args.value
    else:
        print("[ERROR] 需要 --value 或 --stdin 之一", file=sys.stderr)
        return 1
    if not value:
        print("[ERROR] 值为空", file=sys.stderr)
        return 1

    data = load()
    proj = data["projects"].setdefault(args.project, {"created": now_iso()})
    proj[args.key] = value
    proj["_updated"] = now_iso()
    save(data)
    print(f"[OK] {args.project}.{args.key} 已保存 ({mask(args.key, value)})")
    return 0


def cmd_get(args: argparse.Namespace) -> int:
    data = load()
    proj = data["projects"].get(args.project)
    if not proj:
        print(f"[ERROR] 项目不存在: {args.project}", file=sys.stderr)
        return 1

    if args.key:
        if args.key not in proj:
            print(f"[ERROR] 字段不存在: {args.key}", file=sys.stderr)
            return 1
        val = proj[args.key]
        # --raw 供 gh_api.py 等内部脚本调用, 不做脱敏, 但绝不由 AI 直接执行展示
        print(val if args.raw else mask(args.key, val))
        return 0

    print(f"项目: {args.project}")
    for k, v in proj.items():
        if k.startswith("_"):
            continue
        print(f"  {k:<24} = {mask(k, v)}")
    return 0


def cmd_check(args: argparse.Namespace) -> int:
    data = load()
    proj = data["projects"].get(args.project, {})
    plan = (args.plan or proj.get("PLAN") or "A").upper()

    required = COMMON_REQUIRED + PLAN_REQUIRED.get(plan, [])
    missing = [k for k in required if not proj.get(k)]
    soft_missing = [k for k in SOFT_REQUIRED if not proj.get(k)]

    print(f"项目: {args.project}   方案: {plan}")
    print(f"必填项: {len(required)} 项, 已填 {len(required) - len(missing)} 项")

    for k in required:
        ok = "[OK]  " if proj.get(k) else "[MISS]"
        val = mask(k, proj.get(k, "")) if proj.get(k) else "-- 缺失 --"
        print(f"  {ok} {k:<24} {val}")

    for k in SOFT_REQUIRED:
        ok = "[OK]  " if proj.get(k) else "[WARN]"
        val = proj.get(k) or "-- 缺失(可用平台临时域名先上线) --"
        print(f"  {ok} {k:<24} {val}")

    if missing:
        print(f"\n[GATE-FAIL] 阶段 2 闸门未通过, 还缺 {len(missing)} 项: {', '.join(missing)}")
        return 1
    if soft_missing:
        print(f"\n[GATE-PASS] 闸门通过 (软缺失: {', '.join(soft_missing)}, 记入待办)")
    else:
        print("\n[GATE-PASS] 阶段 2 闸门通过, 全部资料齐备")
    return 0


def cmd_list(_args: argparse.Namespace) -> int:
    data = load()
    projects = data.get("projects", {})
    if not projects:
        print("(暂无任何项目凭据记录)")
        return 0
    print(f"凭据文件: {CRED_FILE}")
    print(f"共 {len(projects)} 个项目:\n")
    for name, proj in projects.items():
        fields = [k for k in proj if not k.startswith("_")]
        print(f"  {name:<20} 字段 {len(fields)} 项   创建于 {proj.get('created', '?')}")
    return 0


def cmd_purge(args: argparse.Namespace) -> int:
    if not args.confirm:
        print("[ERROR] 销毁是不可逆操作, 必须加 --confirm", file=sys.stderr)
        return 1

    data = load()

    if args.all:
        count = len(data.get("projects", {}))
        if CRED_FILE.exists():
            # 覆写后删除, 降低磁盘残留恢复的可能
            try:
                size = CRED_FILE.stat().st_size
                CRED_FILE.write_bytes(b"\x00" * size)
            except OSError:
                pass
            CRED_FILE.unlink()
        print(f"[PURGED] 已物理删除全部凭据 ({count} 个项目)")
        print(f"         文件已移除: {CRED_FILE}")
        print("\n[重要] 本地删除不等于令牌失效。请务必到 GitHub 后台吊销 PAT:")
        print("       Settings -> Developer settings -> Personal access tokens -> Delete")
        return 0

    if not args.project:
        print("[ERROR] 需要 --project 或 --all", file=sys.stderr)
        return 1
    if args.project not in data.get("projects", {}):
        print(f"[ERROR] 项目不存在: {args.project}", file=sys.stderr)
        return 1

    removed = data["projects"].pop(args.project)
    fields = [k for k in removed if not k.startswith("_")]
    save(data)
    print(f"[PURGED] 已删除项目 '{args.project}' 的 {len(fields)} 项凭据:")
    for k in fields:
        print(f"           - {k}")
    print("\n未受影响: GitHub 仓库 / 线上网站 / 交付文档 / 图片素材库")
    print("\n[重要] 本地删除不等于令牌失效。请到 GitHub 后台吊销该 PAT:")
    print("       Settings -> Developer settings -> Personal access tokens -> Delete")
    return 0


def main() -> int:
    p = argparse.ArgumentParser(
        description="外贸建站技能 · 凭据安全管理",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("set", help="写入一项凭据")
    s.add_argument("--project", required=True)
    s.add_argument("--key", required=True)
    s.add_argument("--value")
    s.add_argument("--stdin", action="store_true", help="从标准输入读取值(推荐, 不进 shell 历史)")
    s.set_defaults(func=cmd_set)

    g = sub.add_parser("get", help="读取凭据(默认脱敏)")
    g.add_argument("--project", required=True)
    g.add_argument("--key")
    g.add_argument("--raw", action="store_true", help="输出明文, 仅供其他脚本内部调用")
    g.set_defaults(func=cmd_get)

    c = sub.add_parser("check", help="校验方案必填项是否齐备")
    c.add_argument("--project", required=True)
    c.add_argument("--plan", choices=["A", "B", "C", "D", "a", "b", "c", "d"])
    c.set_defaults(func=cmd_check)

    l = sub.add_parser("list", help="列出所有项目")
    l.set_defaults(func=cmd_list)

    d = sub.add_parser("purge", help="物理销毁凭据")
    d.add_argument("--project")
    d.add_argument("--all", action="store_true")
    d.add_argument("--confirm", action="store_true")
    d.set_defaults(func=cmd_purge)

    args = p.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
