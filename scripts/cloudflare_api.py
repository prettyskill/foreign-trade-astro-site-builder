#!/usr/bin/env python3
"""Cloudflare Pages 自动部署 —— 外贸建站技能专用。

通过 Cloudflare REST API 自动完成 Pages 项目创建、构建变量设置、部署触发、
自定义域名绑定, 配合 gh_api.py 实现「凭据预收集 → 全程无人值守部署」。

安全设计(与 gh_api.py 保持一致):
  1. 令牌只从本地凭据文件读取(由 creds.py 管理), 绝不接受命令行参数传 token
  2. 所有输出一律脱敏, 完整令牌绝不打印
  3. 操作后只返回状态, 不回显任何密钥

凭据文件字段(由 creds.py 写入):
  CLOUDFLARE_ACCOUNT_ID   账户 ID(可在右下角 "My Profile" 或任意资源页找到)
  CLOUDFLARE_API_TOKEN    API 令牌(需 Account:Cloudflare Pages:Edit 权限;
                           若用本脚本绑域名且域名 DNS 不在 Cloudflare,
                           还需 Zone:Zone:Read 以便返回 CNAME 指引)

用法:
  cloudflare_api.py verify-token --project P
  cloudflare_api.py create-pages-project --project P --repo owner/name [--name 项目名]
  cloudflare_api.py set-build-var --project P --name NODE_VERSION --value 0.140.2
  cloudflare_api.py trigger-deploy --project P
  cloudflare_api.py add-domain --project P --domain www.example.com
  cloudflare_api.py list-deployments --project P
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CREDS = HERE / "creds.py"
PY = sys.executable
API = "https://api.cloudflare.com/client/v4"


# ---------------------------------------------------------------- helpers

def _mask(token: str) -> str:
    if not token or len(token) <= 10:
        return "****"
    return f"{token[:4]}{'*' * 4}...{token[-4:]}"


def _cred(project: str, key: str):
    """通过 creds.py get --raw 读取明文, 仅供脚本内部使用, 绝不由 AI 打印。"""
    r = subprocess.run(
        [PY, str(CREDS), "get", "--project", project, "--key", key, "--raw"],
        capture_output=True, text=True,
    )
    if r.returncode != 0 or not r.stdout.strip():
        return None
    return r.stdout.strip()


def _creds(project: str):
    account = _cred(project, "CLOUDFLARE_ACCOUNT_ID")
    token = _cred(project, "CLOUDFLARE_API_TOKEN")
    if not account or not token:
        print("[ERROR] 缺少 Cloudflare 凭据, 请先运行:", file=sys.stderr)
        print(f"        creds.py set --project {project} --key CLOUDFLARE_ACCOUNT_ID --value <id>", file=sys.stderr)
        print(f"        creds.py set --project {project} --key CLOUDFLARE_API_TOKEN --value <token> (--stdin 更安全)", file=sys.stderr)
        sys.exit(1)
    name = _cred(project, "CLOUDFLARE_PROJECT")
    return account, token, name


def _headers(token: str) -> dict:
    return {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }


def _call(method: str, url: str, token: str, body=None):
    import urllib.request
    import urllib.error
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(url, data=data, headers=_headers(token), method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        try:
            payload = json.loads(e.read().decode("utf-8"))
        except Exception:
            payload = {"success": False, "errors": [{"message": e.reason}]}
        return payload
    except Exception as e:  # noqa: BLE001
        return {"success": False, "errors": [{"message": str(e)}]}


def _project_name(project: str) -> str:
    """Cloudflare Pages 项目名: 优先用已存 CLOUDFLARE_PROJECT, 否则用 GITHUB_REPO 短名。"""
    saved = _cred(project, "CLOUDFLARE_PROJECT")
    if saved:
        return saved
    repo = _cred(project, "GITHUB_REPO") or project
    return repo.lower().replace("_", "-")


# ---------------------------------------------------------------- commands

def cmd_verify(args: argparse.Namespace) -> int:
    _, token, _ = _creds(args.project)
    res = _call("GET", f"{API}/user/tokens/verify", token)
    if res.get("success"):
        status = res.get("result", {}).get("status", "active")
        print(f"[OK] Cloudflare API Token 有效 (状态: {status}, {_mask(token)})")
        return 0
    print(f"[FAIL] Token 校验失败: {res.get('errors', [{'message': 'unknown'}])}", file=sys.stderr)
    return 1


def cmd_create(args: argparse.Namespace) -> int:
    account, token, _ = _creds(args.project)
    if "/" not in args.repo:
        print("[ERROR] --repo 需为 owner/name 格式, 如 lesu66/lesu-site", file=sys.stderr)
        return 1
    owner, repo = args.repo.split("/", 1)
    name = args.name or _project_name(args.project)

    body = {
        "name": name,
        "production_branch": "main",
        "build_config": {
            "build_command": "npm run build",
            "destination_dir": "dist",
            "root_dir": "",
        },
        "source": {
            "type": "github",
            "repo_name": repo,
            "repo_owner": owner,
            "production_branch": "main",
        },
    }
    res = _call("POST", f"{API}/accounts/{account}/pages/projects", token, body)
    if not res.get("success"):
        print(f"[FAIL] 创建 Pages 项目失败: {res.get('errors')}", file=sys.stderr)
        print("       提示: 首次使用需先在 Cloudflare 控制台授权 GitHub 一次"
              "(Workers & Pages → 连接 Git → 安装 GitHub App)。", file=sys.stderr)
        return 1
    # 把项目名存回凭据, 后续命令直接读取
    subprocess.run(
        [PY, str(CREDS), "set", "--project", args.project,
         "--key", "CLOUDFLARE_PROJECT", "--value", name],
        capture_output=True,
    )
    url = f"https://{name}.pages.dev"
    print(f"[OK] Pages 项目已创建: {name}")
    print(f"     临时地址: {url}")
    print(f"     已记录 CLOUDFLARE_PROJECT={name} 到凭据文件")
    return 0


def cmd_set_var(args: argparse.Namespace) -> int:
    account, token, name = _creds(args.project)
    name = name or _project_name(args.project)
    body = {
        "deployment_configs": {
            "production": {
                "env_vars": {
                    args.name: {"value": args.value, "type": "plain_text"},
                }
            }
        }
    }
    res = _call("PATCH", f"{API}/accounts/{account}/pages/projects/{name}", token, body)
    if not res.get("success"):
        print(f"[FAIL] 设置构建变量失败: {res.get('errors')}", file=sys.stderr)
        return 1
    print(f"[OK] 已设置构建变量 {args.name}={args.value} (项目 {name})")
    return 0


def cmd_trigger(args: argparse.Namespace) -> int:
    account, token, name = _creds(args.project)
    name = name or _project_name(args.project)
    res = _call("POST", f"{API}/accounts/{account}/pages/projects/{name}/deployments", token, {})
    if not res.get("success"):
        print(f"[FAIL] 触发部署失败: {res.get('errors')}", file=sys.stderr)
        return 1
    latest = (res.get("result") or {}).get("id", "?")
    print(f"[OK] 已触发新部署 (deployment {latest[:8] or 'new'})")
    print(f"     构建日志: https://dash.cloudflare.com/{account}/pages/view/{name}")
    return 0


def cmd_add_domain(args: argparse.Namespace) -> int:
    account, token, name = _creds(args.project)
    name = name or _project_name(args.project)
    res = _call("POST", f"{API}/accounts/{account}/pages/projects/{name}/domains",
                token, {"name": args.domain})
    if not res.get("success"):
        print(f"[FAIL] 绑定域名失败: {res.get('errors')}", file=sys.stderr)
        print("       若域名 DNS 不在 Cloudflare, 需到域名商后台手动加 CNAME "
              f"指向 {name}.pages.dev", file=sys.stderr)
        return 1
    print(f"[OK] 已提交域名绑定 {args.domain}")
    print(f"     若 DNS 已托管 Cloudflare: 通常 1 分钟内自动签发 SSL")
    print(f"     若 DNS 在别处: 到域名商加 CNAME  {args.domain} -> {name}.pages.dev")
    return 0


def cmd_list(args: argparse.Namespace) -> int:
    account, token, name = _creds(args.project)
    name = name or _project_name(args.project)
    res = _call("GET", f"{API}/accounts/{account}/pages/projects/{name}/deployments", token)
    if not res.get("success"):
        print(f"[FAIL] 获取部署列表失败: {res.get('errors')}", file=sys.stderr)
        return 1
    rows = res.get("result", [])
    print(f"项目 {name} 最近部署:")
    for d in rows[:10]:
        print(f"  {d.get('id', '?')[:8]:<10} {d.get('status', '?')}")
    return 0


def main() -> int:
    p = argparse.ArgumentParser(
        description="外贸建站技能 · Cloudflare Pages 自动部署",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    sub = p.add_subparsers(dest="cmd", required=True)

    v = sub.add_parser("verify-token", help="校验 Cloudflare Token 有效性")
    v.add_argument("--project", required=True)
    v.set_defaults(func=cmd_verify)

    c = sub.add_parser("create-pages-project", help="创建 GitHub 关联的 Pages 项目")
    c.add_argument("--project", required=True)
    c.add_argument("--repo", required=True, help="owner/name")
    c.add_argument("--name", help="Pages 项目名(默认取仓库短名)")
    c.set_defaults(func=cmd_create)

    s = sub.add_parser("set-build-var", help="设置生产构建环境变量")
    s.add_argument("--project", required=True)
    s.add_argument("--name", required=True, help="变量名, 如 NODE_VERSION")
    s.add_argument("--value", required=True)
    s.set_defaults(func=cmd_set_var)

    t = sub.add_parser("trigger-deploy", help="触发一次新部署")
    t.add_argument("--project", required=True)
    t.set_defaults(func=cmd_trigger)

    a = sub.add_parser("add-domain", help="绑定自定义域名")
    a.add_argument("--project", required=True)
    a.add_argument("--domain", required=True, help="如 www.example.com")
    a.set_defaults(func=cmd_add_domain)

    l = sub.add_parser("list-deployments", help="列出最近部署")
    l.add_argument("--project", required=True)
    l.set_defaults(func=cmd_list)

    args = p.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
