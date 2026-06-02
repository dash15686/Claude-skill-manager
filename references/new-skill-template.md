# 新建 skill 脚手架模板

设计/新建 skill 时，先向用户收集以下信息，再套用下方模板生成。

## 设计前要收集的信息
1. **用途**：这个 skill 帮 Claude 做什么？
2. **触发场景**：用户说什么 / 出现什么情况时该用它？（直接写进 description）
3. **名字**：小写+连字符，如 `pdf-extractor`、`react-test-gen`。
4. **会用到的工具**：是否需要限制 `allowed-tools`？
5. **是否需要脚本/参考文档**：复杂确定性操作 → scripts/；长规范 → references/。

## SKILL.md 模板

```markdown
---
name: <lowercase-hyphen-name>
description: <一句话：做什么 + 何时触发。这是 Claude 判断是否加载的唯一依据，写具体>
allowed-tools:
  - Read
  - Bash
---

# <Skill 标题>

## 何时使用
- <触发条件 1>
- <触发条件 2>

## 怎么做
1. <步骤>
2. <步骤，需要确定性操作时调用 scripts/xxx.py>

## 注意
- <边界 / 安全 / 易错点>
```

## 最小目录
```
<name>/
└── SKILL.md
```

## 带脚本的目录
```
<name>/
├── SKILL.md
├── scripts/
│   └── <action>.py     # 通过 `python scripts/<action>.py` 调用
└── references/
    └── <topic>.md      # 需要时再 Read
```

## 生成后务必
用 `python scripts/validate.py <new-skill-dir>` 校验，确认 PASS。
