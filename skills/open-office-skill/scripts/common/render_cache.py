#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
from pathlib import Path

from common.runtime import require_command

MANIFEST = ".render-manifest.json"


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def render_pdf_cached(pdf: str | Path, outdir: str | Path, dpi: int = 90) -> dict:
    """Render a PDF once and reuse pages when source hash + DPI are unchanged."""
    pdf = Path(pdf).resolve(); outdir = Path(outdir).resolve(); outdir.mkdir(parents=True, exist_ok=True)
    source_hash = _sha256(pdf)
    manifest_path = outdir / MANIFEST
    expected = {"source": str(pdf), "sha256": source_hash, "dpi": int(dpi)}
    if manifest_path.exists():
        try:
            old = json.loads(manifest_path.read_text(encoding="utf-8"))
            pages = [outdir / p for p in old.get("pages", [])]
            if all(old.get(k) == v for k, v in expected.items()) and pages and all(p.exists() for p in pages):
                return {**expected, "reused": True, "pages": [str(p) for p in pages], "manifest": str(manifest_path)}
        except Exception:
            pass
    for p in outdir.glob("page-*.png"):
        p.unlink()
    prefix = outdir / "page"
    subprocess.run([require_command("pdftoppm"), "-png", "-r", str(int(dpi)), str(pdf), str(prefix)], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    pages = sorted(outdir.glob("page-*.png"))
    data = {**expected, "pages": [p.name for p in pages]}
    manifest_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return {**expected, "reused": False, "pages": [str(p) for p in pages], "manifest": str(manifest_path)}


def clear_render_cache(outdir: str | Path) -> None:
    outdir = Path(outdir)
    for p in outdir.glob("page-*.png"):
        p.unlink()
    manifest = outdir / MANIFEST
    if manifest.exists(): manifest.unlink()
