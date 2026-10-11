#!/usr/bin/env python3
"""Package one or all folders under repository ./skills into ZIP archives."""

from __future__ import annotations

import argparse
import os
import sys
import zipfile
from pathlib import Path


def repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def skill_dirs(skills_root: Path) -> list[Path]:
    if not skills_root.is_dir():
        raise FileNotFoundError(f"skills directory not found: {skills_root}")
    return sorted(
        p for p in skills_root.iterdir()
        if p.is_dir() and not p.name.startswith(".")
    )


def should_skip(path: Path) -> bool:
    parts = set(path.parts)
    return bool(parts & {"__pycache__", ".pytest_cache", ".git"}) or path.name == ".DS_Store" or path.suffix == ".pyc"


def package_skill(skill_dir: Path, output_dir: Path, force: bool) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    target = output_dir / f"{skill_dir.name}.zip"
    if target.exists() and not force:
        raise FileExistsError(f"output already exists: {target} (use --force to overwrite)")

    tmp_target = target.with_suffix(".zip.tmp")
    if tmp_target.exists():
        tmp_target.unlink()

    try:
        with zipfile.ZipFile(tmp_target, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
            for path in sorted(skill_dir.rglob("*")):
                rel_inside_skill = path.relative_to(skill_dir)
                if should_skip(rel_inside_skill):
                    continue
                arcname = Path(skill_dir.name) / rel_inside_skill
                if path.is_dir():
                    # Preserve empty directories when present (fixed timestamp => reproducible zip).
                    try:
                        next(path.iterdir())
                    except StopIteration:
                        zi = zipfile.ZipInfo(str(arcname).rstrip("/") + "/", date_time=(1980, 1, 1, 0, 0, 0))
                        zf.writestr(zi, "")
                elif path.is_file():
                    zf.write(path, arcname)
        os.replace(tmp_target, target)
    except Exception:
        if tmp_target.exists():
            tmp_target.unlink()
        raise
    return target


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Package folders under ./skills into individual ZIP archives."
    )
    parser.add_argument(
        "skills",
        nargs="*",
        help="Skill folder names to package. Default: package every folder under ./skills.",
    )
    parser.add_argument(
        "--output-dir",
        default=None,
        help="ZIP output directory. Default: ./skills (i.e. skills/<name>.zip).",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite an existing ZIP with the same name.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    root = repo_root()
    skills_root = root / "skills"
    output_dir = Path(args.output_dir).expanduser().resolve() if args.output_dir else skills_root

    available = {p.name: p for p in skill_dirs(skills_root)}
    names = args.skills or list(available)
    if not names:
        print("No Skill folders found under ./skills", file=sys.stderr)
        return 2

    missing = [name for name in names if name not in available]
    if missing:
        print(f"Unknown Skill folder(s): {', '.join(missing)}", file=sys.stderr)
        print(f"Available: {', '.join(available) or '(none)'}", file=sys.stderr)
        return 2

    try:
        outputs = [package_skill(available[name], output_dir, args.force) for name in names]
    except (OSError, FileNotFoundError) as exc:
        print(f"Packaging failed: {exc}", file=sys.stderr)
        return 1

    for path in outputs:
        size_mb = path.stat().st_size / (1024 * 1024)
        print(f"[OK] {path} ({size_mb:.2f} MB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
