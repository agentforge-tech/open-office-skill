#!/usr/bin/env python3
from __future__ import annotations

import sys as _sys
from pathlib import Path as _P
_self_dir = str(_P(__file__).resolve().parent)
_sys.path = [p for p in _sys.path if p not in ("", _self_dir)]

import argparse
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common.runtime import RUNTIME_PYTHON  # noqa: F401
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE


def area_overlap(a, b):
    left = max(a.left, b.left); top = max(a.top, b.top)
    right = min(a.left + a.width, b.left + b.width)
    bottom = min(a.top + a.height, b.top + b.height)
    if right <= left or bottom <= top:
        return 0
    return (right - left) * (bottom - top)


def _is_content_shape(sh) -> bool:
    text = getattr(sh, "text", "").strip() if getattr(sh, "has_text_frame", False) else ""
    if text:
        return True
    if getattr(sh, "has_chart", False) or getattr(sh, "has_table", False):
        return True
    return getattr(sh, "shape_type", None) == MSO_SHAPE_TYPE.PICTURE


def audit_presentation(input_path: str, overlap_ratio: float = 0.65, safe_margin_ratio: float = 0.0) -> dict:
    prs = Presentation(input_path)
    issues = []
    slide_w, slide_h = prs.slide_width, prs.slide_height
    margin_x, margin_y = slide_w * safe_margin_ratio, slide_h * safe_margin_ratio
    for si, slide in enumerate(prs.slides, 1):
        shapes = list(slide.shapes)
        for sh in shapes:
            bounds = {
                "left": round(sh.left / slide_w, 4), "top": round(sh.top / slide_h, 4),
                "right": round((sh.left + sh.width) / slide_w, 4),
                "bottom": round((sh.top + sh.height) / slide_h, 4),
            }
            if sh.left < 0 or sh.top < 0 or sh.left + sh.width > slide_w or sh.top + sh.height > slide_h:
                issues.append({"slide": si, "type": "out_of_bounds", "shape": sh.name, "bounds": bounds})
            elif safe_margin_ratio and _is_content_shape(sh) and (
                sh.left < margin_x or sh.top < margin_y or
                sh.left + sh.width > slide_w - margin_x or sh.top + sh.height > slide_h - margin_y
            ):
                issues.append({"slide": si, "type": "unsafe_margin", "shape": sh.name, "bounds": bounds, "safe_margin_ratio": safe_margin_ratio})
            if getattr(sh, "has_text_frame", False) and len(getattr(sh, "text", "")) > 900:
                issues.append({"slide": si, "type": "high_text_density", "shape": sh.name, "chars": len(sh.text)})
        for i in range(len(shapes)):
            for j in range(i + 1, len(shapes)):
                ov = area_overlap(shapes[i], shapes[j])
                small = min(shapes[i].width * shapes[i].height, shapes[j].width * shapes[j].height)
                if small and ov / small > overlap_ratio and getattr(shapes[i], "text", "").strip() and getattr(shapes[j], "text", "").strip():
                    issues.append({
                        "slide": si, "type": "heavy_overlap", "a": shapes[i].name, "b": shapes[j].name,
                        "ratio": round(ov / small, 3), "threshold": overlap_ratio,
                    })
    return {"ok": not issues, "slides": len(prs.slides), "issues": issues, "count": len(issues)}


def main():
    p = argparse.ArgumentParser(description="Audit PPTX bounds, safety margins, text density and heavy shape overlap.")
    p.add_argument("input")
    p.add_argument("--overlap-ratio", type=float, default=0.65)
    p.add_argument("--safe-margin-ratio", type=float, default=0.0, help="optional normalized margin, e.g. 0.03")
    args = p.parse_args()
    result = audit_presentation(args.input, args.overlap_ratio, args.safe_margin_ratio)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
