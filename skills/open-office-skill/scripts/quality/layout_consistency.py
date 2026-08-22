#!/usr/bin/env python3
from __future__ import annotations

import argparse
import collections
import sys
from pathlib import Path

_self_dir = str(Path(__file__).resolve().parent)
sys.path = [p for p in sys.path if p not in ("", _self_dir)]
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common.cli import emit, envelope  # noqa: E402
from common.runtime import RUNTIME_PYTHON  # noqa: F401,E402
from docx import Document  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402


def _bool_prop(ppr, tag: str):
    if ppr is None:
        return None
    node = ppr.find(qn(f"w:{tag}"))
    if node is None:
        return None
    raw = node.get(qn("w:val"))
    return raw not in {"0", "false", "False", "off"}


def _effective_keep_with_next(paragraph):
    direct = _bool_prop(paragraph._p.pPr, "keepNext")
    if direct is not None: return direct
    if paragraph.style is not None:
        inherited = _bool_prop(paragraph.style._element.pPr, "keepNext")
        if inherited is not None: return inherited
    return False


def _outline_level(paragraph):
    for ppr in (paragraph._p.pPr, paragraph.style._element.pPr if paragraph.style is not None else None):
        if ppr is None: continue
        node = ppr.find(qn("w:outlineLvl"))
        if node is not None and node.get(qn("w:val")) is not None:
            return int(node.get(qn("w:val")))
    return None


def _run_signature(run):
    color = str(run.font.color.rgb) if run.font.color.rgb is not None else None
    rpr = run._element.rPr
    rf = rpr.find(qn("w:rFonts")) if rpr is not None else None
    ea = rf.get(qn("w:eastAsia")) if rf is not None else None
    return (
        run.font.name,
        ea,
        round(run.font.size.pt, 2) if run.font.size is not None else None,
        run.bold,
        run.italic,
        bool(run.underline) if run.underline is not None else None,
        color,
    )


def _paragraph_signature(paragraph):
    sigs = [_run_signature(r) for r in paragraph.runs if r.text.strip()]
    if not sigs: return None
    # The most common run signature is robust to a small emphasized phrase inside a paragraph.
    return collections.Counter(sigs).most_common(1)[0][0]


def audit_docx(path: str, *, check_heading_keep: bool = True, min_group_size: int = 2) -> dict:
    doc = Document(path)
    groups = collections.defaultdict(list)
    issues = []
    for i, p in enumerate(doc.paragraphs):
        if not p.text.strip(): continue
        style = p.style.name if p.style else None
        sig = _paragraph_signature(p)
        groups[style].append((i, sig, p.text[:120]))
        level = _outline_level(p)
        if check_heading_keep and level is not None and level <= 8 and not _effective_keep_with_next(p):
            issues.append({"type": "heading_keep_with_next_missing", "paragraph": i, "style": style, "outline_level": level, "text": p.text[:120]})

    drift_groups = []
    for style, items in groups.items():
        nonnull = [sig for _, sig, _ in items if sig is not None]
        if len(nonnull) < min_group_size:
            continue
        dominant, count = collections.Counter(nonnull).most_common(1)[0]
        outliers = [{"paragraph": i, "text": text, "signature": list(sig) if sig else None}
                    for i, sig, text in items if sig is not None and sig != dominant]
        if outliers:
            drift = {"style": style, "group_size": len(nonnull), "dominant_signature": list(dominant), "outliers": outliers}
            drift_groups.append(drift)
            for out in outliers:
                issues.append({"type": "same_style_format_drift", "style": style, **out})

    return {
        "input": str(Path(path).resolve()),
        "pass": not issues,
        "issues": issues,
        "style_drift_groups": drift_groups,
        "summary": {
            "paragraphs": len(doc.paragraphs),
            "styles_seen": len(groups),
            "drift_groups": len(drift_groups),
            "heading_keep_with_next_missing": sum(1 for x in issues if x["type"] == "heading_keep_with_next_missing"),
        },
        "note": "This audit detects structural consistency signals. Final visual orphan/overflow claims still require rendering.",
    }


def main() -> int:
    p = argparse.ArgumentParser(description="Audit DOCX same-style formatting drift and heading keep-with-next safety without imposing a template.")
    p.add_argument("input")
    p.add_argument("--ignore-heading-keep", action="store_true")
    p.add_argument("--min-group-size", type=int, default=2)
    args = p.parse_args()
    result = audit_docx(args.input, check_heading_keep=not args.ignore_heading_keep, min_group_size=args.min_group_size)
    emit(envelope("quality.layout_consistency", result, ok=result["pass"]))
    return 0 if result["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
