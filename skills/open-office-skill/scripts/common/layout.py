#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import math


def estimate_wrapped_lines(text: str, font_size_pt: float, width_in: float, avg_char_width_factor: float = 0.52) -> int:
    """Heuristic only: estimate wrapped line count without pretending to match Office renderers exactly."""
    if width_in <= 0 or font_size_pt <= 0:
        raise ValueError("width_in and font_size_pt must be positive")
    width_pt = width_in * 72.0
    approx_chars = max(1, int(width_pt / (font_size_pt * avg_char_width_factor)))
    return max(1, sum(max(1, math.ceil(len(line) / approx_chars)) for line in str(text).splitlines() or [""]))


def estimate_row_height(texts, font_size_pt: float, col_widths_in, line_height_factor: float = 1.25, padding_pt: float = 6.0) -> float:
    if len(texts) != len(col_widths_in):
        raise ValueError("texts and col_widths_in must have the same length")
    max_lines = max(estimate_wrapped_lines(str(t), font_size_pt, float(w)) for t, w in zip(texts, col_widths_in))
    return max_lines * font_size_pt * line_height_factor + padding_pt


def main():
    p = argparse.ArgumentParser(description="Heuristic layout estimator. Use it for planning, then verify with real rendering.")
    p.add_argument("--text", action="append", required=True)
    p.add_argument("--width", type=float, action="append", required=True, help="column width in inches; repeat for each --text")
    p.add_argument("--font-size", type=float, default=12)
    args = p.parse_args()
    result = {"estimated_row_height_pt": round(estimate_row_height(args.text, args.font_size, args.width), 2), "note": "heuristic only; real render verification remains authoritative"}
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
