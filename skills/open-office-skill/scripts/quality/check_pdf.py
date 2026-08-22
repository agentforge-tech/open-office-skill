#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
open-office-skill 自动质量断言工具（PDF/渲染产物）。

将「渲染后人工看图」升级为机器可判定的断言，供 agent 在交付前快速验证：

    office-run <此脚本路径> report.pdf \
        --expect-pages 9 \
        --expect-text "101,137,861,全部一致,24 类" \
        --no-blank --min-chars 20

检查项（全部为可选项，未指定则跳过）：
  --expect-pages N    精确页数断言
  --max-pages N       页数上限断言
  --expect-text a,b   提取文本必须包含的关键词（逗号分隔；中文/英文均可）
  --no-blank          不允许存在整页空白（无文本页）
  --min-chars N       每页最少字符数（低于视为内容过少，防溢出/缺失）

输出 JSON 结果；exit code 0 表示全部通过，1 表示存在失败项。
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

# 脚本自身目录隔离，避免遮蔽标准库模块
_self_dir = str(Path(__file__).resolve().parent)
sys.path = [p for p in sys.path if p not in ("", _self_dir)]
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common.runtime import RUNTIME_PYTHON  # noqa: E402  (注入 runtime 路径)
from pypdf import PdfReader  # noqa: E402


def blank_page(text: str) -> bool:
    return not text.strip()


def run_checks(pdf_path: str, args) -> dict:
    reader = PdfReader(pdf_path)
    pages = len(reader.pages)
    per_page = []
    for i, page in enumerate(reader.pages, 1):
        text = page.extract_text() or ""
        per_page.append({"page": i, "chars": len(text.strip()), "blank": blank_page(text)})

    checks: dict = {}
    ok = True

    if args.expect_pages is not None:
        passed = pages == args.expect_pages
        ok &= passed
        checks["pages"] = {"pass": passed, "expected": args.expect_pages, "actual": pages}

    if args.max_pages is not None:
        passed = pages <= args.max_pages
        ok &= passed
        checks["max_pages"] = {"pass": passed, "max": args.max_pages, "actual": pages}

    if args.expect_text:
        expected = [k.strip() for k in args.expect_text.split(",") if k.strip()]
        full = "\n".join(_page_text(reader, p["page"]) for p in per_page)
        missing = [k for k in expected if k not in full]
        found = [k for k in expected if k in full]
        passed = not missing
        ok &= passed
        checks["text_presence"] = {"pass": passed, "found": found, "missing": missing}

    if args.no_blank:
        blanks = [p["page"] for p in per_page if p["blank"]]
        passed = not blanks
        ok &= passed
        checks["blank_pages"] = {"pass": passed, "blank_pages": blanks}

    if args.min_chars is not None:
        low = [p["page"] for p in per_page if p["chars"] < args.min_chars]
        passed = not low
        ok &= passed
        checks["min_chars"] = {"pass": passed, "min": args.min_chars, "low_pages": low}

    return {"ok": bool(ok), "pages": pages, "checks": checks, "detail": per_page}


def _page_text(reader: PdfReader, page_no: int) -> str:
    return reader.pages[page_no - 1].extract_text() or ""


def main() -> int:
    p = argparse.ArgumentParser(description="Machine-check a PDF for quality assertions.")
    p.add_argument("input", help="PDF file to check")
    p.add_argument("--expect-pages", type=int, default=None)
    p.add_argument("--max-pages", type=int, default=None)
    p.add_argument("--expect-text", default=None, help="comma-separated keywords that must appear")
    p.add_argument("--no-blank", action="store_true", help="fail if any page has no text")
    p.add_argument("--min-chars", type=int, default=None, help="minimum chars per page")
    args = p.parse_args()

    result = run_checks(args.input, args)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
