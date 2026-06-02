---
name: skill-manager
description: Full-lifecycle manager for Claude Code skills / 管理 Claude Code skills 的全生命周期工具。Use when the user wants to list installed skills, download/install a skill from a git repo, uninstall a skill, modify an existing skill, or design/create a new skill. 当用户想要列出/查看已安装的 skills、从 git 仓库下载安装某个 skill、卸载/删除 skill、修改现有 skill，或设计/新建一个新的 skill 时使用本 skill。
allowed-tools:
  - Bash
  - Read
  - Write
  - Edit
  - Glob
  - AskUserQuestion
---

# skill-manager

管理 Claude Code skills 的下载、卸载、修改与设计。确定性的文件操作由
`scripts/` 下的 Python 脚本完成（零第三方依赖），交互与判断由你（Claude）完成。

Manage downloading, uninstalling, modifying, and designing Claude Code skills.
Deterministic file operations are done by the Python scripts in `scripts/`
(zero third-party dependencies); interaction and judgement are done by you (Claude).

## 脚本调用约定 / Calling the scripts

脚本位于**本 SKILL.md 同级的 `scripts/` 目录**。调用时使用该目录的绝对路径
（即加载本 skill 的目录），不要硬编码某台机器的路径。

The scripts live in the `scripts/` directory **next to this SKILL.md**. Invoke
them with the absolute path of that directory (the directory this skill was
loaded from); do not hardcode any one machine's path.

统一形式 / form: `python "<skill-dir>/scripts/<script>.py" <args>`。
所有脚本退出码 0 = 成功，非 0 = 失败或需用户介入。
All scripts exit 0 on success, non-zero on failure or when user input is needed.

## 作用域

- `user`（默认）：全局 `~/.claude/skills/`，所有项目可用。
- `project`：当前仓库 `./.claude/skills/`，随仓库共享。
不确定时问用户装到哪个作用域。

---

## 操作分流

### 列出 skills
调 `list_skills.py [--scope user|project|all]`，把表格结果转述给用户。
标 `!!` 的是缺少有效 frontmatter 的目录。

### 从 git 安装
1. 拿到 repo URL，调 `install_git.py <url> [--scope ...]`。
2. 若脚本返回退出码 2 并列出多个候选 skill，把候选给用户选，再带
   `--subpath <PATH>` 重跑。
3. 装完转述结果，并**提醒用户**：安装的 skill 可能含会被 Claude 执行的脚本，
   建议先 review 再信任。
可选参数：`--name`（重命名）、`--ref`（分支/标签/commit）、`--force`（覆盖已存在）。

### 卸载
1. 先**不带 `--yes`** 跑 `remove_skill.py <name> [--scope ...]`（dry-run），
   把将删除的内容展示给用户。
2. 用户确认后，加 `--yes` 重跑真正删除。
脚本默认保护 `skill-manager` 自身，不会误删。

### 修改现有 skill
1. 用 `list_skills.py` 或 Glob 定位目标 skill 目录。
2. Read 它的 `SKILL.md`，按用户要求 Edit frontmatter 或正文。
3. 改完跑 `validate.py <skill-dir>` 确认 PASS。

### 设计 / 新建 skill
1. Read `references/new-skill-template.md`，按其中清单向用户收集：用途、
   触发场景、名字、所需工具、是否要脚本/参考文档（用 AskUserQuestion）。
2. 用 Write 在目标作用域下创建 `<name>/SKILL.md`（及需要的 `scripts/`、
   `references/`），description 要写清**何时触发**。
3. 跑 `validate.py <skill-dir>` 确认 PASS，再告诉用户。

### 分发 skill
参照 `references/skill-spec.md` 的"分发方式"，向用户说明推到 git 仓库或
打包成插件 + marketplace 的做法。

---

## 校验
任何时候要检查一个 skill 是否合规：
`python "<本skill目录>/scripts/validate.py" <SKILL.md | skill-dir | skill-name>`
规则细节见 `references/skill-spec.md`。

## 安全
- 删除：默认 dry-run，必须用户确认后才加 `--yes`。
- git 安装：只 clone 不执行仓库代码；安装的 skill 视为"待 review 的代码"。
- 不要触碰 `~/.claude/settings.json` 里的 token 等敏感信息。
