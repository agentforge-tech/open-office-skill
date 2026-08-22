#!/usr/bin/env python3
from __future__ import annotations

import sys as _sys
from pathlib import Path as _P
_self_dir = str(_P(__file__).resolve().parent)
_sys.path = [p for p in _sys.path if p not in ("", _self_dir)]

import argparse
import json
import math
import statistics
import sys
from collections import Counter
from datetime import date, datetime
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common.runtime import RUNTIME_PYTHON  # noqa: F401
from openpyxl import load_workbook


def _is_blank(v):
    return v is None or (isinstance(v, str) and not v.strip())


def _kind(v):
    if _is_blank(v): return "blank"
    if isinstance(v, bool): return "boolean"
    if isinstance(v, (datetime, date)): return "datetime"
    if isinstance(v, (int, float)) and not isinstance(v, bool): return "number"
    return "text"


def _json_value(v):
    if isinstance(v, (datetime, date)):
        return v.isoformat()
    return v


def _numeric_stats(values):
    nums = [float(v) for v in values if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(float(v))]
    if not nums:
        return None
    return {
        "count": len(nums), "min": min(nums), "max": max(nums),
        "mean": statistics.fmean(nums), "median": statistics.median(nums),
        "sum": sum(nums),
    }


def _datetime_stats(values):
    vals = [v for v in values if isinstance(v, (datetime, date))]
    if not vals:
        return None
    return {"count": len(vals), "min": min(vals).isoformat(), "max": max(vals).isoformat()}


def analyze_sheet(ws, max_categories: int, sample_rows: int):
    rows = list(ws.iter_rows(values_only=True))
    if not rows:
        return {"sheet": ws.title, "rows": 0, "cols": 0, "columns": [], "quality": {}}
    headers = [str(v) if v is not None else f"column_{i+1}" for i, v in enumerate(rows[0])]
    data = rows[1:]
    col_count = max(len(headers), max((len(r) for r in data), default=0))
    headers += [f"column_{i+1}" for i in range(len(headers), col_count)]
    columns = []
    for idx, header in enumerate(headers):
        vals = [r[idx] if idx < len(r) else None for r in data]
        non_blank = [v for v in vals if not _is_blank(v)]
        kinds = Counter(_kind(v) for v in non_blank)
        unique_keys = Counter(str(_json_value(v)) for v in non_blank)
        top = [{"value": k, "count": c} for k, c in unique_keys.most_common(max_categories)]
        col = {
            "name": header,
            "non_null": len(non_blank),
            "nulls": len(vals) - len(non_blank),
            "null_rate": round((len(vals) - len(non_blank)) / len(vals), 6) if vals else 0,
            "unique": len(unique_keys),
            "types": dict(kinds),
            "top_values": top,
        }
        numeric = _numeric_stats(non_blank)
        if numeric: col["numeric"] = numeric
        dt = _datetime_stats(non_blank)
        if dt: col["datetime"] = dt
        columns.append(col)

    normalized = [tuple("" if _is_blank(v) else str(_json_value(v)) for v in r) for r in data]
    duplicate_rows = len(normalized) - len(set(normalized))
    total_cells = max(len(data) * col_count, 1)
    blank_cells = sum(c["nulls"] for c in columns)
    return {
        "sheet": ws.title,
        "rows": len(data),
        "cols": col_count,
        "headers": headers,
        "columns": columns,
        "quality": {
            "blank_cells": blank_cells,
            "blank_rate": round(blank_cells / total_cells, 6),
            "duplicate_rows": duplicate_rows,
            "formula_cells": sum(1 for row in ws.iter_rows() for cell in row if isinstance(cell.value, str) and cell.value.startswith("=")),
        },
        "sample": [[_json_value(v) for v in r[:col_count]] for r in data[:sample_rows]],
    }


def main():
    p = argparse.ArgumentParser(description="Generic XLSX profiling: types, nulls, uniqueness, distributions, numeric/date stats and quality signals.")
    p.add_argument("input")
    p.add_argument("--max-categories", type=int, default=10)
    p.add_argument("--sample-rows", type=int, default=5)
    p.add_argument("--output", default=None, help="optional JSON output file; stdout is always emitted")
    args = p.parse_args()
    wb = load_workbook(args.input, data_only=False, read_only=False)
    result = {"file": str(Path(args.input).resolve()), "sheets": [analyze_sheet(ws, args.max_categories, args.sample_rows) for ws in wb.worksheets]}
    text = json.dumps(result, ensure_ascii=False, indent=2, default=str)
    if args.output:
        Path(args.output).parent.mkdir(parents=True, exist_ok=True)
        Path(args.output).write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
