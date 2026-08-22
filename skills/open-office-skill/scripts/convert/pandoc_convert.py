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

p = argparse.ArgumentParser(description="Convert documents with Pandoc.")
p.add_argument("input")
p.add_argument("output")
p.add_argument("--from-format")
p.add_argument("--to-format")
p.add_argument("--standalone", action="store_true")
args = p.parse_args()
cmd = [require_command("pandoc"), args.input, "-o", args.output]
if args.from_format: cmd += ["-f", args.from_format]
if args.to_format: cmd += ["-t", args.to_format]
if args.standalone: cmd.append("--standalone")
run(cmd)
print(Path(args.output).resolve())
