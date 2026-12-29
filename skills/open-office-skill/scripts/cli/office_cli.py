#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ags-open-office-skill 统一 CLI 入口。

一个入口、一个 JSON 契约：``--tool`` 选工具，``--params`` 传 JSON 对象。

    python3 scripts/cli/office_cli.py --tool list_tools --params '{}'
    python3 scripts/cli/office_cli.py --tool docx_create --params '{"spec":{...},"output":"a.docx"}'

输出固定为::

    {"ok": true, "tool": "...", "data": {...}, "error": null}

仅在 ``ok=true`` 时读 ``data``；``ok=false`` 时看 ``error``。

设计要点：
- **不重写底层脚本**：本 CLI 只负责参数校验、JSON 落盘与子进程调度，四件套的
  原子能力仍由 ``scripts/{docx,xlsx,pptx,pdf,convert,quality}`` 中的脚本实现，
  避免出现第二套真相。
- **spec/operations/rules 可直接传对象**：传 dict/list 时自动写临时 JSON 文件，
  减少「先手写文件再传路径」的来回。
- **跨平台**：子进程继承当前解释器与 runtime，路径统一用 pathlib，输出 UTF-8。
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

SCRIPTS = Path(__file__).resolve().parents[1]
SKILL_ROOT = SCRIPTS.parent
COMMON = SCRIPTS / "common"
if str(COMMON) not in sys.path:
    sys.path.insert(0, str(COMMON))

from platform_support import (  # noqa: E402
    configure_stdio,
    find_tool,
    interpreter_tag,
    launcher_dir,
    missing_tool_hint,
    os_family,
    path_sep,
    runtime_base,
    runtime_target,
)


# --------------------------------------------------------------------------- #
# 工具表
# --------------------------------------------------------------------------- #
# 结构：tool -> {"script": 相对 scripts 的路径, "pos": 位置参数顺序,
#                "flags": {param: "--flag"}, "json": 允许内联对象的参数名,
#                "needs": 需要的系统工具, "kind": "run" | "assert"}
TOOLS: dict[str, dict[str, Any]] = {
    # ── 环境 ─────────────────────────────────────────────
    "list_tools": {"script": None, "pos": [], "flags": {}},
    "doctor": {"script": None, "pos": [], "flags": {}},
    "quickstart": {"script": None, "pos": [], "flags": {}},

    # ── DOCX ────────────────────────────────────────────
    "docx_create": {"script": "docx/create.py", "pos": ["spec", "output"], "flags": {}, "json": {"spec"}},
    "docx_inspect": {"script": "docx/inspect.py", "pos": ["input"], "flags": {"deep": "--deep", "include_empty": "--include-empty"}},
    "docx_edit": {"script": "docx/edit.py", "pos": ["input", "operations", "output"], "flags": {}, "json": {"operations"}},
    "docx_format": {"script": "docx/format.py", "pos": ["input", "output"],
                    "flags": {"body_font": "--body-font", "heading_font": "--heading-font",
                              "body_size": "--body-size", "margin_cm": "--margin-cm"}},
    "docx_replace": {"script": "docx/replace.py", "pos": ["input", "output", "old", "new"], "flags": {}},
    "docx_retype": {"script": "docx/retype.py", "pos": ["input", "rules", "output"],
                    "flags": {"dry_run": "--dry-run"}, "json": {"rules"}},
    "docx_comment": {"script": "docx/comment.py", "pos": ["input", "spec", "output"],
                     "flags": {"list": "--list", "dry_run": "--dry-run",
                               "author": "--author", "initials": "--initials"}, "json": {"spec"}},

    # ── XLSX ────────────────────────────────────────────
    "xlsx_create": {"script": "xlsx/create.py", "pos": ["input", "output"], "flags": {"sheet": "--sheet"}},
    "xlsx_inspect": {"script": "xlsx/inspect.py", "pos": ["input"], "flags": {"max_rows": "--max-rows"}},
    "xlsx_analyze": {"script": "xlsx/analyze.py", "pos": ["input"],
                     "flags": {"max_categories": "--max-categories",
                               "sample_rows": "--sample-rows", "output": "--output"}},
    "xlsx_edit": {"script": "xlsx/edit.py", "pos": ["input", "operations", "output"], "flags": {}, "json": {"operations"}},
    "xlsx_format": {"script": "xlsx/format.py", "pos": ["input", "output"],
                    "flags": {"header_row": "--header-row", "freeze": "--freeze"}},

    # ── PPTX ────────────────────────────────────────────
    "pptx_create": {"script": "pptx/create.py", "pos": ["spec", "output"], "flags": {}, "json": {"spec"}},
    "pptx_inspect": {"script": "pptx/inspect.py", "pos": ["input"], "flags": {}},
    "pptx_edit": {"script": "pptx/edit.py", "pos": ["input", "operations", "output"], "flags": {}, "json": {"operations"}},
    "pptx_format": {"script": "pptx/format.py", "pos": ["input", "output"],
                    "flags": {"font": "--font", "title_size": "--title-size", "body_size": "--body-size"}},
    "pptx_audit": {"script": "pptx/audit.py", "pos": ["input"],
                   "flags": {"overlap_ratio": "--overlap-ratio", "safe_margin_ratio": "--safe-margin-ratio"},
                   "kind": "assert"},

    # ── PDF ─────────────────────────────────────────────
    "pdf_create": {"script": "pdf/create.py", "pos": ["spec", "output"], "flags": {}, "json": {"spec"}},
    "pdf_inspect": {"script": "pdf/inspect.py", "pos": ["input"], "flags": {"text_limit": "--text-limit"}},
    "pdf_merge": {"script": "pdf/merge.py", "pos": ["output", "inputs"], "flags": {}, "variadic": "inputs"},
    "pdf_split": {"script": "pdf/split.py", "pos": ["input", "outdir"], "flags": {}},
    "pdf_stamp": {"script": "pdf/stamp.py", "pos": ["input", "output"],
                  "flags": {"watermark": "--watermark", "page_numbers": "--page-numbers"}},

    # ── 转换 / 渲染 ──────────────────────────────────────
    "convert_office": {"script": "convert/office_convert.py", "pos": ["input"],
                       "flags": {"to": "--to", "outdir": "--outdir", "on_conflict": "--on-conflict"},
                       "required": ["to"], "needs": ["soffice"]},
    "convert_pandoc": {"script": "convert/pandoc_convert.py", "pos": ["input", "output"],
                       "flags": {"from_format": "--from-format", "to_format": "--to-format",
                                 "standalone": "--standalone"}, "needs": ["pandoc"]},
    "render_pdf": {"script": "convert/render_pdf.py", "pos": ["input"],
                   "flags": {"outdir": "--outdir", "dpi": "--dpi"}, "required": ["outdir"],
                   "needs": ["pdftoppm"]},

    # ── 质量 ────────────────────────────────────────────
    "check_pdf": {"script": "quality/check_pdf.py", "pos": ["input"],
                  "flags": {"expect_pages": "--expect-pages", "max_pages": "--max-pages",
                            "expect_text": "--expect-text", "no_blank": "--no-blank",
                            "min_chars": "--min-chars", "bbox_margin": "--bbox-margin"},
                  "kind": "assert"},
    "compare_docs": {"script": "quality/compare_docs.py", "pos": ["source", "target"],
                     "flags": {"min_similarity": "--min-similarity",
                               "min_source_coverage": "--min-source-coverage",
                               "ignore_regex": "--ignore-regex", "max_missing": "--max-missing"},
                     "kind": "assert"},
    "layout_consistency": {"script": "quality/layout_consistency.py", "pos": ["input"],
                           "flags": {"ignore_heading_keep": "--ignore-heading-keep",
                                     "min_group_size": "--min-group-size"}, "kind": "assert"},
    "render_audit": {"script": "quality/render_audit.py", "pos": ["input"],
                     "flags": {"max_bottom": "--max-bottom", "max_right": "--max-right",
                               "min_top": "--min-top", "min_left": "--min-left",
                               "tolerance": "--tolerance", "dpi": "--dpi",
                               "background": "--background"}, "kind": "assert"},
    "render_review": {"script": "quality/render_review.py", "pos": ["input", "outdir"],
                      "flags": {"dpi": "--dpi", "json": "--json"}, "required": ["outdir"],
                      "needs": ["soffice", "pdftoppm"]},
    "verify": {"script": "quality/verify.py", "pos": ["input"],
               "flags": {"expect_text": "--expect-text", "no_blank": "--no-blank",
                         "min_chars": "--min-chars", "max_bottom": "--max-bottom",
                         "max_right": "--max-right", "min_top": "--min-top",
                         "min_left": "--min-left", "tolerance": "--tolerance", "dpi": "--dpi",
                         "background": "--background", "overlap_ratio": "--overlap-ratio",
                         "safe_margin_ratio": "--safe-margin-ratio",
                         "artifacts_dir": "--artifacts-dir"},
               "kind": "assert", "needs": ["soffice", "pdftoppm"]},
}


# --------------------------------------------------------------------------- #
# 命令行兼容
# --------------------------------------------------------------------------- #
def _normalize_cli_params(raw: str) -> str:
    """兼容 Windows cmd / PowerShell 原样传入的 shell 引号。

    POSIX shell 会先吃掉单引号，Python 收到的是 ``{}``；而 cmd/PowerShell 不做
    单引号剥离，文档里的 ``--params '{}'`` 会原样传成 ``'{}'``（甚至外层双引号
    也被保留），直接 ``json.loads`` 会报 ``Expecting value``。这里只剥离成对的
    外层引号，不改动 JSON 内部内容。
    """
    text = (raw or "").strip()
    for quote in ("'", '"'):
        if len(text) >= 2 and text[0] == quote and text[-1] == quote:
            text = text[1:-1].strip()
            break
    return text or "{}"


def _params_literal(body: str = "{}") -> str:
    """按当前平台生成可直接复制的 ``--params`` 参数（POSIX 单引号 / Windows 双引号）。"""
    if os_family() == "windows":
        return '"' + body.replace('"', '\\"') + '"'
    return "'" + body.replace("'", "'\\''") + "'"


# --------------------------------------------------------------------------- #
# 响应
# --------------------------------------------------------------------------- #
def _envelope(tool: str, data: Any = None, *, ok: bool = True, error: dict | None = None) -> dict:
    return {"ok": bool(ok), "tool": tool, "data": data, "error": error}


def _emit(payload: dict, pretty: bool) -> None:
    print(json.dumps(payload, ensure_ascii=False, indent=2 if pretty else None))


def _fail(tool: str, error_type: str, message: str, **extra) -> dict:
    return _envelope(tool, None, ok=False,
                     error={"type": error_type, "message": message, **extra})


# --------------------------------------------------------------------------- #
# 参数装配
# --------------------------------------------------------------------------- #
class _TempFiles:
    """内联 JSON 对象落盘后的临时文件管理。"""

    def __init__(self) -> None:
        self._dir = tempfile.mkdtemp(prefix="office-cli-")

    def write(self, name: str, payload: Any) -> str:
        path = Path(self._dir) / f"{name}.json"
        path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
        return str(path)

    def cleanup(self) -> None:
        import shutil
        shutil.rmtree(self._dir, ignore_errors=True)


def _bool_flag(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return bool(value)
    if isinstance(value, str):
        return value.strip().lower() in ("1", "true", "yes", "y")
    return False


def build_argv(tool: str, spec: dict, params: dict, tmp: _TempFiles) -> tuple[list[str] | None, dict | None]:
    """把 params 装配成底层脚本的命令行。返回 (argv, error)。"""
    pos_names = spec.get("pos", [])
    flag_map: dict[str, str] = spec.get("flags", {})
    json_params: set[str] = spec.get("json", set())
    variadic = spec.get("variadic")

    # 必填校验
    for name in spec.get("required", []):
        if params.get(name) in (None, "", []):
            return None, {"type": "missing_param", "message": f"missing required param: {name}"}

    # 未知参数提示（避免拼错字段被静默忽略）
    known = set(pos_names) | set(flag_map)
    unknown = [k for k in params if k not in known]
    if unknown:
        return None, {"type": "unknown_param",
                      "message": f"unknown param(s): {', '.join(sorted(unknown))}",
                      "allowed": sorted(known)}

    argv: list[str] = []
    missing_pos: list[str] = []

    for name in pos_names:
        value = params.get(name)
        if name == variadic:
            continue
        if value is None or value == "":
            missing_pos.append(name)
            continue
        if name in json_params and isinstance(value, (dict, list)):
            value = tmp.write(name, value)
        argv.append(str(value))

    # 位置参数缺失只允许出现在末尾（可选尾参，如 docx_comment 的 spec/output）
    if missing_pos:
        first = missing_pos[0]
        later_required = [n for n in pos_names[pos_names.index(first) + 1:]
                          if n != variadic and params.get(n) not in (None, "")]
        if later_required:
            return None, {"type": "missing_param",
                          "message": f"missing required param: {first}"}

    if variadic:
        values = params.get(variadic) or []
        if isinstance(values, str):
            values = [values]
        argv.extend(str(v) for v in values)

    for name, flag in flag_map.items():
        value = params.get(name)
        if value is None or value == "":
            continue
        if isinstance(value, bool):
            if value:
                argv.append(flag)
            continue
        if isinstance(value, (list, tuple)):
            for item in value:
                argv.extend([flag, str(item)])
            continue
        argv.extend([flag, str(value)])

    return argv, None


# --------------------------------------------------------------------------- #
# 执行
# --------------------------------------------------------------------------- #
def _python_env() -> dict[str, str]:
    env = os.environ.copy()
    extra = [str(p) for p in (runtime_target(), runtime_base() / "python") if p.is_dir()]
    if extra:
        current = env.get("PYTHONPATH", "")
        parts = extra + ([current] if current else [])
        env["PYTHONPATH"] = path_sep().join(parts)
    env.setdefault("PYTHONIOENCODING", "utf-8")
    return env


def _parse_stdout(text: str) -> Any:
    """尝试把脚本 stdout 解析为 JSON；失败则原样返回文本。"""
    text = (text or "").strip()
    if not text:
        return None
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return {"raw_output": text}


def run_tool(tool: str, params: dict, *, pretty: bool = False, timeout: int = 600) -> dict:
    spec = TOOLS[tool]

    # 虚拟工具
    if tool == "list_tools":
        return _envelope(tool, {"count": len(TOOLS),
                                "tools": {k: {"script": v.get("script"),
                                              "positional": v.get("pos", []),
                                              "flags": sorted(v.get("flags", {})),
                                              "needs": v.get("needs", [])}
                                          for k, v in sorted(TOOLS.items())}})
    if tool == "doctor":
        return _envelope(tool, _doctor())
    if tool == "quickstart":
        return _envelope(tool, _quickstart())

    # 系统工具前置检查，缺失时给出可执行的修复建议
    need = spec.get("needs") or []
    missing_tools = {n: missing_tool_hint(n) for n in need if not find_tool(n)}
    if missing_tools:
        return _envelope(tool, {"missing_tools": missing_tools}, ok=False,
                         error={"type": "missing_system_tool",
                                "message": f"required system tool(s) unavailable: {', '.join(missing_tools)}",
                                "hints": missing_tools})

    tmp = _TempFiles()
    try:
        argv, err = build_argv(tool, spec, params, tmp)
        if err:
            return _envelope(tool, None, ok=False, error=err)

        script = SCRIPTS / spec["script"]
        if not script.is_file():
            return _fail(tool, "missing_script", f"script not found: {script}")

        cmd = [sys.executable, str(script)] + argv
        try:
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout,
                                  env=_python_env(), encoding="utf-8", errors="replace")
        except subprocess.TimeoutExpired:
            return _fail(tool, "timeout", f"{tool} exceeded {timeout}s")

        data = _parse_stdout(proc.stdout)
        if proc.returncode != 0:
            detail = (proc.stderr or "").strip()
            return _envelope(tool, data, ok=False,
                             error={"type": "assertion_failed" if spec.get("kind") == "assert" else "tool_failed",
                                    "exit_code": proc.returncode,
                                    "message": detail[-1200:] or "tool exited non-zero"})
        if proc.stderr and proc.stderr.strip():
            # 成功但有告警，保留在 data 中便于排查
            if isinstance(data, dict):
                data.setdefault("stderr", proc.stderr.strip()[-800:])
        return _envelope(tool, data)
    finally:
        tmp.cleanup()


# --------------------------------------------------------------------------- #
# quickstart：给出「最小可执行步骤」
# --------------------------------------------------------------------------- #
def _quickstart() -> dict:
    """根据当前环境给出下一步该做什么，尽量只给一条可复制命令。

    设计目标：无论用户处于哪种状态（什么都没装 / 缺系统工具 / 已就绪），
    都只需要读一段、执行一条命令，不用自己判断该装什么。
    """
    import importlib

    skill_root = SCRIPTS.parent
    missing_py = []
    for module in ("docx", "pptx", "openpyxl", "pypdf"):
        try:
            importlib.import_module(module)
        except Exception:
            missing_py.append(module)

    tools = {}
    for name in ("soffice", "pandoc", "pdftoppm"):
        tools[name] = bool(find_tool(name))

    # 生成用户可直接复制的命令：启动器存在就用最简形式
    def _cli_cmd(*args: str) -> str:
        """按环境拼一条可整条复制的 CLI 命令。

        没有启动器时：Windows 用 ``set "PYTHONPATH=..." && python ...``（避免
        ``cmd /c`` 外层引号与参数内引号冲突），POSIX 用前置环境变量写法。
        """
        launcher = _locate_launcher("office-python")
        if launcher:
            return " ".join(["office-python scripts/cli/office_cli.py", *args])
        runtime = runtime_target()
        if os_family() == "windows":
            # 不要用 cmd /c "..." 包整条命令：args 里的 "{}" 会与外层引号冲突导致
            # cmd 提前截断。直接用 set "..." && python ... 整行粘贴即可。
            return " ".join([f'set "PYTHONPATH={runtime}" &&',
                             "python scripts\\cli\\office_cli.py", *args])
        return " ".join([f"PYTHONPATH={runtime} python3 scripts/cli/office_cli.py", *args])

    init_cmd = "py -3 auto/init.py" if os_family() == "windows" else "python3 auto/init.py"
    params_empty = _params_literal("{}")
    bootstrap_cmd = (
        "powershell -ExecutionPolicy Bypass -File auto\\bootstrap.ps1"
        if os_family() == "windows" else "sh auto/bootstrap.sh"
    )

    # 内置 wheel 覆盖的 ABI（用目录里实际文件名判断）
    bundled_abis = set()
    for d in (skill_root / "wheels").glob("*"):
        if d.is_dir():
            for whl in d.glob("*.whl"):
                m = re.search(r"cp(\d{2,3})", whl.name)
                if m:
                    bundled_abis.add(f"cp{m.group(1)}")
    my_abi = f"cp{sys.version_info.major}{sys.version_info.minor}"
    abi_matched = (not bundled_abis) or (my_abi in bundled_abis)

    # 场景 0：解释器版本过低（3.8/3.9）—— 完整四件套装不了，但纯 Python 能力集可用
    if sys.version_info[:2] < (3, 10):
        xlsx_ok = True
        try:
            importlib.import_module("openpyxl")
        except Exception:
            xlsx_ok = False
        return {
            "state": "DEGRADED_PURE_PYTHON" if xlsx_ok else "NEED_DEGRADED_DEPS",
            "headline": (
                "当前 Python 低于 3.10：已启用纯 Python 能力集（Excel/PDF 可用，Word/PPT 不可用）"
                if xlsx_ok else
                "当前 Python 低于 3.10：需要安装纯 Python 能力集（openpyxl/pypdf）"
            ),
            "current_python": f"{sys.version_info.major}.{sys.version_info.minor}",
            "recommended_python": "3.10+（推荐 3.12）",
            "available_now": ["xlsx_*（Excel 读写/格式化/分析）", "pdf_*（PDF 读取/合并）"] if xlsx_ok else [],
            "unavailable": ["docx_*（需要 lxml >= 3.9）", "pptx_*（需要 Pillow >= 3.10）"],
            "minimal_steps": (
                [_cli_cmd("--tool", "doctor", "--params", params_empty)]
                if xlsx_ok else [f"cd {skill_root}", bootstrap_cmd,
                                 _cli_cmd("--tool", "quickstart", "--params", params_empty)]
            ),
            "upgrade_hint": "升级到 Python 3.10+（推荐 3.12）即可解锁完整四件套；"
                            "或直接使用纯 Python 能力集完成 Excel 任务。",
        }

    # 场景 1：Python 依赖缺失 —— 唯一必须先做的事
    if missing_py:
        return {
            "state": "NEED_PYTHON_DEPS",
            "headline": "还需要安装四件套的 Python 依赖",
            "blocked": missing_py,
            "minimal_steps": [
                f"cd {skill_root}",
                bootstrap_cmd,
                _cli_cmd("--tool", "quickstart", "--params", params_empty),
            ],
            "note": "初始化器会优先使用内置 wheel 离线安装，失败才联网；"
                    "若本机 Python 版本与内置包不匹配，会自动切换到合适的版本。",
            "bundled_abis": sorted(bundled_abis),
            "your_python": my_abi,
            "version_matched": abi_matched,
            "if_version_mismatch": None if abi_matched else {
                "problem": f"内置离线包是 {sorted(bundled_abis)}，而你当前是 {my_abi}",
                "option_a": f"直接运行 {init_cmd} —— 会自动找本机匹配版本的解释器",
                "option_b": f"直接联网安装（镜像优先）：{init_cmd} --force-online",
            },
        }

    # 场景 2：Python 依赖齐全，但缺转换/渲染工具
    degraded = [name for name, ok in tools.items() if not ok]
    if degraded:
        hints = [f"{n}: {missing_tool_hint(n)}" for n in degraded]
        # 只有四个格式的读写，无需任何系统工具
        return {
            "state": "CORE_READY",
            "headline": "四件套读写已可用；格式转换/渲染等扩展能力需补系统工具",
            "available_now": ["Word/Excel/PPT/PDF 的创建、检查、精细编辑、格式化"],
            "need_extra_tool_for": {
                "Office↔PDF 转换": "soffice" if not tools["soffice"] else None,
                "PDF→图片渲染 / 边界审计": "pdftoppm" if not tools["pdftoppm"] else None,
                "Markdown 语义转换": "pandoc" if not tools["pandoc"] else None,
            },
            "install_hints": hints,
            "minimal_steps": [
                _cli_cmd("--tool", "doctor", "--params", params_empty),
                _cli_cmd("--tool", "list_tools", "--params", params_empty),
            ],
            "note": "缺系统工具不影响四件套读写；需要转换时再按 hints 安装即可。",
        }

    # 场景 3：全部就绪
    return {
        "state": "READY",
        "headline": "环境完全就绪，可直接开始办公任务",
        "minimal_steps": [
            _cli_cmd("--tool", "list_tools", "--params", params_empty),
            _cli_cmd("--tool", "quickstart", "--params", params_empty),
        ],
        "note": "用 --tool 选能力；不确定用哪个时先跑 list_tools 或看 SKILL.md 的选型要点。",
    }


# --------------------------------------------------------------------------- #
# 内置 wheel 覆盖的 ABI
# --------------------------------------------------------------------------- #
def _locate_launcher(name: str) -> str | None:
    """查找 office-python / office-run 启动器（PATH 与默认安装目录都看）。"""
    found = shutil.which(name)
    if found:
        return found
    bin_dir = launcher_dir()
    for suffix in ("", ".cmd", ".exe"):
        p = bin_dir / f"{name}{suffix}"
        if p.is_file():
            return str(p)
    return None


def _bundled_abis() -> set[str]:
    """内置 wheel 覆盖的 ABI 标签集合（纯 Python 包不计）。

    用于判断「当前解释器能否走完全离线安装」：只有内置包覆盖了当前 ABI，
    才不需要联网。
    """
    abis: set[str] = set()
    for d in (SCRIPTS.parent / "wheels").glob("*"):
        if not d.is_dir():
            continue
        for whl in d.glob("*.whl"):
            m = re.search(r"cp(\d{2,3})", whl.name)
            if m:
                abis.add(f"cp{m.group(1)}")
    return abis


# --------------------------------------------------------------------------- #
# doctor
# --------------------------------------------------------------------------- #
def _doctor() -> dict:
    """环境体检：解释器、runtime、依赖导入、系统工具与能力分级。"""
    runtime_dir = runtime_target()
    rows = []
    import importlib

    for module, dist in (("docx", "python-docx"), ("pptx", "python-pptx"),
                         ("openpyxl", "openpyxl"), ("pypdf", "pypdf"),
                         ("reportlab", "reportlab"), ("PIL", "Pillow"), ("lxml", "lxml")):
        try:
            importlib.import_module(module)
            rows.append({"module": module, "dist": dist, "ok": True})
        except Exception as exc:
            rows.append({"module": module, "dist": dist, "ok": False, "error": str(exc)[:200]})

    tools = {}
    for name in ("soffice", "pandoc", "pdftoppm", "pdfinfo", "pdftotext", "qpdf", "tesseract"):
        path = find_tool(name)
        tools[name] = {"ok": bool(path), "path": path,
                       "hint": None if path else missing_tool_hint(name)}

    core_ok = all(r["ok"] for r in rows if r["module"] in ("docx", "pptx", "openpyxl", "pypdf"))
    degraded = [n for n, v in tools.items() if not v["ok"]]
    status = "READY" if (core_ok and not degraded) else ("CORE_READY" if core_ok else "PYTHON_RUNTIME_INCOMPLETE")
    # 低版本 Python（< 3.10）：Word/PPT 依赖装不了，但 Excel/PDF 纯 Python 能力集可用
    if sys.version_info[:2] < (3, 10) and not core_ok:
        xlsx_ok = all(r["ok"] for r in rows if r["module"] in ("openpyxl", "pypdf"))
        status = "DEGRADED_PURE_PYTHON" if xlsx_ok else "PYTHON_RUNTIME_INCOMPLETE"

    # 推荐版本（与内置离线 wheel 一致）与当前解释器是否匹配
    recommended = "3.12"
    bundled = _bundled_abis()
    my_abi = f"cp{sys.version_info.major}{sys.version_info.minor}"
    offline_ready = (not bundled) or (my_abi in bundled)

    fixes: list[str] = []
    if not core_ok:
        init_cmd = "py -3 auto/init.py" if os_family() == "windows" else "python3 auto/init.py"
        fixes.append(f"{init_cmd} --force-online")
    for name, info in tools.items():
        if not info["ok"] and info["hint"]:
            fixes.append(f"{name}: {info['hint']}")

    return {
        "status": status,
        "platform": os_family(),
        "recommended_python": recommended,
        "current_python": f"{sys.version_info.major}.{sys.version_info.minor}",
        "offline_install_ready": offline_ready,
        "bundled_wheel_abis": sorted(bundled),
        "interpreter": interpreter_tag(),
        "python": sys.executable,
        "runtime_dir": str(runtime_dir),
        "runtime_present": runtime_dir.is_dir(),
        "imports": rows,
        "system_tools": tools,
        "degraded": degraded,
        "suggested_fixes": fixes,
    }


# --------------------------------------------------------------------------- #
# main
# --------------------------------------------------------------------------- #
def main() -> int:
    configure_stdio()
    p = argparse.ArgumentParser(
        description="ags-open-office-skill unified CLI: one entry, one JSON contract.")
    p.add_argument("--tool", required=True, help=f"tool name; see --tool list_tools")
    p.add_argument("--params", default="{}", help="JSON object of tool params")
    p.add_argument("--params-file", default=None, help="read params JSON from a file instead of --params")
    p.add_argument("--pretty", action="store_true", help="pretty-print JSON output")
    p.add_argument("--timeout", type=int, default=600, help="per-tool timeout seconds")
    args = p.parse_args()

    if args.tool not in TOOLS:
        _emit(_fail(args.tool, "unknown_tool",
                    f"unknown tool: {args.tool}",
                    available=sorted(TOOLS)), args.pretty)
        return 2

    try:
        if args.params_file:
            params = json.loads(Path(args.params_file).read_text(encoding="utf-8"))
        else:
            params = json.loads(_normalize_cli_params(args.params))
    except (OSError, json.JSONDecodeError) as exc:
        _emit(_fail(args.tool, "bad_params", f"cannot parse params: {exc}"), args.pretty)
        return 2

    if not isinstance(params, dict):
        _emit(_fail(args.tool, "bad_params", "params must be a JSON object"), args.pretty)
        return 2

    result = run_tool(args.tool, params, pretty=args.pretty, timeout=args.timeout)
    _emit(result, args.pretty)
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
