#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""open-office-skill 四件套标准测试集执行器。

用法::

    # 跑全部（自动按 docx/xlsx/pptx/pdf 四个 tab 分组）
    python3 run_suite.py

    # 只跑某一类
    python3 run_suite.py --tab docx
    python3 run_suite.py --tab pptx

    # 只跑某个用例，或按 id 前缀过滤
    python3 run_suite.py --filter docx-0

    # 指定输出目录、导出 JSON 报告
    python3 run_suite.py --out /tmp/office-suite --json-report report.json

设计要点：
- **只走统一 CLI**：每个用例都是 ``office_cli.py --tool <name> --params <json>``，
  验证的是用户/AI 真正会用的入口，而不是绕过封装直接调底层脚本。
- **按依赖顺序执行**：``depends_on`` 保证前置产物存在；失败的前置会跳过其下游，
  不会产生一堆级联误报。
- **能力感知跳过**：缺少 soffice / pandoc / poppler 时，相关用例标记为 SKIP 而不是
  FAIL，明确区分「环境未就绪」与「功能坏了」。
- **产物留存**：所有中间文件保留在 ``--out`` 下，便于人工复查。
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parents[1] / "skills" / "ags-open-office-skill"
CLI = SKILL / "scripts" / "cli" / "office_cli.py"
COMMON = SKILL / "scripts" / "common"

sys.path.insert(0, str(COMMON))
from platform_support import configure_stdio, find_tool, missing_tool_hint  # noqa: E402

TAB_LABEL = {
    "docx": "Word / DOCX",
    "xlsx": "Excel / XLSX",
    "pptx": "PowerPoint / PPTX",
    "pdf": "PDF",
}
TAB_ICON = {"docx": "📄", "xlsx": "📊", "pptx": "📽", "pdf": "📕"}


def resolve(value, out: Path):
    """把用例里的 {out} 占位替换为实际目录；递归处理 dict/list。"""
    if isinstance(value, str):
        return value.replace("{out}", str(out))
    if isinstance(value, list):
        return [resolve(v, out) for v in value]
    if isinstance(value, dict):
        return {k: resolve(v, out) for k, v in value.items()}
    return value


def _prepare_inline_files(tool: str, params: dict, out: Path) -> dict:
    """把需要「文件路径」但用例给了内联数据的参数落盘。

    xlsx_create 的 input 必须是 CSV/JSON 文件路径，用例里写成对象更直观，
    这里统一物化为 JSON 文件，避免用例为每个工具记不同写法。
    """
    p = dict(params)
    if tool == "xlsx_create" and isinstance(p.get("input"), (dict, list)):
        path = out / "_inline" / f"{tool}-{abs(hash(json.dumps(p['input'], sort_keys=True))) % 10**8}.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(p["input"], ensure_ascii=False), encoding="utf-8")
        p["input"] = str(path)
    return p


def run_cli(tool: str, params: dict, timeout: int = 600) -> tuple[dict, float]:
    cmd = [sys.executable, str(CLI), "--tool", tool,
           "--params", json.dumps(params, ensure_ascii=False)]
    start = time.monotonic()
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout,
                          encoding="utf-8", errors="replace")
    elapsed = time.monotonic() - start
    try:
        payload = json.loads(proc.stdout)
    except json.JSONDecodeError:
        payload = {"ok": False, "tool": tool,
                   "error": {"type": "bad_output",
                             "message": (proc.stdout or "")[-800:] + (proc.stderr or "")[-800:]}}
    payload.setdefault("_exit", proc.returncode)
    return payload, elapsed


def _verify_content(checks: list[dict], out: Path) -> list[str]:
    """内容级校验：文件存在不等于内容正确。

    只断言 exitcode/文件存在会放过真实缺陷（公式没写进去、批注没生成、文字没改）。
    这里直接读回产物做语义断言。
    """
    import zipfile
    problems: list[str] = []
    for chk in checks:
        kind = chk.get("kind")
        path = Path(str(chk["file"]).replace("{out}", str(out)))
        if not path.exists():
            problems.append(f"content-check target missing: {path}")
            continue
        try:
            if kind == "xlsx_cell":
                from openpyxl import load_workbook
                wb = load_workbook(path)
                ws = wb[chk.get("sheet")] if chk.get("sheet") else wb.active
                actual = ws[chk["cell"]].value
                if actual != chk["equals"]:
                    problems.append(f"{path.name}:{chk['cell']} expected {chk['equals']!r} got {actual!r}")
            elif kind == "docx_has_comments":
                with zipfile.ZipFile(path) as z:
                    parts = [n for n in z.namelist() if "comments" in n.lower()]
                if not parts:
                    problems.append(f"{path.name}: no comment part found (comments not inserted)")
            elif kind == "docx_text":
                from docx import Document
                text = "\n".join(p.text for p in Document(path).paragraphs)
                if str(chk["contains"]) not in text:
                    problems.append(f"{path.name}: text missing {chk['contains']!r}")
            elif kind == "pptx_shape_text":
                from pptx import Presentation
                prs = Presentation(path)
                slide = prs.slides[int(chk.get("slide", 0))]
                shape = slide.shapes[int(chk.get("shape", 0))]
                text = shape.text_frame.text if shape.has_text_frame else ""
                if str(chk["contains"]) not in text:
                    problems.append(f"{path.name}: slide{chk.get('slide',0)} shape{chk.get('shape',0)} "
                                    f"missing {chk['contains']!r} (got {text[:60]!r})")
            elif kind == "pdf_pages":
                from pypdf import PdfReader
                n = len(PdfReader(str(path)).pages)
                if n != int(chk["equals"]):
                    problems.append(f"{path.name}: expected {chk['equals']} pages, got {n}")
        except Exception as exc:  # noqa: BLE001
            problems.append(f"content-check error ({kind}) on {path.name}: {exc}")
    return problems


def check_expectations(case: dict, payload: dict, out: Path) -> list[str]:
    """按 expect 校验结果，返回问题列表（空表示通过）。"""
    problems = []
    expect = case.get("expect", {})

    if "ok" in expect:
        want = bool(expect["ok"])
        got = bool(payload.get("ok"))
        # 断言类工具（check_pdf / verify 等）以 ok 表达通过与否
        if want != got:
            err = payload.get("error") or {}
            detail = err.get("message", "")
            problems.append(f"ok expected {want} but got {got}"
                            + (f" :: {detail[:300]}" if detail else ""))

    for path_tpl in expect.get("files", []):
        path = Path(path_tpl.replace("{out}", str(out)))
        if not path.exists():
            problems.append(f"missing output file: {path}")
        elif path.stat().st_size == 0:
            problems.append(f"empty output file: {path}")

    for key in expect.get("data_has", []):
        data = payload.get("data")
        if not isinstance(data, dict) or key not in data:
            problems.append(f"data missing key: {key}")

    if expect.get("verify"):
        problems.extend(_verify_content(expect["verify"], out))

    return problems


def skipped_by_capability(case: dict) -> str | None:
    """用例需要的系统工具缺失时返回原因。"""
    for tool in case.get("needs", []):
        if not find_tool(tool):
            return f"{tool} unavailable ({missing_tool_hint(tool)})"
    return None


def status_icon(state: str) -> str:
    return {"PASS": "✅", "FAIL": "❌", "SKIP": "⏭", "BLOCKED": "⛔"}.get(state, "?")


def main() -> int:
    configure_stdio()
    p = argparse.ArgumentParser(description="Run the four-tab Office standard test suite.")
    p.add_argument("--cases", default=str(HERE / "cases.json"), help="path to cases.json")
    p.add_argument("--tab", default=None, choices=sorted(TAB_LABEL), help="only run one tab")
    p.add_argument("--filter", default=None, help="only run cases whose id contains this string")
    p.add_argument("--out", default=None, help="output dir for artifacts")
    p.add_argument("--json-report", default=None, help="write a JSON report to this path")
    p.add_argument("--keep", action="store_true", help="keep artifacts (default: keep)")
    args = p.parse_args()

    spec = json.loads(Path(args.cases).read_text(encoding="utf-8"))
    cases = spec["cases"]
    if args.tab:
        cases = [c for c in cases if c.get("tab") == args.tab]
    if args.filter:
        cases = [c for c in cases if args.filter in c["id"]]

    out = Path(args.out) if args.out else Path(f"/tmp/office-suite-{time.strftime('%Y%m%d-%H%M%S')}")
    (out / "_inline").mkdir(parents=True, exist_ok=True)
    print(f"[SUITE] {spec.get('name')} v{spec.get('version')}")
    print(f"[SUITE] cases={len(cases)} out={out}")
    print(f"[SUITE] cli={CLI}")
    print()

    results: list[dict] = []
    state_by_id: dict[str, str] = {}
    t0 = time.monotonic()

    for case in cases:
        cid, tab, title = case["id"], case.get("tab", "-"), case.get("title", "")
        # 前置失败则跳过，避免级联误报
        blocked = [d for d in case.get("depends_on", []) if state_by_id.get(d) != "PASS"]
        if blocked:
            state_by_id[cid] = "BLOCKED"
            results.append({"id": cid, "tab": tab, "title": title, "state": "BLOCKED",
                            "reason": f"dependency not passed: {', '.join(blocked)}"})
            print(f"{status_icon('BLOCKED')} [{cid}] {title}  (blocked: {', '.join(blocked)})")
            continue

        reason = skipped_by_capability(case)
        if reason:
            state_by_id[cid] = "SKIP"
            results.append({"id": cid, "tab": tab, "title": title, "state": "SKIP", "reason": reason})
            print(f"{status_icon('SKIP')} [{cid}] {title}  (skip: {reason})")
            continue

        params = resolve(case.get("params", {}), out)
        params = _prepare_inline_files(case["tool"], params, out)
        try:
            payload, elapsed = run_cli(case["tool"], params)
        except subprocess.TimeoutExpired:
            state_by_id[cid] = "FAIL"
            results.append({"id": cid, "tab": tab, "title": title, "state": "FAIL",
                            "reason": "timeout"})
            print(f"{status_icon('FAIL')} [{cid}] {title}  (timeout)")
            continue

        problems = check_expectations(case, payload, out)
        state = "PASS" if not problems else "FAIL"
        state_by_id[cid] = state
        results.append({"id": cid, "tab": tab, "title": title, "state": state,
                        "tool": case["tool"], "elapsed": round(elapsed, 2),
                        "problems": problems,
                        "params": params,
                        "response": payload if state == "FAIL" else {"ok": payload.get("ok")}})
        mark = status_icon(state)
        print(f"{mark} [{cid}] {title}  ({elapsed:.2f}s)")
        for prob in problems:
            print(f"      - {prob}")

    total = time.monotonic() - t0
    print()
    print("=" * 72)
    print("按 tab 汇总")
    print("=" * 72)
    for tab in TAB_LABEL:
        rows = [r for r in results if r["tab"] == tab]
        if not rows:
            continue
        counts = {s: sum(1 for r in rows if r["state"] == s) for s in ("PASS", "FAIL", "SKIP", "BLOCKED")}
        print(f"{TAB_ICON[tab]} {TAB_LABEL[tab]:<18} "
              f"PASS {counts['PASS']:>2}  FAIL {counts['FAIL']:>2}  "
              f"SKIP {counts['SKIP']:>2}  BLOCKED {counts['BLOCKED']:>2}")

    summary = {s: sum(1 for r in results if r["state"] == s) for s in ("PASS", "FAIL", "SKIP", "BLOCKED")}
    print("-" * 72)
    print(f"合计: PASS {summary['PASS']} / FAIL {summary['FAIL']} / "
          f"SKIP {summary['SKIP']} / BLOCKED {summary['BLOCKED']}  "
          f"（{total:.1f}s）")

    failures = [r for r in results if r["state"] == "FAIL"]
    if failures:
        print()
        print("失败用例：")
        for r in failures:
            print(f"  - {r['id']}: {r['title']}")
            for prob in r.get("problems", []):
                print(f"      {prob}")

    report = {"suite": spec.get("name"), "version": spec.get("version"),
              "out_dir": str(out), "elapsed_seconds": round(total, 2),
              "summary": summary, "results": results}
    if args.json_report:
        Path(args.json_report).write_text(json.dumps(report, ensure_ascii=False, indent=2),
                                          encoding="utf-8")
        print(f"\n[REPORT] {args.json_report}")
    print(f"[ARTIFACTS] {out}")
    return 0 if not failures and summary["BLOCKED"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
