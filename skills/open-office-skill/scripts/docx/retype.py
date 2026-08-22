#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

_self_dir = str(Path(__file__).resolve().parent)
sys.path = [p for p in sys.path if p not in ("", _self_dir)]
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common.cli import emit, envelope  # noqa: E402
from common.runtime import RUNTIME_PYTHON  # noqa: F401,E402
from docx import Document  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402


def _match(paragraph, index: int, selector: dict) -> bool:
    if "indices" in selector and index not in {int(x) for x in selector["indices"]}:
        return False
    if "index" in selector and index != int(selector["index"]):
        return False
    if "style" in selector:
        actual = paragraph.style.name if paragraph.style else None
        expected = selector["style"]
        if isinstance(expected, list):
            if actual not in expected:
                return False
        elif actual != expected:
            return False
    text = paragraph.text or ""
    if "text_regex" in selector and re.search(str(selector["text_regex"]), text) is None:
        return False
    if "starts_with" in selector and not text.startswith(str(selector["starts_with"])):
        return False
    if "contains" in selector and str(selector["contains"]) not in text:
        return False
    if selector.get("nonempty") and not text.strip():
        return False
    return True


def _clear_run_direct_formatting(paragraph) -> None:
    for run in paragraph.runs:
        rpr = run._element.rPr
        if rpr is not None:
            run._element.remove(rpr)


def _set_outline_level(paragraph, level: int | None) -> None:
    ppr = paragraph._p.get_or_add_pPr()
    node = ppr.find(qn("w:outlineLvl"))
    if level is None:
        if node is not None:
            ppr.remove(node)
        return
    if not 0 <= int(level) <= 9:
        raise ValueError("outline_level must be between 0 and 9")
    if node is None:
        from docx.oxml import OxmlElement
        node = OxmlElement("w:outlineLvl")
        ppr.append(node)
    node.set(qn("w:val"), str(int(level)))


def _apply_set(paragraph, action: dict) -> dict:
    before_style = paragraph.style.name if paragraph.style else None
    before_text = paragraph.text
    if "style" in action:
        paragraph.style = str(action["style"])
    if "outline_level" in action:
        _set_outline_level(paragraph, action["outline_level"])
    if "keep_with_next" in action:
        paragraph.paragraph_format.keep_with_next = bool(action["keep_with_next"])
    if "page_break_before" in action:
        paragraph.paragraph_format.page_break_before = bool(action["page_break_before"])
    if action.get("clear_direct_formatting"):
        _clear_run_direct_formatting(paragraph)
    return {
        "before_style": before_style,
        "after_style": paragraph.style.name if paragraph.style else None,
        "text": before_text,
        "clear_direct_formatting": bool(action.get("clear_direct_formatting")),
    }


def retype_document(input_path: str, rules: list[dict], output_path: str | None = None, *, dry_run: bool = False) -> dict:
    doc = Document(input_path)
    changes = []
    matched_once = set()
    for pi, paragraph in enumerate(doc.paragraphs):
        for ri, rule in enumerate(rules):
            selector = rule.get("match") or {}
            if not _match(paragraph, pi, selector):
                continue
            matched_once.add(ri)
            action = rule.get("set") or {}
            if not action:
                raise ValueError(f"rule {ri} is missing 'set'")
            before_xml = paragraph._p.xml
            detail = _apply_set(paragraph, action)
            changed = before_xml != paragraph._p.xml
            changes.append({"paragraph": pi, "rule": ri, "changed": changed, **detail})
            if rule.get("stop", True):
                break
    if not dry_run:
        if not output_path:
            raise ValueError("output_path is required unless dry_run=True")
        doc.save(output_path)
    return {
        "input": str(Path(input_path).resolve()),
        "output": None if dry_run else str(Path(output_path).resolve()),
        "dry_run": dry_run,
        "rules": len(rules),
        "rules_without_matches": [i for i in range(len(rules)) if i not in matched_once],
        "changes": changes,
        "changed_paragraphs": sorted({c["paragraph"] for c in changes if c["changed"]}),
    }


def main() -> int:
    p = argparse.ArgumentParser(description="Remap DOCX paragraph roles/styles using explicit selectors. Designed for Minimal Change; no business template is implied.")
    p.add_argument("input")
    p.add_argument("rules", help="JSON list or {rules:[...]} with match/set objects")
    p.add_argument("output", nargs="?", help="required unless --dry-run")
    p.add_argument("--dry-run", action="store_true", help="report intended role changes without saving")
    args = p.parse_args()
    spec = json.loads(Path(args.rules).read_text(encoding="utf-8"))
    rules = spec.get("rules", []) if isinstance(spec, dict) else spec
    if not isinstance(rules, list):
        raise SystemExit("rules JSON must be an array or {rules:[...]}")
    result = retype_document(args.input, rules, args.output, dry_run=args.dry_run)
    warnings = []
    if result["rules_without_matches"]:
        warnings.append("some_rules_matched_no_paragraphs")
    emit(envelope("docx.retype", result, warnings=warnings))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
