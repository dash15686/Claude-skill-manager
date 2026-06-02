# skill-manager

> A full-lifecycle manager for Claude Code skills — download, uninstall, modify, and design skills, driven by natural language.
>
> 管理 Claude Code skills 全生命周期的工具——下载、卸载、修改、设计 skill，用自然语言驱动。

---

## English

### What it is

`skill-manager` is a **meta-skill**: a Claude Code skill that manages *other*
skills. You talk to Claude in plain language ("list my skills", "install the
skill at this git URL", "remove X", "help me design a new skill") and Claude
uses this skill to do it.

Deterministic file operations are handled by dependency-free Python scripts in
`scripts/`. Interaction and judgement are handled by Claude. The whole thing is
driven through natural language — there is no separate CLI to memorize.

### Features

- **List** installed skills across user (`~/.claude/skills/`) and project
  (`./.claude/skills/`) scopes.
- **Install from git** — clone any repo, auto-locate the `SKILL.md`, validate,
  and install. Multi-skill repos prompt you to pick a subpath.
- **Uninstall** — dry-run by default; only deletes after you confirm with
  `--yes`. Refuses to delete `skill-manager` itself.
- **Modify** — Claude reads and edits a skill's `SKILL.md`, then re-validates.
- **Design / create** — scaffold a new skill from a template, then validate.
- **Validate** — check `name` / `description` / frontmatter / body length /
  `allowed-tools` against the official spec.

### Install

This repo's root **is** the skill, so installing is just a clone into your
skills directory:

```bash
git clone https://github.com/dash15686/Claude-skill-manager.git \
  ~/.claude/skills/skill-manager
```

Once installed, skill-manager can install itself elsewhere or install other
skills. For example, from within Claude Code:

> "Install the skill from https://github.com/dash15686/Claude-skill-manager.git"

Requirements: **Python 3.8+** and **git** on PATH. No `pip install` needed.

### Layout

```
skill-manager/
├── SKILL.md                    # Operating manual Claude reads
├── README.md                   # This file
├── references/
│   ├── skill-spec.md           # SKILL.md format / validation / distribution rules
│   └── new-skill-template.md   # Scaffolding template for new skills
└── scripts/                    # Zero-dependency Python, invoked by Claude via Bash
    ├── common.py               # Path resolution + frontmatter parsing + discovery
    ├── list_skills.py          # List user/project skills
    ├── validate.py             # Validate a SKILL.md
    ├── install_git.py          # Clone → locate → validate → install
    └── remove_skill.py         # Uninstall (dry-run by default, needs --yes)
```

### Scripts reference

```bash
python scripts/list_skills.py [--scope user|project|all]
python scripts/validate.py    <SKILL.md | skill-dir | skill-name>
python scripts/install_git.py <repo-url> [--subpath P] [--name N] \
                              [--scope user|project] [--ref REF] [--force]
python scripts/remove_skill.py <name> [--scope user|project] [--yes] [--force]
```

### Safety

- **Uninstall** is dry-run by default and requires `--yes` to delete; it also
  protects `skill-manager` from deleting itself.
- **Install** only clones and copies files — it never executes code from the
  cloned repository. Installed skills may contain scripts that Claude can later
  run, so review them before trusting a skill.
- Never touches secrets in `~/.claude/settings.json`.

---

## 中文

### 这是什么

`skill-manager` 是一个 **meta-skill**：用来管理*其它* skill 的 Claude Code
skill。你用自然语言跟 Claude 说（"列出我的 skills"、"装一下这个 git 地址的
skill"、"卸载 X"、"帮我设计一个新 skill"），Claude 就用本 skill 来完成。

确定性的文件操作交给 `scripts/` 里**零依赖**的 Python 脚本；交互与判断交给
Claude。全程自然语言驱动，不需要记额外的命令行。

### 功能

- **列出** user（`~/.claude/skills/`）和 project（`./.claude/skills/`）两个
  作用域下已安装的 skills。
- **从 git 安装**——克隆任意仓库，自动定位 `SKILL.md`、校验、安装。仓库内含
  多个 skill 时会列出让你选 `--subpath`。
- **卸载**——默认 dry-run，只有加 `--yes` 确认后才真正删除；并保护
  `skill-manager` 自身不被误删。
- **修改**——Claude 读取并编辑某个 skill 的 `SKILL.md`，改完重新校验。
- **设计 / 新建**——按模板生成一个新 skill 脚手架，再校验。
- **校验**——按官方规范检查 `name` / `description` / frontmatter / 正文行数 /
  `allowed-tools`。

### 安装

本仓库的根目录**本身就是**这个 skill，所以安装就是克隆到 skills 目录：

```bash
git clone https://github.com/dash15686/Claude-skill-manager.git \
  ~/.claude/skills/skill-manager
```

装好后，skill-manager 就能用来安装其它 skill。在 Claude Code 里直接说：

> "帮我安装 https://github.com/dash15686/Claude-skill-manager.git 这个 skill"

环境要求：PATH 上有 **Python 3.8+** 和 **git**，无需 `pip install`。

### 目录结构

```
skill-manager/
├── SKILL.md                    # 给 Claude 看的操作手册
├── README.md                   # 本文件
├── references/
│   ├── skill-spec.md           # SKILL.md 格式 / 校验 / 分发规范
│   └── new-skill-template.md   # 新建 skill 的脚手架模板
└── scripts/                    # 零依赖 Python，由 Claude 通过 Bash 调用
    ├── common.py               # 路径解析 + frontmatter 解析 + skill 发现
    ├── list_skills.py          # 列出 user/project skills
    ├── validate.py             # 校验单个 SKILL.md
    ├── install_git.py          # 克隆 → 定位 → 校验 → 安装
    └── remove_skill.py         # 卸载（默认 dry-run，需 --yes）
```

### 脚本用法

```bash
python scripts/list_skills.py [--scope user|project|all]
python scripts/validate.py    <SKILL.md | skill 目录 | skill 名字>
python scripts/install_git.py <repo-url> [--subpath P] [--name N] \
                              [--scope user|project] [--ref REF] [--force]
python scripts/remove_skill.py <name> [--scope user|project] [--yes] [--force]
```

### 安全

- **卸载**默认 dry-run，必须加 `--yes` 才删除；并防止 `skill-manager` 删除自身。
- **安装**只克隆和复制文件，**绝不执行**被克隆仓库里的代码。安装进来的 skill
  可能自带会被 Claude 执行的脚本，信任前请先 review。
- 不触碰 `~/.claude/settings.json` 里的 token 等敏感信息。

---

## License

MIT
