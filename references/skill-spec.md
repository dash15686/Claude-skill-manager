# Claude Code Skill 格式规范（skill-manager 参考）

校验与设计 skill 时以本文件为权威依据。

## 什么是 skill

一个 skill 是一个目录，目录里必须有一个 `SKILL.md`。Claude 先只读取
frontmatter 的 `name` + `description` 判断是否相关，相关时才加载正文。

## 三个安装位置

| 位置 | 路径 | 作用域 |
|------|------|--------|
| 用户全局 | `~/.claude/skills/<name>/` | 所有项目可用（本机 = `C:\Users\24884\.claude\skills\`）|
| 项目级 | `<repo>/.claude/skills/<name>/` | 随仓库提交，团队共享 |
| 插件内置 | `<plugin>/skills/<name>/` | 随插件分发 |

## SKILL.md frontmatter

```yaml
---
name: my-skill            # 必填。≤64 字符，仅小写字母/数字/连字符: ^[a-z0-9-]+$
description: 一句话说明它做什么、何时触发  # 必填。≤1024 字符，非空
allowed-tools:            # 可选。限制此 skill 可用的工具
  - Bash
  - Read
---
# 正文（Markdown）
```

校验规则（validate.py 执行）：
- `name` 必填、≤64、匹配 `^[a-z0-9-]+$`。
- `description` 必填、非空、≤1024。description 是 Claude 判断"何时用"的唯一线索，要写清**触发场景**。
- 正文 >500 行只给 warning（建议把细节移到 `references/`）。
- `allowed-tools` 里出现未知工具名只给 warning。

## 推荐目录布局

```
my-skill/
├── SKILL.md            # 精简的"做什么/怎么做"，<500 行
├── references/         # 详细规范、长文档（按需加载）
│   └── spec.md
├── scripts/            # 确定性脚本，由 Claude 通过 Bash 调用
│   └── do_thing.py
└── assets/             # 模板、配置等静态资源
```

原则：**流程**放 SKILL.md，**上下文/长内容**放 references，**确定性操作**放 scripts。

## 分发方式

### 1) Git 仓库
把 skill 目录推到 git 仓库即可被 `install_git.py <repo-url>` 安装：
- 仓库根直接是一个 skill（根有 `SKILL.md`）；或
- 仓库下放多个 skill：`skills/<name>/SKILL.md`（安装时用 `--subpath skills/<name>`）。

### 2) 插件 + marketplace
做成插件可被 `/plugin` 安装：
```
my-plugin/
├── .claude-plugin/
│   ├── plugin.json          # name/version/description/author
│   └── marketplace.json     # 可选：把本仓库变成一个 marketplace
└── skills/<name>/SKILL.md
```
`marketplace.json` 示例：
```json
{
  "name": "my-marketplace",
  "owner": { "name": "you" },
  "plugins": [
    { "name": "my-plugin", "source": "./", "description": "..." }
  ]
}
```
用户侧：`/plugin marketplace add <url>` 然后 `/plugin install my-plugin@my-marketplace`。

官方参考：
- https://code.claude.com/docs/en/skills
- https://code.claude.com/docs/en/plugins
- https://code.claude.com/docs/en/plugin-marketplaces
- 官方 skill 仓库：https://github.com/anthropics/skills
