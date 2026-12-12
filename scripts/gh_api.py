#!/usr/bin/env python3
"""GitHub REST API 封装 —— 本机无 gh CLI 时的替代方案。

PAT 从 creds.py 管理的凭据文件读取, 绝不通过命令行参数传入。
push-dir 内置三道安全防线, 阻止密钥意外入库。

用法:
  gh_api.py create-repo   --project P --repo R [--private] [--desc "..."]
  gh_api.py push-dir      --project P --repo R --dir D [--message M] [--branch main]
  gh_api.py enable-pages  --project P --repo R [--branch main] [--path /]
  gh_api.py set-secret    --project P --repo R --name N (--value V | --stdin)
  gh_api.py repo-info     --project P --repo R
  gh_api.py scan          --dir D                    # 只做敏感串扫描, 不推送
"""
from __future__ import annotations

import argparse
import base64
import fnmatch
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

API = "https://api.github.com"

# ---------------------------------------------------------------- 安全防线

SENSITIVE_PATTERNS = [
    (r"ghp_[A-Za-z0-9]{30,}", "GitHub classic PAT"),
    (r"github_pat_[A-Za-z0-9_]{50,}", "GitHub fine-grained PAT"),
    (r"gho_[A-Za-z0-9]{30,}", "GitHub OAuth token"),
    (r"sk-[A-Za-z0-9]{20,}", "OpenAI-style API key"),
    (r"sk_live_[A-Za-z0-9]{20,}", "Stripe live key"),
    (r"service_role", "Supabase service_role key"),
    (r"-----BEGIN [A-Z ]*PRIVATE KEY-----", "Private key block"),
    (r"AKIA[0-9A-Z]{16}", "AWS access key"),
    (r"(?i)\bpassword\s*=\s*['\"][^'\"]{6,}['\"]", "Hardcoded password"),
]

BINARY_EXT = {
    ".png", ".jpg", ".jpeg", ".webp", ".gif", ".ico", ".svg", ".bmp",
    ".woff", ".woff2", ".ttf", ".otf", ".eot",
    ".pdf", ".zip", ".gz", ".tar", ".mp4", ".webm", ".mp3",
    ".xlsx", ".docx", ".pptx",
}

DEFAULT_IGNORE = [
    ".git/*", ".git", "node_modules/*", "public/*", "resources/*",
    ".astro/", ".env", ".env.local", ".env.*",
    "*.pem", "*.key", "__pycache__/*", ".DS_Store", "Thumbs.db",
]

REQUIRED_GITIGNORE_ENTRIES = [".env.local"]


def load_gitignore(root: Path) -> list[str]:
    patterns = list(DEFAULT_IGNORE)
    gi = root / ".gitignore"
    if gi.exists():
        for line in gi.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            patterns.append(line.rstrip("/") + "/*" if line.endswith("/") else line)
    return patterns


def is_ignored(rel: str, patterns: list[str]) -> bool:
    rel_posix = rel.replace("\\", "/")
    for pat in patterns:
        pat = pat.lstrip("/")
        if fnmatch.fnmatch(rel_posix, pat) or fnmatch.fnmatch(rel_posix, pat + "/*"):
            return True
        # 目录级匹配
        parts = rel_posix.split("/")
        for i in range(len(parts)):
            if fnmatch.fnmatch("/".join(parts[: i + 1]), pat):
                return True
    return False


def scan_dir(root: Path, patterns: list[str]) -> list[tuple[str, int, str, str]]:
    """返回 [(相对路径, 行号, 命中类型, 行内容摘要)]"""
    hits: list[tuple[str, int, str, str]] = []
    for f in root.rglob("*"):
        if not f.is_file():
            continue
        rel = str(f.relative_to(root))
        if is_ignored(rel, patterns):
            continue
        if f.suffix.lower() in BINARY_EXT:
            continue
        try:
            text = f.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for lineno, line in enumerate(text.splitlines(), 1):
            for pat, label in SENSITIVE_PATTERNS:
                if re.search(pat, line):
                    snippet = line.strip()[:90]
                    hits.append((rel, lineno, label, snippet))
                    break
    return hits


# ---------------------------------------------------------------- 凭据读取

def read_cred(project: str, key: str) -> str:
    cred_file = Path.home() / ".ftsb-credentials" / "credentials.json"
    if not cred_file.exists():
        die(f"凭据文件不存在: {cred_file}\n请先用 creds.py set 录入凭据。")
    data = json.loads(cred_file.read_text(encoding="utf-8"))
    proj = data.get("projects", {}).get(project)
    if not proj:
        die(f"项目不存在于凭据文件: {project}")
    val = proj.get(key)
    if not val:
        die(f"凭据字段缺失: {project}.{key}")
    return val


def mask(v: str) -> str:
    return f"{v[:4]}****...{v[-4:]}" if len(v) > 10 else "****"


def die(msg: str, code: int = 1) -> None:
    print(f"[ERROR] {msg}", file=sys.stderr)
    sys.exit(code)


# ---------------------------------------------------------------- HTTP

def request(method: str, path: str, token: str, payload: dict | None = None,
            accept: str = "application/vnd.github+json") -> tuple[int, dict]:
    url = path if path.startswith("http") else API + path
    body = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=body, method=method)
    req.add_header("Authorization", f"Bearer {token}")
    req.add_header("Accept", accept)
    req.add_header("X-GitHub-Api-Version", "2022-11-28")
    req.add_header("User-Agent", "ftsb-skill/1.0")
    if body:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            raw = resp.read()
            return resp.status, (json.loads(raw) if raw else {})
    except urllib.error.HTTPError as e:
        raw = e.read()
        try:
            detail = json.loads(raw)
        except Exception:
            detail = {"message": raw.decode(errors="ignore")[:300]}
        return e.code, detail
    except urllib.error.URLError as e:
        die(f"网络请求失败: {e.reason}")
        return 0, {}


# ---------------------------------------------------------------- commands

def cmd_create_repo(a: argparse.Namespace) -> int:
    token = read_cred(a.project, "GITHUB_PAT")
    user = read_cred(a.project, "GITHUB_USER")

    status, data = request("GET", f"/repos/{user}/{a.repo}", token)
    if status == 200:
        print(f"[SKIP] 仓库已存在: {data.get('html_url')}")
        print(f"       默认分支: {data.get('default_branch')}")
        return 0

    payload = {
        "name": a.repo,
        "description": a.desc or "Foreign trade B2B website - auto generated",
        "private": bool(a.private),
        "auto_init": True,
        "has_issues": False,
        "has_projects": False,
        "has_wiki": False,
    }
    status, data = request("POST", "/user/repos", token, payload)
    if status not in (200, 201):
        die(f"创建仓库失败 HTTP {status}: {data.get('message')}\n{json.dumps(data.get('errors', []), ensure_ascii=False)}")
    print(f"[OK] 仓库已创建: {data['html_url']}")
    print(f"     可见性: {'private' if data['private'] else 'public'}")
    print(f"     默认分支: {data.get('default_branch', 'main')}")
    return 0


def cmd_push_dir(a: argparse.Namespace) -> int:
    root = Path(a.dir).resolve()
    if not root.is_dir():
        die(f"目录不存在: {root}")

    # --- 防线 1: .gitignore 必须存在且含关键条目 ---
    gi = root / ".gitignore"
    if not gi.exists():
        die(f".gitignore 不存在: {gi}\n请先创建, 至少包含: .env.local")
    gi_text = gi.read_text(encoding="utf-8", errors="ignore")
    missing = [e for e in REQUIRED_GITIGNORE_ENTRIES if e not in gi_text]
    if missing:
        die(f".gitignore 缺少必要条目: {', '.join(missing)}")
    print("[防线1] .gitignore 检查通过")

    patterns = load_gitignore(root)

    # --- 防线 2: 敏感串扫描 ---
    hits = scan_dir(root, patterns)
    if hits:
        print("\n[防线2] !! 发现疑似敏感信息, 已中止推送 !!\n", file=sys.stderr)
        for rel, ln, label, snip in hits[:30]:
            print(f"  {rel}:{ln}  [{label}]", file=sys.stderr)
            print(f"      {snip}", file=sys.stderr)
        if len(hits) > 30:
            print(f"  ... 另有 {len(hits) - 30} 处", file=sys.stderr)
        print("\n请清理后重试。若为误报, 可加 --force-unsafe 跳过(强烈不推荐)。", file=sys.stderr)
        if not a.force_unsafe:
            return 2
        print("[WARN] --force-unsafe 已启用, 强行继续", file=sys.stderr)
    else:
        print("[防线2] 敏感串扫描通过, 未发现密钥")

    # --- 收集文件 ---
    files: list[tuple[str, Path]] = []
    for f in sorted(root.rglob("*")):
        if not f.is_file():
            continue
        rel = str(f.relative_to(root)).replace("\\", "/")
        if is_ignored(rel, patterns):
            continue
        files.append((rel, f))

    if not files:
        die("没有可推送的文件(全部被 .gitignore 排除?)")

    total_size = sum(p.stat().st_size for _, p in files)
    print(f"[防线3] 待推送 {len(files)} 个文件, 共 {total_size / 1024:.1f} KB")
    if total_size > 50 * 1024 * 1024:
        die("总体积超过 50MB, 请改用 git 命令行推送(见 07-deploy-github.md)")

    token = read_cred(a.project, "GITHUB_PAT")
    user = read_cred(a.project, "GITHUB_USER")
    branch = a.branch

    # --- 取当前分支 HEAD ---
    status, ref = request("GET", f"/repos/{user}/{a.repo}/git/ref/heads/{branch}", token)
    if status == 200:
        base_sha = ref["object"]["sha"]
        status, commit = request("GET", f"/repos/{user}/{a.repo}/git/commits/{base_sha}", token)
        base_tree = commit["tree"]["sha"]
        parents = [base_sha]
    elif status == 404:
        print(f"[INFO] 分支 {branch} 不存在, 将创建首个提交")
        base_tree, parents = None, []
    else:
        die(f"读取分支失败 HTTP {status}: {ref.get('message')}")
        return 1

    # --- 逐个创建 blob ---
    tree_items = []
    for i, (rel, path) in enumerate(files, 1):
        raw = path.read_bytes()
        status, blob = request(
            "POST", f"/repos/{user}/{a.repo}/git/blobs", token,
            {"content": base64.b64encode(raw).decode(), "encoding": "base64"},
        )
        if status not in (200, 201):
            die(f"上传 blob 失败 ({rel}) HTTP {status}: {blob.get('message')}")
        tree_items.append({"path": rel, "mode": "100644", "type": "blob", "sha": blob["sha"]})
        if i % 20 == 0 or i == len(files):
            print(f"       上传中 {i}/{len(files)}")

    # --- 建 tree ---
    tree_payload: dict = {"tree": tree_items}
    if base_tree:
        tree_payload["base_tree"] = base_tree
    status, tree = request("POST", f"/repos/{user}/{a.repo}/git/trees", token, tree_payload)
    if status not in (200, 201):
        die(f"创建 tree 失败 HTTP {status}: {tree.get('message')}")

    # --- 建 commit ---
    status, commit = request(
        "POST", f"/repos/{user}/{a.repo}/git/commits", token,
        {"message": a.message, "tree": tree["sha"], "parents": parents},
    )
    if status not in (200, 201):
        die(f"创建 commit 失败 HTTP {status}: {commit.get('message')}")

    # --- 更新 ref ---
    if parents:
        status, res = request(
            "PATCH", f"/repos/{user}/{a.repo}/git/refs/heads/{branch}", token,
            {"sha": commit["sha"], "force": False},
        )
    else:
        status, res = request(
            "POST", f"/repos/{user}/{a.repo}/git/refs", token,
            {"ref": f"refs/heads/{branch}", "sha": commit["sha"]},
        )
    if status not in (200, 201):
        die(f"更新分支失败 HTTP {status}: {res.get('message')}")

    print(f"\n[OK] 推送成功")
    print(f"     commit : {commit['sha'][:8]}")
    print(f"     分支   : {branch}")
    print(f"     文件   : {len(files)} 个")
    print(f"     仓库   : https://github.com/{user}/{a.repo}")
    return 0


def cmd_enable_pages(a: argparse.Namespace) -> int:
    token = read_cred(a.project, "GITHUB_PAT")
    user = read_cred(a.project, "GITHUB_USER")
    status, data = request(
        "POST", f"/repos/{user}/{a.repo}/pages", token,
        {"source": {"branch": a.branch, "path": a.path}},
    )
    if status == 409:
        status, data = request(
            "PUT", f"/repos/{user}/{a.repo}/pages", token,
            {"source": {"branch": a.branch, "path": a.path}},
        )
        print("[OK] Pages 配置已更新")
    elif status in (201, 204):
        print("[OK] Pages 已启用")
    else:
        die(f"启用 Pages 失败 HTTP {status}: {data.get('message')}")
    status, info = request("GET", f"/repos/{user}/{a.repo}/pages", token)
    if status == 200:
        print(f"     访问地址: {info.get('html_url')}")
        print(f"     状态: {info.get('status')}  (首次构建需 1-3 分钟)")
    return 0


def cmd_set_secret(a: argparse.Namespace) -> int:
    try:
        from nacl import encoding, public  # type: ignore
    except ImportError:
        print("[ERROR] 写 Secret 需要 PyNaCl 加密库。", file=sys.stderr)
        print("        安装: <venv>/Scripts/python.exe -m pip install pynacl", file=sys.stderr)
        print("        或改为手动在 GitHub 网页添加:", file=sys.stderr)
        print(f"        Settings -> Secrets and variables -> Actions -> New secret", file=sys.stderr)
        return 1

    value = sys.stdin.read().strip() if a.stdin else a.value
    if not value:
        die("需要 --value 或 --stdin")

    token = read_cred(a.project, "GITHUB_PAT")
    user = read_cred(a.project, "GITHUB_USER")

    status, key = request("GET", f"/repos/{user}/{a.repo}/actions/secrets/public-key", token)
    if status != 200:
        die(f"获取仓库公钥失败 HTTP {status}: {key.get('message')}")

    pk = public.PublicKey(key["key"].encode(), encoding.Base64Encoder())
    encrypted = public.SealedBox(pk).encrypt(value.encode())
    status, res = request(
        "PUT", f"/repos/{user}/{a.repo}/actions/secrets/{a.name}", token,
        {"encrypted_value": base64.b64encode(encrypted).decode(), "key_id": key["key_id"]},
    )
    if status not in (201, 204):
        die(f"写入 Secret 失败 HTTP {status}: {res.get('message')}")
    print(f"[OK] Secret {a.name} 已写入 ({mask(value)})")
    return 0


def cmd_repo_info(a: argparse.Namespace) -> int:
    token = read_cred(a.project, "GITHUB_PAT")
    user = read_cred(a.project, "GITHUB_USER")
    status, d = request("GET", f"/repos/{user}/{a.repo}", token)
    if status != 200:
        die(f"HTTP {status}: {d.get('message')}")
    print(f"仓库     : {d['full_name']}")
    print(f"URL      : {d['html_url']}")
    print(f"可见性   : {'private' if d['private'] else 'public'}")
    print(f"默认分支 : {d['default_branch']}")
    print(f"体积     : {d['size']} KB")
    print(f"更新于   : {d['updated_at']}")
    return 0


def cmd_scan(a: argparse.Namespace) -> int:
    root = Path(a.dir).resolve()
    if not root.is_dir():
        die(f"目录不存在: {root}")
    patterns = load_gitignore(root)
    hits = scan_dir(root, patterns)
    if not hits:
        print(f"[OK] 扫描完成, 未发现敏感信息  ({root})")
        return 0
    print(f"[FAIL] 发现 {len(hits)} 处疑似敏感信息:\n")
    for rel, ln, label, snip in hits:
        print(f"  {rel}:{ln}  [{label}]")
        print(f"      {snip}")
    return 2


def main() -> int:
    p = argparse.ArgumentParser(
        description="GitHub REST API 封装(无需 gh CLI)",
        formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__,
    )
    sub = p.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("create-repo")
    c.add_argument("--project", required=True)
    c.add_argument("--repo", required=True)
    c.add_argument("--private", action="store_true")
    c.add_argument("--desc")
    c.set_defaults(func=cmd_create_repo)

    u = sub.add_parser("push-dir")
    u.add_argument("--project", required=True)
    u.add_argument("--repo", required=True)
    u.add_argument("--dir", required=True)
    u.add_argument("--message", default="chore: update site")
    u.add_argument("--branch", default="main")
    u.add_argument("--force-unsafe", action="store_true", help="跳过敏感扫描(强烈不推荐)")
    u.set_defaults(func=cmd_push_dir)

    e = sub.add_parser("enable-pages")
    e.add_argument("--project", required=True)
    e.add_argument("--repo", required=True)
    e.add_argument("--branch", default="main")
    e.add_argument("--path", default="/")
    e.set_defaults(func=cmd_enable_pages)

    s = sub.add_parser("set-secret")
    s.add_argument("--project", required=True)
    s.add_argument("--repo", required=True)
    s.add_argument("--name", required=True)
    s.add_argument("--value")
    s.add_argument("--stdin", action="store_true")
    s.set_defaults(func=cmd_set_secret)

    i = sub.add_parser("repo-info")
    i.add_argument("--project", required=True)
    i.add_argument("--repo", required=True)
    i.set_defaults(func=cmd_repo_info)

    sc = sub.add_parser("scan", help="只扫描不推送")
    sc.add_argument("--dir", required=True)
    sc.set_defaults(func=cmd_scan)

    args = p.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
