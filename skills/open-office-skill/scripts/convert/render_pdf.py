#!/usr/bin/env python3
from __future__ import annotations

import sys as _sys
from pathlib import Path as _P
# 移除脚本自身目录与 cwd，避免遮蔽标准库模块（如 inspect）
_self_dir = str(_P(__file__).resolve().parent)
_sys.path = [p for p in _sys.path if p not in ("", _self_dir)]

import argparse
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common.runtime import require_command, run

p = argparse.ArgumentParser(description="Render PDF pages to PNG using Poppler.")
p.add_argument("input")
p.add_argument("--outdir", required=True)
p.add_argument("--dpi", type=int, default=144)
args = p.parse_args()
outdir = Path(args.outdir); outdir.mkdir(parents=True, exist_ok=True)
prefix = outdir / "page"
run([require_command("pdftoppm"), "-png", "-r", str(args.dpi), args.input, str(prefix)])
for f in sorted(outdir.glob("page-*.png")): print(f.resolve())
