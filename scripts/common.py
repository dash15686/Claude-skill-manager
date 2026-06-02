"""Shared helpers for skill-manager scripts.

Zero third-party dependencies. PyYAML is used if available, otherwise a
minimal built-in frontmatter parser handles the limited subset that
SKILL.md files use (scalars and simple lists).
"""

from __future__ import annotations

import io
import re
import sys
from pathlib import Path

# Force UTF-8 stdout/stderr so Chinese text and box-drawing chars survive on
# Windows consoles that default to GBK.
for _stream_name in ("stdout", "stderr"):
    _stream = getattr(sys, _stream_name)
    try:
        _stream.reconfigure(encoding="utf-8")  # py3.7+
    except Exception:
        pass


NAME_RE = re.compile(r"^[a-z0-9-]+$")
MAX_NAME_LEN = 64
MAX_DESC_LEN = 1024
MAX_BODY_LINES = 500

# Known Claude Code tool names, used only for soft validation warnings.
KNOWN_TOOLS = {
    "Bash", "Read", "Write", "Edit", "Glob", "Grep", "WebFetch", "WebSearch",
    "Agent", "Task", "NotebookEdit", "TodoWrite", "AskUserQuestion",
}


def user_skills_dir() -> Path:
    return Path.home() / ".claude" / "skills"


def project_skills_dir() -> Path:
    return Path.cwd() / ".claude" / "skills"


def scope_dir(scope: str) -> Path:
    if scope == "user":
        return user_skills_dir()
    if scope == "project":
        return project_skills_dir()
    raise ValueError(f"unknown scope: {scope!r} (use 'user' or 'project')")


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def split_frontmatter(text: str):
    """Return (frontmatter_text, body_text). frontmatter_text is None when the
    file does not start with a '---' fenced block."""
    # Normalise newlines; tolerate a leading BOM.
    if text.startswith("﻿"):
        text = text[1:]
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, text
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            fm = "\n".join(lines[1:idx])
            body = "\n".join(lines[idx + 1:])
            return fm, body
    return None, text  # unterminated fence -> treat as no frontmatter


def _minimal_yaml(fm_text: str) -> dict:
    """Parse the limited YAML subset used by SKILL.md frontmatter.

    Supports:
      key: value
      key:
        - item
        - item
      key: [a, b]
    """
    data: dict = {}
    current_key = None
    for raw in fm_text.splitlines():
        line = raw.rstrip()
        if not line.strip() or line.strip().startswith("#"):
            continue
        # list item belonging to the previous key
        stripped = line.strip()
        if stripped.startswith("- ") and current_key is not None and line[:1] in (" ", "\t"):
            item = stripped[2:].strip().strip("'\"")
            if not isinstance(data.get(current_key), list):
                data[current_key] = []
            data[current_key].append(item)
            continue
        m = re.match(r"^([A-Za-z0-9_.-]+)\s*:\s*(.*)$", line)
        if not m:
            continue
        key, value = m.group(1), m.group(2).strip()
        current_key = key
        if value == "":
            data[key] = ""  # may become a list via following '- ' items
        elif value.startswith("[") and value.endswith("]"):
            inner = value[1:-1].strip()
            data[key] = [v.strip().strip("'\"") for v in inner.split(",") if v.strip()] if inner else []
        else:
            data[key] = value.strip("'\"")
    return data


def parse_frontmatter(text: str) -> dict | None:
    """Return frontmatter as a dict, or None if there is no frontmatter block."""
    fm_text, _ = split_frontmatter(text)
    if fm_text is None:
        return None
    try:
        import yaml  # type: ignore
        loaded = yaml.safe_load(fm_text)
        return loaded if isinstance(loaded, dict) else {}
    except Exception:
        return _minimal_yaml(fm_text)


def skill_md_path(skill_dir: Path) -> Path:
    return skill_dir / "SKILL.md"


def load_skill(skill_dir: Path) -> dict:
    """Inspect a skill directory. Returns metadata dict; 'valid' False if the
    directory has no parseable SKILL.md with a name."""
    md = skill_md_path(skill_dir)
    info = {
        "name": skill_dir.name,
        "path": str(skill_dir),
        "description": "",
        "valid": False,
    }
    if not md.is_file():
        info["description"] = "(no SKILL.md)"
        return info
    try:
        fm = parse_frontmatter(read_text(md)) or {}
    except Exception as exc:  # unreadable file
        info["description"] = f"(unreadable: {exc})"
        return info
    info["name"] = str(fm.get("name") or skill_dir.name)
    info["description"] = str(fm.get("description") or "(no description)")
    info["valid"] = bool(fm.get("name") and fm.get("description"))
    return info


def discover_skills(scope: str) -> list[dict]:
    base = scope_dir(scope)
    if not base.is_dir():
        return []
    out = []
    for child in sorted(base.iterdir()):
        if child.is_dir() and not child.name.startswith("."):
            info = load_skill(child)
            info["scope"] = scope
            out.append(info)
    return out
