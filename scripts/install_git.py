"""Install a Claude Code skill from a git repository.

Usage:
    python install_git.py <repo-url> [--subpath PATH] [--name NAME]
                          [--scope user|project] [--ref REF] [--force]

Behaviour:
  1. Shallow-clone the repo into a temp dir (checkout --ref if given).
  2. Locate the skill's SKILL.md:
       --subpath          -> that subdirectory
       SKILL.md at root   -> whole repo is one skill
       otherwise          -> search skills/*/SKILL.md then */SKILL.md;
                             if several are found, list them and stop so the
                             user can re-run with --subpath.
  3. Validate the SKILL.md.
  4. Copy the skill dir into the target scope (default: user). Refuse to
     overwrite an existing skill unless --force.

Security: this script only clones and copies files. It never executes any
code from the repository. Installed skills may themselves contain scripts
that Claude could later run -- review them before trusting.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import common
import validate as validate_mod


def parse_args(argv: list[str]) -> dict:
    if not argv:
        raise SystemExit("usage: python install_git.py <repo-url> [--subpath P] "
                         "[--name N] [--scope user|project] [--ref REF] [--force]")
    args = {"url": argv[0], "subpath": None, "name": None,
            "scope": "user", "ref": None, "force": False}
    i = 1
    while i < len(argv):
        a = argv[i]
        if a == "--force":
            args["force"] = True
        elif a in ("--subpath", "--name", "--scope", "--ref"):
            i += 1
            if i >= len(argv):
                raise SystemExit(f"{a} requires a value")
            args[a[2:]] = argv[i]
        else:
            raise SystemExit(f"unknown argument: {a}")
        i += 1
    if args["scope"] not in ("user", "project"):
        raise SystemExit("--scope must be 'user' or 'project'")
    return args


def git_clone(url: str, ref: str | None, dest: Path) -> None:
    cmd = ["git", "clone", "--depth", "1"]
    if ref:
        cmd += ["--branch", ref]
    cmd += [url, str(dest)]
    print(f"$ {' '.join(cmd)}")
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        # retry without --branch in case ref is a commit sha
        if ref:
            print("  branch clone failed, retrying full clone + checkout...")
            shutil.rmtree(dest, ignore_errors=True)
            r2 = subprocess.run(["git", "clone", url, str(dest)],
                                capture_output=True, text=True)
            if r2.returncode != 0:
                raise SystemExit(f"git clone failed:\n{r2.stderr}")
            co = subprocess.run(["git", "-C", str(dest), "checkout", ref],
                                capture_output=True, text=True)
            if co.returncode != 0:
                raise SystemExit(f"git checkout {ref} failed:\n{co.stderr}")
        else:
            raise SystemExit(f"git clone failed:\n{res.stderr}")


def find_skill_dirs(root: Path) -> list[Path]:
    """Return candidate skill directories (those containing SKILL.md)."""
    candidates: list[Path] = []
    if (root / "SKILL.md").is_file():
        candidates.append(root)
    for pattern in ("skills/*/SKILL.md", "*/SKILL.md"):
        for md in root.glob(pattern):
            d = md.parent
            if d not in candidates:
                candidates.append(d)
    return candidates


def main(argv: list[str]) -> int:
    args = parse_args(argv)
    tmp = Path(tempfile.mkdtemp(prefix="skillmgr-"))
    try:
        git_clone(args["url"], args["ref"], tmp)

        if args["subpath"]:
            skill_dir = tmp / args["subpath"]
            if not common.skill_md_path(skill_dir).is_file():
                print(f"ERROR: no SKILL.md at subpath {args['subpath']!r}")
                return 1
        else:
            found = find_skill_dirs(tmp)
            if not found:
                print("ERROR: no SKILL.md found in repository.")
                return 1
            if len(found) > 1:
                print("Multiple skills found. Re-run with --subpath <PATH>:")
                for d in found:
                    rel = d.relative_to(tmp)
                    info = common.load_skill(d)
                    print(f"  --subpath {rel}    ({info['name']}: "
                          f"{info['description'][:50]})")
                return 2
            skill_dir = found[0]

        # validate before installing
        errors, warnings = validate_mod.validate(common.skill_md_path(skill_dir))
        for w in warnings:
            print(f"  WARN: {w}")
        if errors:
            for e in errors:
                print(f"  ERROR: {e}")
            print("Refusing to install an invalid skill.")
            return 1

        info = common.load_skill(skill_dir)
        target_name = args["name"] or info["name"]
        if not common.NAME_RE.match(target_name):
            print(f"ERROR: target name {target_name!r} is invalid "
                  "(use lowercase letters, digits, hyphens).")
            return 1

        dest_base = common.scope_dir(args["scope"])
        dest_base.mkdir(parents=True, exist_ok=True)
        dest = dest_base / target_name
        if dest.exists():
            if not args["force"]:
                print(f"ERROR: '{target_name}' already exists at {dest}. "
                      "Use --force to overwrite.")
                return 1
            shutil.rmtree(dest)

        # copy without the .git directory
        shutil.copytree(skill_dir, dest,
                        ignore=shutil.ignore_patterns(".git", ".git/*"))
        print(f"\nInstalled '{target_name}' -> {dest}")
        print("NOTE: installed skills may contain scripts that Claude can run. "
              "Review them before trusting this skill.")
        return 0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    raise SystemExit(main(sys.argv[1:]))
