#!/usr/bin/env python3
from __future__ import annotations

import sys as _sys
from pathlib import Path as _P
_self_dir = str(_P(__file__).resolve().parent)
_sys.path = [p for p in _sys.path if p not in ("", _self_dir)]

import argparse, json, subprocess, sys, tempfile, shutil
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common.render_cache import render_pdf_cached  # noqa: E402
from common.runtime import libreoffice_profile_arg, require_command  # noqa: E402


def _convert_to_pdf(src: Path, outdir: Path) -> Path:
    if src.suffix.lower() == ".pdf": return src
    outdir.mkdir(parents=True, exist_ok=True)
    profile = Path(tempfile.mkdtemp(prefix="render-review-lo-profile-"))
    try:
        subprocess.run([require_command("soffice"), libreoffice_profile_arg(profile), "--headless", "--convert-to", "pdf",
                        "--outdir", str(outdir), str(src)], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        pdf = outdir / f"{src.stem}.pdf"
        if not pdf.exists(): raise RuntimeError("LibreOffice did not produce a PDF")
        return pdf
    finally:
        shutil.rmtree(profile, ignore_errors=True)


def main() -> int:
    p=argparse.ArgumentParser(description="Render an Office/PDF artifact to reusable PNG pages for visual review.")
    p.add_argument("input"); p.add_argument("outdir"); p.add_argument("--dpi",type=int,default=144); p.add_argument("--json",action="store_true")
    a=p.parse_args(); src=Path(a.input).resolve(); out=Path(a.outdir).resolve(); out.mkdir(parents=True,exist_ok=True)
    pdf_dir = out / "_pdf"
    pdf = _convert_to_pdf(src, pdf_dir)
    result = render_pdf_cached(pdf, out, a.dpi)
    if a.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        for page in result["pages"]: print(page)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
