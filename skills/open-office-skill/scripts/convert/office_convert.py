#!/usr/bin/env python3
from __future__ import annotations

import sys as _sys
from pathlib import Path as _P
_self_dir = str(_P(__file__).resolve().parent)
_sys.path = [p for p in _sys.path if p not in ("", _self_dir)]

import argparse
import json
import shutil
import sys
import tempfile
import time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common.runtime import libreoffice_profile_arg, require_command, run


def _target_extension(fmt: str) -> str:
    return fmt.split(":", 1)[0].strip().lower()


def _resolve_destination(source: Path, outdir: Path, fmt: str, conflict: str) -> Path:
    dest = outdir / f"{source.stem}.{_target_extension(fmt)}"
    if not dest.exists() or conflict == "overwrite":
        return dest
    if conflict == "error":
        raise FileExistsError(f"output already exists: {dest}; choose --on-conflict suffix-source or overwrite")
    if conflict == "suffix-source":
        suffix = source.suffix.lower().lstrip(".") or "source"
        candidate = outdir / f"{source.stem}-{suffix}.{_target_extension(fmt)}"
        n = 2
        while candidate.exists():
            candidate = outdir / f"{source.stem}-{suffix}-{n}.{_target_extension(fmt)}"
            n += 1
        return candidate
    raise ValueError(f"unknown conflict policy: {conflict}")


def main():
    p = argparse.ArgumentParser(description="Convert Office files with LibreOffice headless and explicit collision handling.")
    p.add_argument("input")
    p.add_argument("--to", required=True, help="LibreOffice output format, e.g. pdf, docx, xlsx, pptx")
    p.add_argument("--outdir", default=".")
    p.add_argument("--on-conflict", choices=["suffix-source", "error", "overwrite"], default="suffix-source",
                   help="default suffix-source prevents silent overwrite, e.g. report.docx -> report-docx.pdf")
    args = p.parse_args()

    source = Path(args.input).resolve()
    outdir = Path(args.outdir).resolve(); outdir.mkdir(parents=True, exist_ok=True)
    final_dest = _resolve_destination(source, outdir, args.to, args.on_conflict)

    workdir = Path(tempfile.mkdtemp(prefix="office-convert-"))
    profile = Path(tempfile.mkdtemp(prefix="lo-profile-"))
    try:
        env = {"SAL_USE_VCLPLUGIN": "svp"}
        cmd = [require_command("soffice"), libreoffice_profile_arg(profile), "--headless", "--convert-to", args.to, "--outdir", str(workdir), str(source)]
        result = run(cmd, env=env)
        generated = workdir / f"{source.stem}.{_target_extension(args.to)}"
        if not generated.exists():
            # Windows 的 soffice.exe 是 GUI 包装，headless 下可能在写文件前就返回，
            # 因此轮询等待输出落盘（最多 30s），而不是立刻判定失败。
            deadline = time.monotonic() + 30
            while time.monotonic() < deadline and not generated.exists():
                candidates = list(workdir.glob(f"{source.stem}.*"))
                if len(candidates) == 1:
                    generated = candidates[0]
                    break
                time.sleep(0.25)
        if not generated.exists():
            candidates = list(workdir.glob(f"{source.stem}.*"))
            if len(candidates) == 1:
                generated = candidates[0]
            else:
                raise RuntimeError(f"LibreOffice did not produce expected output for {source}; stdout={result.stdout!r}")
        if final_dest.exists() and args.on_conflict == "overwrite":
            final_dest.unlink()
        shutil.move(str(generated), str(final_dest))
        print(json.dumps({"input": str(source), "output": str(final_dest), "format": args.to, "conflict_policy": args.on_conflict}, ensure_ascii=False))
    finally:
        shutil.rmtree(workdir, ignore_errors=True)
        shutil.rmtree(profile, ignore_errors=True)


if __name__ == "__main__":
    main()
