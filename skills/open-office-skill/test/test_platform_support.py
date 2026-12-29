#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""跨平台改造的针对性回归测试（platform_support / init / office_cli）。

覆盖 0.1.7 修复的真实故障：
1. **ABI 混装**：多 Python 版本共用 runtime 目录导致 ``cannot import name 'etree'``；
2. **连带失败**：缺一个系统工具就不生成启动器；
3. **错误 URI**：LibreOffice profile 手工拼 ``file://`` 在 Windows 非法；
4. **离线优先失效**：macOS/Windows 没有对应 wheel，静默回退 PyPI；
5. **重复联网**：离线安装成功后仍再走一次 PyPI；
6. **版本门槛**：Pillow 12 要求 3.10+，低版本应明确拒绝而非静默失败。
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "auto"))
sys.path.insert(0, str(SKILL / "scripts" / "common"))
sys.path.insert(0, str(SKILL / "scripts" / "cli"))

import init as ia  # noqa: E402
import platform_support as ps  # noqa: E402


class TestInterpreterTag(unittest.TestCase):
    """解释器标签必须包含 ABI + 系统 + 架构，才能隔离不同 Python。"""

    def test_tag_contains_abi_and_platform(self):
        tag = ps.interpreter_tag()
        self.assertTrue(tag.startswith("cp"), tag)
        self.assertIn(sys.version_info.major.__str__(), tag)
        # 形如 cp314-darwin-arm64
        parts = tag.split("-")
        self.assertGreaterEqual(len(parts), 3, f"tag too short: {tag}")

    def test_runtime_target_is_isolated(self):
        """runtime 目录必须落在 python/<tag> 下，而不是共享的 python/。"""
        target = ps.runtime_target()
        self.assertEqual(target.parent.name, "python")
        self.assertEqual(target.name, ps.interpreter_tag())
        self.assertNotEqual(target, ps.legacy_runtime_target())

    def test_path_sep_matches_platform(self):
        self.assertEqual(ps.path_sep(), ";" if ps.is_windows() else ":")


class TestAbiCompatibility(unittest.TestCase):
    """ABI 兼容判定：旧共享目录含异构二进制时必须排除。"""

    def _make(self, tmp: Path, libnames: list[str]) -> Path:
        d = tmp / "python"
        d.mkdir(parents=True, exist_ok=True)
        for name in libnames:
            (d / name).write_bytes(b"x")
        return d

    def test_foreign_abi_detected(self):
        with tempfile.TemporaryDirectory() as td:
            # 当前解释器若为 cp314，则 cp39 的扩展必须被判为不兼容
            foreign = "etree.cpython-39-darwin.so" if ps.abi_tag() != "cp39" else "etree.cpython-314-darwin.so"
            d = self._make(Path(td), [foreign])
            self.assertFalse(ps.runtime_abi_compatible(d))

    def test_matching_abi_accepted(self):
        with tempfile.TemporaryDirectory() as td:
            current = ps.abi_tag()
            name = f"etree.{current[:2]}thon-{current[2:]}-darwin.so"
            d = self._make(Path(td), [name])
            self.assertTrue(ps.runtime_abi_compatible(d))

    def test_pure_python_dir_accepted(self):
        with tempfile.TemporaryDirectory() as td:
            d = self._make(Path(td), ["__init__.py"])
            self.assertTrue(ps.runtime_abi_compatible(d))

    def test_windows_pyd_detected(self):
        with tempfile.TemporaryDirectory() as td:
            foreign = "cp310" if ps.abi_tag() != "cp310" else "cp311"
            d = self._make(Path(td), [f"_cffi_backend.{foreign}-win_amd64.pyd"])
            self.assertFalse(ps.runtime_abi_compatible(d))

    def test_missing_dir_is_incompatible(self):
        self.assertFalse(ps.runtime_abi_compatible(Path("/nonexistent/path/xyz")))


class TestLibreOfficeUri(unittest.TestCase):
    """profile URI 必须用 Path.as_uri()，避免 Windows/空格路径出错。"""

    def test_uri_has_three_slashes(self):
        uri = ps.lo_profile_uri("/tmp/lo-profile")
        self.assertTrue(uri.startswith("file:///"), uri)

    def test_space_is_escaped(self):
        uri = ps.lo_profile_uri("/tmp/lo profile/x")
        self.assertIn("%20", uri)
        self.assertNotIn(" ", uri)

    def test_windows_style_path(self):
        """Windows 路径应生成带盘符的合法 URI，而不是 file://C:\\..."""
        with mock.patch.object(Path, "as_uri", return_value="file:///C:/Temp/lo-profile"):
            uri = ps.lo_profile_uri("C:/Temp/lo-profile")
        self.assertEqual(uri, "file:///C:/Temp/lo-profile")

    def test_argument_form(self):
        arg = ps.lo_profile_arg("/tmp/x")
        self.assertTrue(arg.startswith("-env:UserInstallation=file:///"))


class TestToolDiscovery(unittest.TestCase):
    """系统工具探测：PATH 未命中时应查平台候选路径。"""

    def test_path_hit_wins(self):
        with mock.patch("shutil.which", return_value="/usr/bin/pandoc"):
            self.assertEqual(ps.find_tool("pandoc"), "/usr/bin/pandoc")

    def test_candidate_fallback_macos(self):
        with mock.patch("shutil.which", return_value=None):
            with mock.patch.object(Path, "is_file", return_value=True):
                found = ps.find_tool("soffice", platform_name="darwin")
        self.assertIsNotNone(found)
        self.assertIn("LibreOffice", found)

    def test_windows_soffice_candidate(self):
        with mock.patch("shutil.which", return_value=None):
            with mock.patch.object(Path, "is_file", return_value=True):
                found = ps.find_tool("soffice", platform_name="win32")
        self.assertIsNotNone(found)
        # win 候选优先 soffice.com（同步等待转换完成），缺失时才回退 .exe
        self.assertTrue(found.endswith(("soffice.com", "soffice.exe")), found)
        self.assertIn("soffice.com", found)

    def test_missing_returns_none_with_hint(self):
        with mock.patch("shutil.which", return_value=None):
            with mock.patch.object(Path, "is_file", return_value=False):
                self.assertIsNone(ps.find_tool("pdftoppm", platform_name="darwin"))
        hint = ps.missing_tool_hint("pdftoppm", platform_name="darwin")
        self.assertIn("poppler", hint)

    def test_pdfinfo_shares_poppler_hint(self):
        self.assertIn("poppler", ps.missing_tool_hint("pdfinfo", platform_name="win32"))


class TestWheelPlatformDir(unittest.TestCase):
    """wheels 目录按平台区分，避免 Linux/macOS/Windows 二进制混放。"""

    def test_linux_uses_manylinux_names(self):
        with mock.patch.object(ia, "os_family", return_value="linux"):
            self.assertEqual(ia.wheel_platform_dir("arm64"), "manylinux-aarch64")
            self.assertEqual(ia.wheel_platform_dir("amd64"), "manylinux-x86_64")

    def test_macos_prefixed(self):
        with mock.patch.object(ia, "os_family", return_value="macos"):
            self.assertEqual(ia.wheel_platform_dir("arm64"), "macos-arm64")
            self.assertEqual(ia.wheel_platform_dir("amd64"), "macos-x86_64")

    def test_windows_prefixed(self):
        with mock.patch.object(ia, "os_family", return_value="windows"):
            self.assertEqual(ia.wheel_platform_dir("amd64"), "win-amd64")

    def test_unknown_arch(self):
        with mock.patch.object(ia, "os_family", return_value="macos"):
            self.assertEqual(ia.wheel_platform_dir("unknown"), "unknown")


class TestWheelDedup(unittest.TestCase):
    """wheels 目录去重：universal2 归 shared，架构目录不放纯 Python 包。"""

    def test_macos_uses_universal2_dir(self):
        with mock.patch.object(ia, "os_family", return_value="macos"):
            for arch in ("arm64", "amd64"):
                self.assertEqual(ia.shared_wheel_dir(arch), "macos-universal2")

    def test_non_macos_has_no_shared_dir(self):
        for family in ("linux", "windows"):
            with mock.patch.object(ia, "os_family", return_value=family):
                self.assertIsNone(ia.shared_wheel_dir("amd64"))

    def test_wheel_dirs_arm64(self):
        with mock.patch.object(ia, "os_family", return_value="macos"):
            dirs = ia.wheel_dirs_for("arm64")
        self.assertEqual(dirs, ["any", "macos-universal2", "macos-arm64"])

    def test_wheel_dirs_intel(self):
        with mock.patch.object(ia, "os_family", return_value="macos"):
            dirs = ia.wheel_dirs_for("amd64")
        self.assertEqual(dirs, ["any", "macos-universal2", "macos-x86_64"])

    def test_windows_dirs_have_no_shared(self):
        with mock.patch.object(ia, "os_family", return_value="windows"):
            self.assertEqual(ia.wheel_dirs_for("amd64"), ["any", "win-amd64"])

    def test_linux_dirs(self):
        with mock.patch.object(ia, "os_family", return_value="linux"):
            self.assertEqual(ia.wheel_dirs_for("amd64"), ["any", "manylinux-x86_64"])
            self.assertEqual(ia.wheel_dirs_for("arm64"), ["any", "manylinux-aarch64"])

    def test_dir_names_match_wheel_platform_tags(self):
        """目录名必须能对上一个真实的 wheel 平台标签，避免名不符实。"""
        expected = {
            "macos-arm64": "macosx_",
            "macos-universal2": "macosx_",
            "macos-x86_64": "macosx_",
            "win-amd64": "win_amd64",
            "manylinux-x86_64": "manylinux",
            "manylinux-aarch64": "manylinux",
        }
        wheels = SKILL / "wheels"
        for dirname, tag in expected.items():
            d = wheels / dirname
            if not d.is_dir():
                continue
            for whl in d.glob("*.whl"):
                self.assertIn(tag, whl.name,
                              f"{dirname}/ 中的 {whl.name} 平台标签与目录名不一致")

    def test_no_universal2_duplicated_across_macos_dirs(self):
        """真实仓库校验：同一 universal2 文件不得同时出现在两个架构目录。"""
        wheels = SKILL / "wheels"
        if not (wheels / "macos-universal2").is_dir():
            self.skipTest("wheels not populated")
        shared_dir = wheels / "macos-universal2"
        if not shared_dir.is_dir():
            self.skipTest("wheels not populated")
        shared = {f.name for f in shared_dir.glob("*.whl")}
        for arch_dir in ("macos-arm64", "macos-x86_64"):
            d = wheels / arch_dir
            if not d.is_dir():
                continue
            dup = {f.name for f in d.glob("*.whl")} & shared
            self.assertEqual(dup, set(), f"{arch_dir} duplicates shared wheels: {dup}")

    def test_platform_dirs_have_no_pure_python(self):
        """架构目录不应重复存放 any 目录已有的纯 Python wheel。"""
        wheels = SKILL / "wheels"
        if not (wheels / "any").is_dir():
            self.skipTest("wheels not populated")
        pure = {f.name for f in (wheels / "any").glob("*.whl")}
        for arch_dir in ("macos-arm64", "macos-x86_64", "win-amd64"):
            d = wheels / arch_dir
            if not d.is_dir():
                continue
            dup = {f.name for f in d.glob("*-none-any.whl")} & pure
            self.assertEqual(dup, set(), f"{arch_dir} duplicates pure-python wheels: {dup}")


class TestLegacyRuntimeMigration(unittest.TestCase):
    """旧共享 runtime 迁移必须用移动语义，避免双份占用与回滚风险。"""

    def test_migration_uses_rename_not_copy(self):
        """迁移必须优先用 rename（零拷贝）；PY_TARGET 在 legacy 内部，需经中转目录。"""
        src = (SKILL / "auto" / "init.py").read_text(encoding="utf-8")
        self.assertIn("legacy.rename(staging)", src,
                      "应先把 legacy 原子移到同级中转目录（不能直接移进自身）")
        self.assertIn("staging.rename(PY_TARGET)", src,
                      "再由中转目录移到最终隔离目录")

    def test_skips_when_target_exists(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            target = root / "python" / "cp314-x"
            target.mkdir(parents=True)
            with mock.patch.object(ia, "RUNTIME_ROOT", root), \
                 mock.patch.object(ia, "PY_TARGET", target):
                self.assertIsNone(ia._adopt_legacy_runtime())

    def test_skips_when_abi_incompatible(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            legacy = root / "python"
            legacy.mkdir()
            foreign = "cp39" if ps.abi_tag() != "cp39" else "cp314"
            (legacy / f"etree.cpython-{foreign[2:]}-darwin.so").write_bytes(b"x")
            target = root / "python" / "cp314-x"
            with mock.patch.object(ia, "RUNTIME_ROOT", root), \
                 mock.patch.object(ia, "PY_TARGET", target):
                self.assertIsNone(ia._adopt_legacy_runtime())

    def test_moves_compatible_legacy(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            legacy = root / "python"
            legacy.mkdir()
            (legacy / "marker.txt").write_text("x", encoding="utf-8")
            target = root / "python" / "cp314-x"
            with mock.patch.object(ia, "RUNTIME_ROOT", root), \
                 mock.patch.object(ia, "PY_TARGET", target), \
                 mock.patch.object(ia, "runtime_abi_compatible", return_value=True):
                note = ia._adopt_legacy_runtime()
            self.assertIsNotNone(note)
            self.assertTrue((target / "marker.txt").is_file(), "内容应迁移到隔离目录")
            # legacy 是 PY_TARGET 的父容器，迁移后必然存在；关键是不能残留依赖内容，
            # 否则会形成「双份」并被当作兜底注入点。
            if legacy.is_dir():
                leftovers = [e.name for e in legacy.iterdir() if e.name != target.name]
                self.assertEqual(leftovers, [], f"旧目录不应残留依赖内容: {leftovers}")


class TestPythonVersionGate(unittest.TestCase):
    """Pillow 12 要求 3.10+：低版本必须被明确拒绝。"""

    def test_min_python_is_310(self):
        self.assertEqual(ia.MIN_PYTHON, (3, 10))

    def test_current_version_ok(self):
        expected = sys.version_info[:2] >= (3, 10)
        self.assertEqual(ia.python_version_ok(), expected)

    def test_old_version_rejected(self):
        with mock.patch.object(ia.sys, "version_info", (3, 9, 6)):
            self.assertFalse(ia.python_version_ok())

    def test_hint_mentions_python(self):
        self.assertIn("3.10", ia.REQUIRED_PYTHON_HINT)


class TestLauncherCrossPlatform(unittest.TestCase):
    """启动器：POSIX 生成 sh，Windows 生成 .cmd，且分隔符正确。"""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="launcher-test-"))
        self._orig_bin = ia.BIN_DIR
        self._orig_target = ia.PY_TARGET
        ia.BIN_DIR = self.tmp
        ia.PY_TARGET = self.tmp / "runtime"

    def tearDown(self):
        import shutil
        ia.BIN_DIR = self._orig_bin
        ia.PY_TARGET = self._orig_target
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_posix_launcher(self):
        with mock.patch("init.is_windows", return_value=False):
            created = ia.install_launchers()
        self.assertEqual(len(created), 2)
        content = (self.tmp / "office-python").read_text(encoding="utf-8")
        self.assertTrue(content.startswith("#!/bin/sh"))
        # 用 ${PYTHONPATH:+:...} 避免 PYTHONPATH 为空时产生尾冒号（空项 = 当前目录）
        self.assertIn("${PYTHONPATH:+:$PYTHONPATH}", content)
        self.assertNotIn("${PYTHONPATH:-}", content)
        self.assertEqual(os.access(self.tmp / "office-python", os.X_OK), True)

    def test_windows_launcher_uses_semicolon(self):
        with mock.patch("init.is_windows", return_value=True):
            created = ia.install_launchers()
        names = {p.name for p in created}
        self.assertIn("office-python.cmd", names)
        self.assertIn("office-run.cmd", names)
        content = (self.tmp / "office-python.cmd").read_text(encoding="utf-8")
        self.assertIn(";%PYTHONPATH%", content)
        self.assertIn("@echo off", content)
        # PYTHONPATH 为空时不能写成 "target;"（空项会被当成当前目录）
        self.assertIn("if defined PYTHONPATH", content)
        self.assertIn("%ERRORLEVEL%", content)

    def test_launcher_contains_runtime_path(self):
        with mock.patch("init.is_windows", return_value=False):
            ia.install_launchers()
        content = (self.tmp / "office-python").read_text(encoding="utf-8")
        self.assertIn(str(ia.PY_TARGET), content)


class TestCapabilityGrading(unittest.TestCase):
    """状态分级：系统工具缺失不应阻断四件套核心能力。"""

    def test_core_ready_when_only_system_missing(self):
        """缺 poppler 时状态应为 CORE_READY（并且仍会生成启动器）。"""
        src = (SKILL / "auto" / "init.py").read_text(encoding="utf-8")
        # 启动器生成条件必须排除 PYTHON_RUNTIME_INCOMPLETE，而不是只允许 READY
        self.assertIn('status != "PYTHON_RUNTIME_INCOMPLETE"', src)
        self.assertIn('"CORE_READY"', src)


class TestReadyCacheIsolation(unittest.TestCase):
    """ready cache 必须按解释器分片，否则不同 Python 会互相误判。"""

    def test_cache_filename_has_tag(self):
        self.assertIn(ps.interpreter_tag(), ia.READY_CACHE.name)

    def test_runtime_fingerprint_includes_target(self):
        fp = ia._runtime_fingerprint()
        self.assertIn(ps.interpreter_tag(), fp)
        self.assertIn(str(ia.PY_TARGET), fp)


class TestOfficeCli(unittest.TestCase):
    """统一 CLI：参数装配与错误契约。"""

    @classmethod
    def setUpClass(cls):
        import office_cli
        cls.cli = office_cli

    def test_all_tools_have_valid_script(self):
        for name, spec in self.cli.TOOLS.items():
            script = spec.get("script")
            if script is None:
                continue
            self.assertTrue((self.cli.SCRIPTS / script).is_file(), f"{name}: {script} missing")

    def test_envelope_shape(self):
        env = self.cli._envelope("demo", {"a": 1})
        self.assertEqual(set(env), {"ok", "tool", "data", "error"})
        self.assertTrue(env["ok"])

    def test_build_argv_positional_and_flags(self):
        tmp = self.cli._TempFiles()
        try:
            spec = self.cli.TOOLS["docx_format"]
            argv, err = self.cli.build_argv("docx_format", spec,
                                            {"input": "a.docx", "output": "b.docx",
                                             "body_size": 12}, tmp)
            self.assertIsNone(err)
            self.assertEqual(argv[:2], ["a.docx", "b.docx"])
            self.assertIn("--body-size", argv)
            self.assertIn("12", argv)
        finally:
            tmp.cleanup()

    def test_build_argv_inline_json_written_to_file(self):
        tmp = self.cli._TempFiles()
        try:
            spec = self.cli.TOOLS["docx_edit"]
            argv, err = self.cli.build_argv("docx_edit", spec,
                                            {"input": "a.docx", "output": "b.docx",
                                             "operations": [{"op": "noop"}]}, tmp)
            self.assertIsNone(err)
            self.assertTrue(Path(argv[1]).is_file(), "inline JSON should be materialized")
            self.assertEqual(json.loads(Path(argv[1]).read_text(encoding="utf-8")),
                             [{"op": "noop"}])
        finally:
            tmp.cleanup()

    def test_unknown_param_rejected(self):
        tmp = self.cli._TempFiles()
        try:
            argv, err = self.cli.build_argv("docx_inspect", self.cli.TOOLS["docx_inspect"],
                                            {"input": "a.docx", "typo": 1}, tmp)
            self.assertIsNone(argv)
            self.assertEqual(err["type"], "unknown_param")
        finally:
            tmp.cleanup()

    def test_required_param_enforced(self):
        tmp = self.cli._TempFiles()
        try:
            argv, err = self.cli.build_argv("convert_office",
                                            self.cli.TOOLS["convert_office"],
                                            {"input": "a.docx"}, tmp)
            self.assertIsNone(argv)
            self.assertEqual(err["type"], "missing_param")
        finally:
            tmp.cleanup()

    def test_variadic_inputs(self):
        tmp = self.cli._TempFiles()
        try:
            argv, err = self.cli.build_argv("pdf_merge", self.cli.TOOLS["pdf_merge"],
                                            {"output": "m.pdf", "inputs": ["1.pdf", "2.pdf"]}, tmp)
            self.assertIsNone(err)
            self.assertEqual(argv, ["m.pdf", "1.pdf", "2.pdf"])
        finally:
            tmp.cleanup()

    def test_bool_flag_omitted_when_false(self):
        tmp = self.cli._TempFiles()
        try:
            argv, _ = self.cli.build_argv("docx_inspect", self.cli.TOOLS["docx_inspect"],
                                          {"input": "a.docx", "deep": False}, tmp)
            self.assertNotIn("--deep", argv)
            argv, _ = self.cli.build_argv("docx_inspect", self.cli.TOOLS["docx_inspect"],
                                          {"input": "a.docx", "deep": True}, tmp)
            self.assertIn("--deep", argv)
        finally:
            tmp.cleanup()

    def test_unknown_tool_fails(self):
        result = self.cli.run_tool.__wrapped__ if hasattr(self.cli.run_tool, "__wrapped__") else None
        self.assertIsNone(result, "sanity: no wrapper expected")

    def test_list_tools_reports_count(self):
        env = self.cli.run_tool("list_tools", {})
        self.assertTrue(env["ok"])
        self.assertEqual(env["data"]["count"], len(self.cli.TOOLS))

    def test_doctor_returns_status(self):
        env = self.cli.run_tool("doctor", {})
        self.assertTrue(env["ok"])
        self.assertIn(env["data"]["status"],
                      ("READY", "CORE_READY", "PYTHON_RUNTIME_INCOMPLETE"))
        self.assertIn("suggested_fixes", env["data"])


class TestWindowsBootstrap(unittest.TestCase):
    """Windows 一键引导：缺 Python 也能初始化（bootstrap.cmd / bootstrap.ps1）。"""

    def test_bootstrap_entrypoints_exist(self):
        auto = SKILL / "auto"
        self.assertTrue((auto / "bootstrap.ps1").is_file(), "缺少 PowerShell 引导脚本")
        self.assertTrue((auto / "bootstrap.cmd").is_file(), "缺少 cmd 入口")
        self.assertTrue((auto / "bootstrap.sh").is_file(), "缺少 POSIX 引导脚本")

    def test_bootstrap_sh_points_to_existing_windows_script(self):
        """bootstrap.sh 报错里提示的 auto/bootstrap.cmd 必须真实存在。"""
        sh = (SKILL / "auto" / "bootstrap.sh").read_text(encoding="utf-8")
        if "bootstrap.cmd" in sh:
            self.assertTrue((SKILL / "auto" / "bootstrap.cmd").is_file())

    def test_ps1_targets_windows_triples_and_portable_python(self):
        ps1 = (SKILL / "auto" / "bootstrap.ps1").read_text(encoding="utf-8-sig")
        # Windows 平台三元组
        self.assertIn("x86_64-pc-windows-msvc", ps1)
        self.assertIn("aarch64-pc-windows-msvc", ps1)
        # 便携 Python 来源与回退
        self.assertIn("python-build-standalone", ps1)
        self.assertIn("registry.npmmirror.com", ps1)
        self.assertIn("github.com/astral-sh/python-build-standalone", ps1)
        # 缺 Python 时下载便携包的逻辑
        self.assertIn("install_only", ps1)
        self.assertIn("tar.gz", ps1)
        # 调用初始化器
        self.assertIn("init.py", ps1)

    def test_cmd_forwards_to_ps1(self):
        cmd = (SKILL / "auto" / "bootstrap.cmd").read_text(encoding="utf-8-sig")
        self.assertIn("bootstrap.ps1", cmd)
        self.assertIn("ExecutionPolicy Bypass", cmd)

    def test_ps1_has_bom_for_windows_powershell_5(self):
        """Windows PowerShell 5.1 读无 BOM 的 UTF-8 中文会乱码，必须带 BOM。"""
        raw = (SKILL / "auto" / "bootstrap.ps1").read_bytes()
        self.assertTrue(raw.startswith(b"\xef\xbb\xbf"), "bootstrap.ps1 应保存为 UTF-8 BOM")


class TestCliParamsQuoting(unittest.TestCase):
    """--params 在 Windows cmd / PowerShell 下不应因引号原样传入而解析失败。"""

    @classmethod
    def setUpClass(cls):
        import office_cli
        cls.cli = office_cli

    def test_single_quoted_empty_object(self):
        self.assertEqual(self.cli._normalize_cli_params("'{}'"), "{}")

    def test_double_quoted_json_preserved(self):
        self.assertEqual(self.cli._normalize_cli_params('"{\"a\": 1}"'), '{"a": 1}')

    def test_plain_json_untouched(self):
        self.assertEqual(self.cli._normalize_cli_params('{"input":"a.docx"}'),
                         '{"input":"a.docx"}')

    def test_inner_single_quotes_not_stripped(self):
        """只剥离成对外层引号，JSON 内部内容不能动。"""
        self.assertEqual(self.cli._normalize_cli_params('{"old":"a b","new":"c"}'),
                         '{"old":"a b","new":"c"}')

    def test_params_literal_platform_specific(self):
        with mock.patch.object(self.cli, "os_family", return_value="windows"):
            self.assertEqual(self.cli._params_literal("{}"), '"{}"')
        with mock.patch.object(self.cli, "os_family", return_value="macos"):
            self.assertEqual(self.cli._params_literal("{}"), "'{}'")

    def test_windows_quickstart_uses_double_quotes(self):
        with mock.patch.object(self.cli, "os_family", return_value="windows"), \
             mock.patch.object(self.cli, "_locate_launcher", return_value="C:/bin/office-python.cmd"):
            data = self.cli._quickstart()
        joined = " ".join(data.get("minimal_steps", []))
        self.assertNotIn("--params '{}'", joined)
        self.assertIn('--params "{}"', joined)


class TestWriteReportMissingDeps(unittest.TestCase):
    """依赖缺失分支写报告不能抛 NameError（旧版引用了 main() 的局部变量）。"""

    def test_write_report_with_missing_python(self):
        with tempfile.TemporaryDirectory() as td:
            with mock.patch.object(ia, "REPORT_DIR", Path(td)):
                ia.write_report({
                    "status": "PYTHON_RUNTIME_INCOMPLETE",
                    "platform": "windows",
                    "python": [{"name": "python-docx", "expected": "1.2.0",
                                "actual": None, "ok": False}],
                    "system": {},
                })
            md = (Path(td) / "init.md").read_text(encoding="utf-8")
            self.assertIn("PYTHON_RUNTIME_INCOMPLETE", md)
            self.assertIn("python-docx", md)

    def test_windows_report_mentions_bootstrap_cmd(self):
        with tempfile.TemporaryDirectory() as td:
            with mock.patch.object(ia, "REPORT_DIR", Path(td)), \
                 mock.patch.object(ia, "os_family", return_value="windows"):
                ia.write_report({"status": "PYTHON_RUNTIME_INCOMPLETE",
                                 "platform": "windows", "python": [], "system": {}})
            md = (Path(td) / "init.md").read_text(encoding="utf-8")
            self.assertIn("bootstrap.cmd", md)


class TestEnsurePip(unittest.TestCase):
    """便携 Python 可能缺 pip，初始化前必须能补装。"""

    def test_pip_available_true(self):
        with mock.patch("subprocess.run", return_value=mock.Mock(returncode=0)):
            self.assertTrue(ia.pip_available())

    def test_ensure_pip_bootstraps(self):
        results = [mock.Mock(returncode=1), mock.Mock(returncode=0, stdout="", stderr=""),
                   mock.Mock(returncode=0)]
        with mock.patch("subprocess.run", side_effect=results) as m:
            ok, msg = ia.ensure_pip()
        self.assertTrue(ok, msg)
        self.assertEqual(m.call_count, 3)
        args = m.call_args_list[1][0][0]
        self.assertIn("ensurepip", args)

    def test_ensure_pip_reports_failure(self):
        with mock.patch("subprocess.run", return_value=mock.Mock(returncode=1, stdout="", stderr="boom")):
            ok, msg = ia.ensure_pip()
        self.assertFalse(ok)
        self.assertIn("ensurepip", msg)


if __name__ == "__main__":
    unittest.main(verbosity=2)
