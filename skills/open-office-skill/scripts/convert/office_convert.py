#!/usr/bin/env python3
from __future__ import annotations

import sys as _sys
from pathlib import Path as _P
# 移除脚本自身目录与 cwd，避免遮蔽标准库模块（如 inspect）
_self_dir = str(_P(__file__).resolve().parent)
_sys.path = [p for p in _sys.path if p not in ("", _self_dir)]

import argparse, os
from pathlib import Path
import sys, tempfile
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common.runtime import require_command, run

p = argparse.ArgumentParser(description="Convert Office files with LibreOffice headless.")
p.add_argument("input")
p.add_argument("--to", required=True, help="LibreOffice output format, e.g. pdf, docx, xlsx, pptx")
p.add_argument("--outdir", default=".")
args = p.parse_args()
outdir = Path(args.outdir).resolve(); outdir.mkdir(parents=True, exist_ok=True)
profile = Path(tempfile.mkdtemp(prefix="lo-profile-"))
env = {"SAL_USE_VCLPLUGIN": "svp"}
cmd = [require_command("soffice"), f"-env:UserInstallation=file://{profile}", "--headless", "--convert-to", args.to, "--outdir", str(outdir), str(Path(args.input).resolve())]
result = run(cmd, env=env)
print(result.stdout.strip())
