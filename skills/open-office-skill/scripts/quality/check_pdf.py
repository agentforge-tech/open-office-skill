#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Machine-check a PDF for content, page and optional text-boundary assertions."""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

_self_dir = str(Path(__file__).resolve().parent)
sys.path = [p for p in sys.path if p not in ("", _self_dir)]
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common.runtime import RUNTIME_PYTHON, find_tool  # noqa: E402,F401
from pypdf import PdfReader  # noqa: E402


def blank_page(text: str) -> bool:
    return not text.strip()


def normalize_text(text: str) -> str:
    """Normalize extraction-only whitespace so PAGE fields/CJK spacing do not false-negative."""
    return re.sub(r"\s+", "", text or "")


def _parse_margins(raw: str | float | int) -> tuple[float, float, float, float]:
    if isinstance(raw, (int, float)):
        vals = [float(raw)]
    else:
        vals = [float(x.strip()) for x in str(raw).split(",") if x.strip()]
    if len(vals) == 1:
        return vals[0], vals[0], vals[0], vals[0]
    if len(vals) == 2:
        return vals[0], vals[1], vals[0], vals[1]
    if len(vals) == 4:
        return tuple(vals)  # top,right,bottom,left
    raise ValueError("--bbox-margin expects 1, 2, or 4 comma-separated point values")


def bbox_margin_check(pdf_path: str, margins_raw) -> dict:
    """Use Poppler pdftotext -bbox to verify extracted text stays inside safe margins."""
    exe = find_tool("pdftotext")  # 走统一探测：Windows 会查 Program Files 候选路径
    if not exe:
        return {"pass": False, "error": "pdftotext not found", "violations": []}
    top, right, bottom, left = _parse_margins(margins_raw)
    cp = subprocess.run([exe, "-bbox", "-enc", "UTF-8", str(pdf_path), "-"], text=True, capture_output=True)
    if cp.returncode != 0:
        return {"pass": False, "error": cp.stderr.strip() or "pdftotext -bbox failed", "violations": []}
    try:
        root = ET.fromstring(cp.stdout)
    except ET.ParseError as exc:
        return {"pass": False, "error": f"bbox xml parse failed: {exc}", "violations": []}

    violations = []
    page_summaries = []
    pages = [el for el in root.iter() if el.tag.endswith("page")]
    for page_no, page in enumerate(pages, 1):
        width = float(page.attrib.get("width", 0)); height = float(page.attrib.get("height", 0))
        words = [el for el in page.iter() if el.tag.endswith("word")]
        if not words:
            page_summaries.append({"page": page_no, "words": 0, "bounds": None})
            continue
        xs0 = [float(w.attrib["xMin"]) for w in words]; xs1 = [float(w.attrib["xMax"]) for w in words]
        ys0 = [float(w.attrib["yMin"]) for w in words]; ys1 = [float(w.attrib["yMax"]) for w in words]
        bounds = {"x_min": min(xs0), "y_min": min(ys0), "x_max": max(xs1), "y_max": max(ys1)}
        page_summaries.append({"page": page_no, "words": len(words), "page_size": {"width": width, "height": height}, "bounds": bounds})
        sides = []
        if bounds["x_min"] < left: sides.append("left")
        if bounds["y_min"] < top: sides.append("top")
        if width and bounds["x_max"] > width - right: sides.append("right")
        if height and bounds["y_max"] > height - bottom: sides.append("bottom")
        if sides:
            violations.append({"page": page_no, "sides": sides, "bounds": bounds, "page_size": {"width": width, "height": height}})
    return {"pass": not violations, "margins_pt": {"top": top, "right": right, "bottom": bottom, "left": left}, "violations": violations, "pages": page_summaries}


def run_checks(pdf_path: str, args) -> dict:
    reader = PdfReader(pdf_path)
    pages = len(reader.pages)
    page_texts = [(page.extract_text() or "") for page in reader.pages]
    per_page = [{"page": i, "chars": len(text.strip()), "blank": blank_page(text)} for i, text in enumerate(page_texts, 1)]

    checks: dict = {}
    ok = True

    if getattr(args, "expect_pages", None) is not None:
        passed = pages == args.expect_pages
        ok &= passed
        checks["pages"] = {"pass": passed, "expected": args.expect_pages, "actual": pages}

    if getattr(args, "max_pages", None) is not None:
        passed = pages <= args.max_pages
        ok &= passed
        checks["max_pages"] = {"pass": passed, "max": args.max_pages, "actual": pages}

    if getattr(args, "expect_text", None):
        expected = [k.strip() for k in args.expect_text.split(",") if k.strip()]
        full = "\n".join(page_texts)
        full_norm = normalize_text(full)
        missing = [k for k in expected if normalize_text(k) not in full_norm]
        found = [k for k in expected if normalize_text(k) in full_norm]
        passed = not missing
        ok &= passed
        checks["text_presence"] = {"pass": passed, "found": found, "missing": missing, "matching": "whitespace-normalized"}

    if getattr(args, "no_blank", False):
        blanks = [p["page"] for p in per_page if p["blank"]]
        passed = not blanks
        ok &= passed
        checks["blank_pages"] = {"pass": passed, "blank_pages": blanks}

    if getattr(args, "min_chars", None) is not None:
        low = [p["page"] for p in per_page if p["chars"] < args.min_chars]
        passed = not low
        ok &= passed
        checks["min_chars"] = {"pass": passed, "min": args.min_chars, "low_pages": low}

    if getattr(args, "bbox_margin", None) is not None:
        result = bbox_margin_check(pdf_path, args.bbox_margin)
        ok &= result["pass"]
        checks["bbox_margin"] = result

    return {"ok": bool(ok), "pages": pages, "checks": checks, "detail": per_page}


def _page_text(reader: PdfReader, page_no: int) -> str:
    return reader.pages[page_no - 1].extract_text() or ""


def main() -> int:
    p = argparse.ArgumentParser(description="Machine-check a PDF for content/data delivery assertions.")
    p.add_argument("input", help="PDF file to check")
    p.add_argument("--expect-pages", type=int, default=None)
    p.add_argument("--max-pages", type=int, default=None)
    p.add_argument("--expect-text", default=None, help="comma-separated keywords; matching ignores extraction whitespace")
    p.add_argument("--no-blank", action="store_true", help="fail if any page has no extractable text")
    p.add_argument("--min-chars", type=int, default=None, help="minimum extracted chars per page")
    p.add_argument("--bbox-margin", default=None, help="text safe margins in PDF points: N, vertical,horizontal, or top,right,bottom,left")
    args = p.parse_args()

    result = run_checks(args.input, args)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
