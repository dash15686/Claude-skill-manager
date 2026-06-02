"""List installed Claude Code skills (user + project scopes).

Usage:
    python list_skills.py [--scope user|project|all]   (default: all)
"""

from __future__ import annotations

import sys
from pathlib import Path

import common


def _truncate(text: str, width: int) -> str:
    text = text.replace("\n", " ").strip()
    return text if len(text) <= width else text[: width - 1] + "…"


def main(argv: list[str]) -> int:
    scope = "all"
    if argv:
        if argv[0] == "--scope" and len(argv) > 1:
            scope = argv[1]
        elif argv[0] in ("user", "project", "all"):
            scope = argv[0]

    scopes = ["user", "project"] if scope == "all" else [scope]
    rows: list[dict] = []
    for sc in scopes:
        rows.extend(common.discover_skills(sc))

    if not rows:
        print("No skills found.")
        for sc in scopes:
            print(f"  searched: {common.scope_dir(sc)}")
        return 0

    name_w = max(4, min(28, max(len(r["name"]) for r in rows)))
    print(f"{'SCOPE':<7} {'OK':<3} {'NAME':<{name_w}} DESCRIPTION")
    print("-" * (7 + 1 + 3 + 1 + name_w + 1 + 40))
    for r in rows:
        ok = "ok" if r["valid"] else "!!"
        print(
            f"{r['scope']:<7} {ok:<3} {_truncate(r['name'], name_w):<{name_w}} "
            f"{_truncate(r['description'], 60)}"
        )
    print()
    for sc in scopes:
        print(f"  {sc:<7} dir: {common.scope_dir(sc)}")
    return 0


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    raise SystemExit(main(sys.argv[1:]))
