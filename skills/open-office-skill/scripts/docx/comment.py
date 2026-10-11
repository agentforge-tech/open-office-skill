#!/usr/bin/env python3
"""Insert Word review comments (批注) into a DOCX without changing body text.

Requires python-docx >= 1.2.0 (Comment API). Anchors a comment to a paragraph, or
narrows it to the run(s) containing an ``anchor_text``. This is the standard way to
mark up a document for review while preserving the original content.
"""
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


def _match_paragraph(paragraph, index: int, selector: dict) -> bool:
    if "indices" in selector and index not in {int(x) for x in selector["indices"]}:
        return False
    if "index" in selector and index != int(selector["index"]):
        return False
    if "min_index" in selector and index < int(selector["min_index"]):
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
    if "text" in selector and text != str(selector["text"]):
        return False
    if selector.get("nonempty") and not text.strip():
        return False
    return True


def _runs_for(runs, item: dict):
    """Return the sub-list of ``runs`` a comment should be anchored to, or None."""
    if not runs:
        return None
    if "anchor_text" in item:
        needle = str(item["anchor_text"])
        if not needle:
            return None
        offsets = []
        pos = 0
        for run in runs:
            offsets.append((pos, pos + len(run.text)))
            pos += len(run.text)
        full = "".join(run.text for run in runs)
        start = full.find(needle)
        if start < 0:
            return None
        end = start + len(needle)
        first = last = None
        for i, (s, e) in enumerate(offsets):
            if e > start and s < end:
                if first is None:
                    first = i
                last = i
        return runs[first:last + 1]
    if "runs" in item:
        spec = item["runs"]
        if isinstance(spec, (list, tuple)):
            a, b = int(spec[0]), int(spec[1])
            return runs[a:b + 1]
        return [runs[int(spec)]]
    return list(runs)


def insert_comments(input_path: str, spec: dict, output_path: str | None, *, dry_run: bool = False) -> dict:
    doc = Document(input_path)
    items = spec.get("comments", []) if isinstance(spec, dict) else spec
    if not isinstance(items, list):
        raise ValueError("comment spec must be a JSON array or {comments:[...]}")
    default_author = spec.get("author", "") if isinstance(spec, dict) else ""
    default_initials = spec.get("initials", "") if isinstance(spec, dict) else ""

    paragraphs = doc.paragraphs
    added, warnings, report = 0, [], []
    for i, item in enumerate(items):
        text = str(item.get("text", ""))
        if not text:
            warnings.append(f"comment_{i}_missing_text")
            report.append({"index": i, "added": False, "reason": "missing_text"})
            continue
        # resolve paragraph
        if "paragraph_match" in item:
            selector = item["paragraph_match"] or {}
            target = next((p for pi, p in enumerate(paragraphs) if _match_paragraph(p, pi, selector)), None)
            if target is None:
                warnings.append(f"comment_{i}_no_paragraph_match")
                report.append({"index": i, "added": False, "reason": "no_paragraph_match"})
                continue
            paragraph = target
        elif "paragraph" in item:
            pi = int(item["paragraph"])
            pi = pi if pi >= 0 else len(paragraphs) + pi
            if not 0 <= pi < len(paragraphs):
                warnings.append(f"comment_{i}_paragraph_out_of_range")
                report.append({"index": i, "added": False, "reason": "paragraph_out_of_range"})
                continue
            paragraph = paragraphs[pi]
        else:
            warnings.append(f"comment_{i}_missing_anchor")
            report.append({"index": i, "added": False, "reason": "missing_anchor"})
            continue

        all_runs = paragraph.runs
        runs = _runs_for(all_runs, item)
        if not runs:
            reason = "anchor_text_not_found" if "anchor_text" in item else "paragraph_has_no_runs"
            warnings.append(f"comment_{i}_{reason}")
            report.append({"index": i, "added": False, "reason": reason})
            continue

        author = item.get("author", default_author)
        initials = item.get("initials", default_initials)
        run_indices = [all_runs.index(r) for r in runs if r in all_runs]
        if not dry_run:
            doc.add_comment(runs, text=text, author=author, initials=initials)
        added += 1
        report.append({
            "index": i,
            "added": True,
            "paragraph": paragraphs.index(paragraph),
            "run_span": [run_indices[0], run_indices[-1]] if run_indices else [],
            "author": author,
            "text_preview": text[:40],
        })

    if not dry_run:
        if not output_path:
            raise ValueError("output_path is required unless dry_run=True")
        doc.save(output_path)

    return {
        "input": str(Path(input_path).resolve()),
        "output": None if dry_run else str(Path(output_path).resolve()),
        "dry_run": dry_run,
        "total": len(items),
        "comments_added": added,
        "comments": report,
    }, warnings


def list_comments(input_path: str) -> dict:
    doc = Document(input_path)
    comments = [{"author": c.author, "initials": c.initials, "text": c.text} for c in list(doc.comments)]
    return {"input": str(Path(input_path).resolve()), "count": len(comments), "comments": comments}


def main() -> int:
    p = argparse.ArgumentParser(description="Insert Word review comments (批注) anchored to paragraphs/runs without changing body text.")
    p.add_argument("input")
    p.add_argument("spec", nargs="?", help="JSON array or {comments:[...], author, initials}; omitted with --list")
    p.add_argument("output", nargs="?", help="required unless --list/--dry-run")
    p.add_argument("--list", action="store_true", help="list existing comments instead of inserting")
    p.add_argument("--dry-run", action="store_true", help="report intended anchors without saving")
    p.add_argument("--author", default=None, help="default author for comments that omit one")
    p.add_argument("--initials", default=None, help="default initials for comments that omit one")
    args = p.parse_args()

    if args.list:
        emit(envelope("docx.comment", list_comments(args.input)))
        return 0

    if not args.spec:
        raise SystemExit("a spec JSON file is required unless --list is used")
    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    if isinstance(spec, dict):
        if args.author is not None:
            spec.setdefault("author", args.author)
        if args.initials is not None:
            spec.setdefault("initials", args.initials)
    result, warnings = insert_comments(args.input, spec, args.output, dry_run=args.dry_run)
    emit(envelope("docx.comment", result, warnings=warnings))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
