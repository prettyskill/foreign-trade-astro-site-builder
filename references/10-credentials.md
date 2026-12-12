# 凭据安全管理与销毁机制

## 存储策略（用户已确认）

凭据**写入本机长期配置文件，跨项目复用**，但受以下四条硬约束保护：

1. **绝不入库**：任何形式的凭据都不写入项目仓库、不写入交付文档、不写入 `.git/config`
2. **绝不回显**：对话中一律脱敏为 `ghp_****…abcd`（首4后4），完整值永不打印
3. **绝不外发**：文件带醒目警告标头，明确禁止转发、上传网盘、发给他人
4. **交付即询问**：项目验收后主动询问客户是否销毁

## 存储位置

```
~/.ftsb-credentials/
├── README-SECURITY.txt        # 安全警告说明
└── credentials.json           # 凭据主文件（600 权限）
```

**选择用户级目录而非项目目录的理由**：项目目录随时可能被 `git init` 或整体压缩发送，用户级目录物理上不在任何仓库内，风险最低。

### 文件格式

```json
{
  "_warning": "此文件包含可操作你 GitHub 仓库与服务器的敏感凭据。禁止转发、禁止上传网盘、禁止放入任何代码仓库。",
  "_updated": "2026-07-31T14:22:00+08:00",
  "projects": {
    "lesu": {
      "created": "2026-07-31T11:40:00+08:00",
      "arch": "astro",
      "plan": "A",
      "GITHUB_USER": "lesu-tech",
      "GITHUB_PAT": "ghp_xxxxxxxxxxxx",
      "GITHUB_REPO": "lesu-site",
      "DOMAIN": "lesusupplies.com"
    }
  }
}
```

## 脚本操作

```bash
PY=python
S=<技能目录>

# 写入（值通过 stdin 传入，不进命令行历史）
echo "ghp_realtoken" | $PY $S/scripts/creds.py set --project lesu --key GITHUB_PAT --stdin

# 或直接传参（便捷但会留在 shell 历史，仅用于非关键字段）
$PY $S/scripts/creds.py set --project lesu --key GITHUB_USER --value lesu-tech

# 查看（全部脱敏）
$PY $S/scripts/creds.py get --project lesu

# 校验必填项是否齐备（按方案 A/B/C/D 检查不同字段）
$PY $S/scripts/creds.py check --project lesu --plan A

# 列出所有项目
$PY $S/scripts/creds.py list

# 销毁单个项目凭据
$PY $S/scripts/creds.py purge --project lesu --confirm

# 销毁全部（需二次确认）
$PY $S/scripts/creds.py purge --all --confirm
```

## 各方案必填字段表

| 方案 | 必填字段 |
|-----|---------|
| 全部 | `GITHUB_USER`、`GITHUB_PAT`、`GITHUB_REPO`、`BRAND_FULL`、`BRAND_SHORT`、`PRIMARY_KEYWORD` |
| A | `CLOUDFLARE_ACCOUNT_ID`、`CLOUDFLARE_API_TOKEN`（默认预收集，实现全程自动部署） |
| B | 无额外（Vercel 仍需客户网页端一次性授权 GitHub） |
| C | `CLOUDFLARE_ACCOUNT_ID`、`CLOUDFLARE_API_TOKEN`、`SUPABASE_URL`、`SUPABASE_ANON_KEY` |
| D | `SERVER_HOST`、`SERVER_PORT`、`SERVER_USER`、`SERVER_AUTH`、`DB_NAME`、`DB_USER`、`DB_PASSWORD` |

`DOMAIN` 为软必填：缺失时允许用平台临时域名上线，但要记入待办。

## 敏感度分级

| 级别 | 字段 | 处理 |
|-----|------|------|
| 🔴 极高 | GitHub PAT、Cloudflare API Token、SSH 私钥/密码、数据库密码、Supabase `service_role` | 只存凭据文件，永不回显完整值，永不入库，永不写文档 |
| 🟡 中 | 服务器 IP、数据库名、用户名、Cloudflare Account ID | 存凭据文件，文档中可写但建议脱敏 |
| 🟢 公开 | Supabase `anon key`、Web3Forms `access_key`、GA4 衡量 ID、域名、GitHub 用户名 | 可入库、可写文档（这些设计上就是公开的） |

**Cloudflare Token 写入示例**（经 stdin，不进命令行历史）：
```bash
echo "<cf_token>" | $PY $S/scripts/creds.py set --project <项目> --key CLOUDFLARE_API_TOKEN --stdin
$PY $S/scripts/creds.py set --project <项目> --key CLOUDFLARE_ACCOUNT_ID --value <账户ID>
```

**特别提醒**：Supabase 的 `anon key` 公开是安全的**前提是 RLS 已正确配置**。若未开 RLS，anon key 泄露 = 全表数据泄露。建表 SQL 见 `07-deploy-github.md`。

## 对话中的脱敏规则

任何时候提到凭据，格式固定为：

```
✅ GITHUB_PAT 已保存（ghp_****…3f2a）
✅ SUPABASE_ANON_KEY 已保存（eyJh****…kX9Q）
```

绝对禁止：
- 在回复中完整打印 PAT
- 把 PAT 拼进可见的 shell 命令（用 `--stdin` 或让脚本从凭据文件读）
- 把 PAT 写进任何被 present_files 呈现的文件

## 每次推送前的自动防线

`gh_api.py` 的 `push-dir` 命令内置三道检查，任一失败即中止推送：

1. 目标目录必须存在 `.gitignore` 且包含 `.env.local`
2. 全目录正则扫描 `ghp_`、`github_pat_`、`sk-`、`service_role`、`BEGIN PRIVATE KEY`
3. 若命中，打印命中的文件与行号，**拒绝推送**，要求人工清理

用 git 命令行推送时，必须手动跑一遍扫描（命令见 `07-deploy-github.md`）。

## 阶段 10 · 交付后的处置询问

项目验收完成后，**主动**发出以下询问（不要等客户问）：

```
项目已完整交付 ✅

关于本次使用的敏感凭据，请选择处置方式：

【选项 1 · 保留复用】（默认）
凭据保存在：~/.ftsb-credentials/credentials.json
下个外贸站项目可直接复用，免去重新创建 PAT 的麻烦。

⚠️ 安全须知（请务必知悉）：
   · 该文件包含可以直接操作你 GitHub 仓库的令牌
   · 禁止转发给他人、禁止上传网盘或群聊、禁止放入任何代码仓库
   · 建议对该文件夹开启 Windows 加密（右键 → 属性 → 高级 → 加密内容）
   · 建议给 PAT 设置 90 天有效期，到期自动失效
   · 如发现电脑被他人使用过，请立即到 GitHub 后台吊销该 PAT

【选项 2 · 立即销毁】
回复「清除本项目所有记忆与敏感密钥」，我会：
   · 物理删除本项目在凭据文件中的全部记录
   · 清空本项目相关的会话记忆与敏感资料
   · 站点代码、线上网站、交付文档完全不受影响

需要销毁吗？还是保留复用？
```

## 销毁指令的执行动作

客户触发 `清除本项目所有记忆与敏感密钥` 时，按顺序执行并逐项报告：

1. `creds.py purge --project <项目名> --confirm` → 删除凭据条目
2. 删除项目工作目录下的 `.env.local`、`.env`（若存在）
3. 检查并清理项目记忆文件中的敏感内容（`.hermes/memory/` 下含凭据的行）
4. 向客户输出销毁回执：

```
🔒 销毁完成

已删除：
  · 凭据记录 lesu（GITHUB_PAT、GITHUB_USER、GITHUB_REPO）
  · 项目目录 .env.local
  · 会话记忆中的相关敏感条目

未受影响（完全保留）：
  · GitHub 仓库与全部代码
  · 线上网站与域名
  · 交付文档 docs/PROJECT-HANDOVER.md
  · 处理好的图片素材库

建议补充操作：
  到 GitHub → Settings → Developer settings → Personal access tokens
  找到本项目使用的令牌，点 Delete 彻底吊销（本地删除不等于令牌失效）
```

最后一条提醒很重要 —— **本地删除文件不会让 PAT 失效**，必须去 GitHub 后台吊销才是真正安全。
