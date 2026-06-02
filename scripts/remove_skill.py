"""Uninstall (remove) a Claude Code skill.

Usage:
    python remove_skill.py <name> [--scope user|project] [--yes] [--force]

Default is a DRY RUN: it prints what would be deleted but removes nothing.
Pass --yes to actually delete. Removing 'skill-manager' itself is refused
unless --force is also given.
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

import common

SELF_NAME = "skill-manager"


def parse_args(argv: list[str]) -> dict:
    if not argv:
        raise SystemExit("usage: python remove_skill.py <name> "
                         "[--scope user|project] [--yes] [--force]")
    args = {"name": argv[0], "scope": "user", "yes": False, "force": False}
    i = 1
    while i < len(argv):
        a = argv[i]
        if a == "--yes":
            args["yes"] = True
        elif a == "--force":
            args["force"] = True
        elif a == "--scope":
            i += 1
            if i >= len(argv):
                raise SystemExit("--scope requires a value")
            args["scope"] = argv[i]
        else:
            raise SystemExit(f"unknown argument: {a}")
        i += 1
    if args["scope"] not in ("user", "project"):
        raise SystemExit("--scope must be 'user' or 'project'")
    return args


def main(argv: list[str]) -> int:
    args = parse_args(argv)
    target = common.scope_dir(args["scope"]) / args["name"]

    if not target.is_dir():
        print(f"ERROR: no skill '{args['name']}' in {args['scope']} scope "
              f"({target}).")
        return 1
    if not common.skill_md_path(target).is_file():
        print(f"ERROR: {target} has no SKILL.md; refusing to delete a "
              "non-skill directory.")
        return 1
    if args["name"] == SELF_NAME and not args["force"]:
        print("ERROR: refusing to remove skill-manager itself. "
              "Pass --force if you really mean it.")
        return 1

    files = [p for p in target.rglob("*") if p.is_file()]
    print(f"Target : {target}")
    print(f"Files  : {len(files)}")
    for p in files[:20]:
        print(f"  - {p.relative_to(target)}")
    if len(files) > 20:
        print(f"  ... and {len(files) - 20} more")

    if not args["yes"]:
        print("\nDRY RUN — nothing deleted. Re-run with --yes to remove.")
        return 0

    shutil.rmtree(target)
    print(f"\nRemoved '{args['name']}' from {args['scope']} scope.")
    return 0


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    raise SystemExit(main(sys.argv[1:]))
