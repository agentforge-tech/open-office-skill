#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
import sys
from difflib import SequenceMatcher
from pathlib import Path

_self_dir = str(Path(__file__).resolve().parent)
sys.path = [p for p in sys.path if p not in ("", _self_dir)]
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common.cli import emit, envelope  # noqa: E402
from common.runtime import RUNTIME_PYTHON  # noqa: F401,E402


def _normalize(text: str) -> str:
    return re.sub(r"\s+", "", text or "")


def _apply_ignores(text: str, patterns: list[str]) -> str:
    out = text
    for pattern in patterns:
        out = re.sub(pattern, "", out, flags=re.MULTILINE)
    return out


def _extract_docx(path: Path) -> list[str]:
    from docx import Document
    d = Document(path)
    units = [p.text for p in d.paragraphs if p.text.strip()]
    for t in d.tables:
        for row in t.rows:
            for cell in row.cells:
                if cell.text.strip(): units.append(cell.text)
    return units


def _extract_pptx(path: Path) -> list[str]:
    from pptx import Presentation
    prs = Presentation(path); units = []
    for slide in prs.slides:
        for shape in slide.shapes:
            if getattr(shape, "has_text_frame", False) and shape.text.strip():
                units.append(shape.text)
            if getattr(shape, "has_table", False):
                for row in shape.table.rows:
                    for cell in row.cells:
                        if cell.text.strip(): units.append(cell.text)
    return units


def _extract_xlsx(path: Path) -> list[str]:
    import openpyxl
    wb = openpyxl.load_workbook(path, data_only=False, read_only=True)
    units = []
    for ws in wb.worksheets:
        units.append(ws.title)
        for row in ws.iter_rows(values_only=True):
            values = [str(v) for v in row if v is not None and str(v).strip()]
            if values: units.append("\t".join(values))
    return units


def _extract_pdf(path: Path) -> list[str]:
    from pypdf import PdfReader
    return [(p.extract_text() or "") for p in PdfReader(str(path)).pages if (p.extract_text() or "").strip()]


def extract_units(path: str) -> list[str]:
    p = Path(path)
    suffix = p.suffix.lower()
    if suffix == ".docx": return _extract_docx(p)
    if suffix == ".pptx": return _extract_pptx(p)
    if suffix == ".xlsx": return _extract_xlsx(p)
    if suffix == ".pdf": return _extract_pdf(p)
    raise ValueError(f"unsupported file type for comparison: {suffix}")


def compare(source: str, target: str, *, min_similarity: float = 0.995, min_source_coverage: float = 1.0,
            ignore_patterns: list[str] | None = None, max_missing: int = 20) -> dict:
    ignores = list(ignore_patterns or [])
    src_units = [_apply_ignores(u, ignores) for u in extract_units(source)]
    dst_units = [_apply_ignores(u, ignores) for u in extract_units(target)]
    src_units = [u for u in src_units if _normalize(u)]
    dst_units = [u for u in dst_units if _normalize(u)]
    src_text = _normalize("\n".join(src_units)); dst_text = _normalize("\n".join(dst_units))
    similarity = SequenceMatcher(None, src_text, dst_text, autojunk=False).ratio() if src_text or dst_text else 1.0
    normalized_target = dst_text
    missing = [u for u in src_units if _normalize(u) not in normalized_target]
    coverage = 1.0 if not src_units else (len(src_units) - len(missing)) / len(src_units)
    ok = similarity >= min_similarity and coverage >= min_source_coverage
    return {
        "source": str(Path(source).resolve()), "target": str(Path(target).resolve()),
        "source_type": Path(source).suffix.lower(), "target_type": Path(target).suffix.lower(),
        "source_units": len(src_units), "target_units": len(dst_units),
        "similarity": round(similarity, 6), "source_coverage": round(coverage, 6),
        "thresholds": {"min_similarity": min_similarity, "min_source_coverage": min_source_coverage},
        "missing_source_units": missing[:max_missing], "missing_source_units_total": len(missing),
        "note": "Use strict thresholds for Edit/Convert fidelity. Transform intentionally restructures content and normally needs task-specific validation instead.",
        "pass": ok,
    }


def main() -> int:
    p = argparse.ArgumentParser(description="Compare content fidelity across DOCX/PPTX/XLSX/PDF without coupling to a business template.")
    p.add_argument("source"); p.add_argument("target")
    p.add_argument("--min-similarity", type=float, default=0.995)
    p.add_argument("--min-source-coverage", type=float, default=1.0)
    p.add_argument("--ignore-regex", action="append", default=[], help="regex removed from both sides before comparison; repeatable")
    p.add_argument("--max-missing", type=int, default=20)
    args = p.parse_args()
    result = compare(args.source, args.target, min_similarity=args.min_similarity,
                     min_source_coverage=args.min_source_coverage, ignore_patterns=args.ignore_regex,
                     max_missing=args.max_missing)
    emit(envelope("quality.compare_docs", result, ok=result["pass"]))
    return 0 if result["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
