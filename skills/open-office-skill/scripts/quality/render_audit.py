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
from common.runtime import RUNTIME_PYTHON, require_command  # noqa: F401,E402
from PIL import Image, ImageChops  # noqa: E402


def _background_color(image: Image.Image):
    rgb = image.convert("RGB")
    w, h = rgb.size
    points = [rgb.getpixel((0, 0)), rgb.getpixel((max(0, w - 1), 0)), rgb.getpixel((0, max(0, h - 1))), rgb.getpixel((max(0, w - 1), max(0, h - 1)))]
    # Median per channel makes the estimate robust to one decorated corner.
    return tuple(sorted(p[i] for p in points)[len(points)//2] for i in range(3))


def _parse_background(image: Image.Image, background: str):
    if background == "auto":
        return _background_color(image)
    if background == "white":
        return (255, 255, 255)
    value = background.replace("#", "")
    if len(value) != 6:
        raise ValueError("background must be auto, white or #RRGGBB")
    return tuple(int(value[i:i+2], 16) for i in (0, 2, 4))


def _content_bbox(image: Image.Image, tolerance: int = 10, background: str = "auto"):
    rgb = image.convert("RGB")
    bg_color = _parse_background(rgb, background)
    bg = Image.new("RGB", rgb.size, bg_color)
    diff = ImageChops.difference(rgb, bg).convert("L")
    if tolerance > 0:
        diff = diff.point(lambda p: 255 if p > tolerance else 0)
    return diff.getbbox(), bg_color

def audit_image(path: Path, max_bottom: float, max_right: float, min_top: float, min_left: float, tolerance: int, background: str = "auto") -> dict:
    with Image.open(path) as im:
        bbox, bg_color = _content_bbox(im, tolerance, background)
        width, height = im.size
    if bbox is None:
        return {"file": str(path), "blank": True, "pass": False, "bounds": None, "background": bg_color, "issues": ["blank_page"]}
    left, top, right, bottom = bbox
    normalized = {
        "left": round(left / width, 4), "top": round(top / height, 4),
        "right": round(right / width, 4), "bottom": round(bottom / height, 4),
    }
    issues = []
    if normalized["bottom"] > max_bottom: issues.append("bottom_margin")
    if normalized["right"] > max_right: issues.append("right_margin")
    if normalized["top"] < min_top: issues.append("top_margin")
    if normalized["left"] < min_left: issues.append("left_margin")
    return {"file": str(path), "blank": False, "pass": not issues, "bounds": normalized, "background": bg_color, "issues": issues}


def render_pdf(pdf: Path, outdir: Path, dpi: int):
    pdftoppm = require_command("pdftoppm")
    prefix = outdir / "page"
    subprocess.run([pdftoppm, "-png", "-r", str(dpi), str(pdf), str(prefix)], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return sorted(outdir.glob("page-*.png"))


def run_audit(input_path: str, max_bottom: float = .95, max_right: float = .98, min_top: float = .01, min_left: float = .01, tolerance: int = 10, dpi: int = 90, background: str = "auto") -> dict:
    source = Path(input_path).resolve()
    temp = None
    if source.suffix.lower() == ".pdf":
        temp = Path(tempfile.mkdtemp(prefix="render-audit-"))
        images = render_pdf(source, temp, dpi)
    elif source.is_dir():
        images = sorted(list(source.glob("*.png")) + list(source.glob("*.jpg")) + list(source.glob("*.jpeg")))
    else:
        images = [source]
    try:
        pages = [audit_image(p, max_bottom, max_right, min_top, min_left, tolerance, background) for p in images]
        return {
            "ok": bool(pages) and all(p["pass"] for p in pages),
            "source": str(source), "pages": pages,
            "thresholds": {"max_bottom": max_bottom, "max_right": max_right, "min_top": min_top, "min_left": min_left}, "background_mode": background,
        }
    finally:
        if temp:
            shutil.rmtree(temp, ignore_errors=True)


def main():
    p = argparse.ArgumentParser(description="Render-aware content-boundary audit for PDF or page images.")
    p.add_argument("input", help="PDF, image, or directory of rendered page images")
    p.add_argument("--max-bottom", type=float, default=.95)
    p.add_argument("--max-right", type=float, default=.98)
    p.add_argument("--min-top", type=float, default=.01)
    p.add_argument("--min-left", type=float, default=.01)
    p.add_argument("--tolerance", type=int, default=10, help="pixel distance from white treated as content")
    p.add_argument("--dpi", type=int, default=90)
    p.add_argument("--background", default="auto", help="auto, white or #RRGGBB; auto infers page background from corners")
    args = p.parse_args()
    result = run_audit(args.input, args.max_bottom, args.max_right, args.min_top, args.min_left, args.tolerance, args.dpi, args.background)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
