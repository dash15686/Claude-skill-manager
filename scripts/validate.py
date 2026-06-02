"""Validate a SKILL.md file or skill directory.

Usage:
    python validate.py <path-to-SKILL.md | skill-dir | skill-name>

When given a bare name, it is resolved against the user skills dir first,
then the project skills dir.

Exit code 0 = passed (warnings allowed), 1 = fatal error(s).
"""

from __future__ import annotations

import sys
from pathlib import Path

import common


def resolve_target(arg: str) -> Path | None:
    p = Path(arg)
    if p.is_file() and p.name == "SKILL.md":
        return p
    if p.is_dir():
        return common.skill_md_path(p)
    # treat as a skill name
    for scope in ("user", "project"):
        cand = common.skill_md_path(common.scope_dir(scope) / arg)
        if cand.is_file():
            return cand
    if p.suffix == ".md" and p.exists():
        return p
    return None


def validate(md_path: Path) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    if not md_path.is_file():
        return [f"SKILL.md not found at {md_path}"], []

    text = common.read_text(md_path)
    fm_text, body = common.split_frontmatter(text)
    if fm_text is None:
        errors.append("missing frontmatter block (file must start with '---' ... '---')")
        return errors, warnings

    fm = common.parse_frontmatter(text) or {}

    name = fm.get("name")
    if not name:
        errors.append("frontmatter 'name' is required")
    else:
        name = str(name)
        if len(name) > common.MAX_NAME_LEN:
            errors.append(f"'name' too long: {len(name)} > {common.MAX_NAME_LEN}")
        if not common.NAME_RE.match(name):
            errors.append("'name' must match ^[a-z0-9-]+$ (lowercase, digits, hyphens)")

    desc = fm.get("description")
    if not desc or not str(desc).strip():
        errors.append("frontmatter 'description' is required and must be non-empty")
    elif len(str(desc)) > common.MAX_DESC_LEN:
        errors.append(f"'description' too long: {len(str(desc))} > {common.MAX_DESC_LEN}")

    body_lines = len(body.splitlines())
    if body_lines > common.MAX_BODY_LINES:
        warnings.append(
            f"body is {body_lines} lines (> {common.MAX_BODY_LINES} recommended); "
            "consider moving detail into references/"
        )

    tools = fm.get("allowed-tools") or fm.get("allowed_tools")
    if isinstance(tools, str):
        tools = [t.strip() for t in tools.split(",") if t.strip()]
    if isinstance(tools, list):
        for t in tools:
            if t and t not in common.KNOWN_TOOLS:
                warnings.append(f"allowed-tools entry '{t}' is not a known tool name")

    return errors, warnings


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print("usage: python validate.py <SKILL.md | skill-dir | skill-name>")
        return 2
    target = resolve_target(argv[0])
    if target is None:
        print(f"FAIL: could not resolve target {argv[0]!r}")
        return 1

    errors, warnings = validate(target)
    print(f"target: {target}")
    for w in warnings:
        print(f"  WARN: {w}")
    if errors:
        for e in errors:
            print(f"  ERROR: {e}")
        print("FAIL")
        return 1
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    raise SystemExit(main(sys.argv[1:]))
