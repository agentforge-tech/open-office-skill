#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

_self_dir = str(Path(__file__).resolve().parent)
sys.path = [p for p in sys.path if p not in ("", _self_dir)]
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common.render_cache import render_pdf_cached  # noqa: E402
from common.runtime import RUNTIME_PYTHON, libreoffice_profile_arg, require_command  # noqa: F401,E402
from pypdf import PdfReader  # noqa: E402

import importlib.util


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


def _convert_to_pdf(source: Path, outdir: Path) -> Path:
    if source.suffix.lower() == ".pdf":
        return source
    soffice = require_command("soffice")
    profile = Path(tempfile.mkdtemp(prefix="verify-lo-profile-"))
    try:
        subprocess.run([
            soffice, libreoffice_profile_arg(profile), "--headless", "--convert-to", "pdf",
            "--outdir", str(outdir), str(source)
        ], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        pdf = outdir / f"{source.stem}.pdf"
        if not pdf.exists():
            raise RuntimeError(f"conversion did not produce {pdf}")
        return pdf
    finally:
        shutil.rmtree(profile, ignore_errors=True)


def _pdf_checks(pdf: Path, expect_text: str | None, no_blank: bool, min_chars: int | None):
    reader = PdfReader(str(pdf))
    texts = [(p.extract_text() or "") for p in reader.pages]
    issues = []
    if no_blank:
        issues += [{"type": "blank_page", "page": i + 1} for i, text in enumerate(texts) if not text.strip()]
    if min_chars is not None:
        issues += [{"type": "low_text", "page": i + 1, "chars": len(text.strip())} for i, text in enumerate(texts) if len(text.strip()) < min_chars]
    if expect_text:
        full = "\n".join(texts)
        for keyword in [k.strip() for k in expect_text.split(",") if k.strip()]:
            if keyword not in full:
                issues.append({"type": "missing_text", "keyword": keyword})
    return {"ok": not issues, "pages": len(texts), "issues": issues}


def run_verify(source: Path, args) -> dict:
    persistent = bool(getattr(args, "artifacts_dir", None))
    work = Path(args.artifacts_dir).resolve() if persistent else Path(tempfile.mkdtemp(prefix="office-verify-"))
    work.mkdir(parents=True, exist_ok=True)
    try:
        pdf = _convert_to_pdf(source, work)
        pdf_result = _pdf_checks(pdf, args.expect_text, args.no_blank, args.min_chars)

        pages_dir = work / "rendered"
        render_cache = render_pdf_cached(pdf, pages_dir, args.dpi)
        render_mod = _load_module("oo_render_audit", Path(__file__).with_name("render_audit.py"))
        # Audit the cached pages directly so verification never performs a second render.
        render_result = render_mod.run_audit(str(pages_dir), args.max_bottom, args.max_right, args.min_top, args.min_left,
                                             args.tolerance, args.dpi, args.background)
        structural = None
        if source.suffix.lower() == ".pptx":
            pptx_audit = _load_module("oo_pptx_audit", Path(__file__).resolve().parents[1] / "pptx" / "audit.py")
            structural = pptx_audit.audit_presentation(str(source), args.overlap_ratio, args.safe_margin_ratio)
        ok = pdf_result["ok"] and render_result["ok"] and (structural is None or structural["ok"])
        result = {
            "ok": ok, "input": str(source.resolve()), "pdf": pdf_result, "render": render_result,
            "render_cache": render_cache, "structural": structural,
            "artifacts_dir": str(work) if persistent else None,
        }
        if persistent:
            (work / "verify-result.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        return result
    finally:
        if not persistent:
            shutil.rmtree(work, ignore_errors=True)


def main():
    p = argparse.ArgumentParser(description="Generic delivery verification for DOCX/PPTX/PDF: convert, text checks, cached render-boundary audit and PPTX structural audit.")
    p.add_argument("input")
    p.add_argument("--expect-text", default=None)
    p.add_argument("--no-blank", action="store_true")
    p.add_argument("--min-chars", type=int, default=None)
    p.add_argument("--max-bottom", type=float, default=.95)
    p.add_argument("--max-right", type=float, default=.98)
    p.add_argument("--min-top", type=float, default=.01)
    p.add_argument("--min-left", type=float, default=.01)
    p.add_argument("--tolerance", type=int, default=10)
    p.add_argument("--dpi", type=int, default=90)
    p.add_argument("--background", default="auto", help="render audit background: auto, white or #RRGGBB")
    p.add_argument("--overlap-ratio", type=float, default=.65)
    p.add_argument("--safe-margin-ratio", type=float, default=0.0)
    p.add_argument("--artifacts-dir", default=None, help="persist converted PDF/rendered pages/result so repeated verification can reuse the render")
    args = p.parse_args()
    source = Path(args.input)
    result = run_verify(source, args)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
