#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""init_adaptive.py 核心逻辑单元测试（不依赖网络、不实际安装）。"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "auto"))
# 主实现位于 auto/init.py（自适应版）；init_adaptive.py 为兼容薄封装
import init as ia


class TestArchDetect(unittest.TestCase):
    """架构检测与归一化。"""

    def test_known_arches(self):
        cases = {
            "x86_64": "amd64",
            "amd64": "amd64",
            "aarch64": "arm64",
            "arm64": "arm64",
            "riscv64": "riscv64",
            "ppc64le": "ppc64le",
            "s390x": "s390x",
        }
        for machine, expected in cases.items():
            with mock.patch("init.platform.machine", return_value=machine):
                self.assertEqual(ia.detect_arch(), expected, f"machine={machine}")

    def test_unknown_arch(self):
        with mock.patch("init.platform.machine", return_value="mips64"):
            self.assertEqual(ia.detect_arch(), "mips64")
        with mock.patch("init.platform.machine", return_value=""):
            self.assertEqual(ia.detect_arch(), "unknown")

    def test_case_insensitive(self):
        with mock.patch("init.platform.machine", return_value="X86_64"):
            self.assertEqual(ia.detect_arch(), "amd64")


class TestNorm(unittest.TestCase):
    """分发包名规范化。"""

    def test_norm(self):
        self.assertEqual(ia._norm("Pillow"), "pillow")
        self.assertEqual(ia._norm("typing_extensions"), "typing-extensions")
        self.assertEqual(ia._norm("XlsxWriter"), "xlsxwriter")
        self.assertEqual(ia._norm(" python-docx "), "python-docx")


class TestWheelNameParsing(unittest.TestCase):
    """从 wheel 文件名解析分发名。"""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="officetest_"))
        self.addCleanup(__import__("shutil").rmtree, self.tmp, ignore_errors=True)
        # 构造一个假的 wheels 目录结构（平台目录名由 wheel_platform_dir 决定）
        self.wheels = Path("/tmp/__test_wheels__")
        (self.wheels / "any").mkdir(parents=True, exist_ok=True)
        # 只创建一种命名（与 wheel 平台标签一致），测试不依赖运行机器
        for d in ("manylinux-aarch64", "manylinux-x86_64", "macos-arm64", "macos-x86_64"):
            (self.wheels / d).mkdir(parents=True, exist_ok=True)
        files_any = [
            "openpyxl-3.1.5-py2.py3-none-any.whl",
            "python_docx-1.2.0-py3-none-any.whl",
            "typing_extensions-4.16.0-py3-none-any.whl",
            "xlsxwriter-3.2.9-py3-none-any.whl",
        ]
        files_arm = [
            "lxml-6.1.1-cp311-cp311-manylinux_2_26_aarch64.manylinux_2_28_aarch64.whl",
            "pillow-12.3.0-cp311-cp311-manylinux_2_27_aarch64.manylinux_2_28_aarch64.whl",
        ]
        files_amd = [
            "lxml-6.1.1-cp311-cp311-manylinux2014_x86_64.manylinux_2_17_x86_64.whl",
            "pillow-12.3.0-cp311-cp311-manylinux_2_27_x86_64.manylinux_2_28_x86_64.whl",
            "charset_normalizer-3.4.7-cp311-cp311-manylinux2014_x86_64.whl",
        ]
        for fn in files_any:
            (self.wheels / "any" / fn).write_bytes(b"x")
        for fn in files_arm:
            (self.wheels / "manylinux-aarch64" / fn).write_bytes(b"x")
        for fn in files_amd:
            (self.wheels / "manylinux-x86_64" / fn).write_bytes(b"x")
        self.orig_wheels = ia.WHEELS_DIR
        ia.WHEELS_DIR = self.wheels

    def tearDown(self):
        ia.WHEELS_DIR = self.orig_wheels
        import shutil
        shutil.rmtree(self.wheels, ignore_errors=True)

    def test_available_arm64(self):
        with mock.patch("init.wheel_platform_dir", return_value="manylinux-aarch64"):
            got = set(ia.available_local_specs("arm64"))
        self.assertIn("openpyxl", got)
        self.assertIn("lxml", got)
        self.assertIn("pillow", got)
        self.assertIn("typing-extensions", got)  # 规范化
        # amd64 专属的 charset-normalizer 不应出现在 arm64
        self.assertNotIn("charset-normalizer", got)

    def test_available_amd64(self):
        with mock.patch("init.wheel_platform_dir", return_value="manylinux-x86_64"):
            got = set(ia.available_local_specs("amd64"))
        self.assertIn("charset-normalizer", got)
        self.assertIn("pillow", got)
        self.assertNotIn("typing_extensions", got)  # 未规范化形式不存在

    def test_available_unknown_arch_only_any(self):
        with mock.patch("init.wheel_platform_dir", return_value="unknown"):
            got = set(ia.available_local_specs("unknown"))
        self.assertIn("openpyxl", got)
        self.assertNotIn("lxml", got)  # 平台包不覆盖


class TestInstallStrategy(unittest.TestCase):
    """安装策略选择：本地优先、远程兜底。"""

    def test_pip_install_offline_command(self):
        """本地安装应生成 --no-index --find-links 命令且不含 PyPI。"""
        import tempfile, shutil
        with tempfile.TemporaryDirectory() as td:
            for sub in ("any", "arm64"):
                (Path(td) / sub).mkdir()
            with mock.patch("init.WHEELS_DIR", Path(td)):
                with mock.patch("init.PY_TARGET", Path("/tmp/__rt__")):
                    with mock.patch("init.subprocess.run") as mrun:
                        mrun.return_value.returncode = 0
                        mrun.return_value.stdout = "ok"
                        mrun.return_value.stderr = ""
                        ok, _ = ia.install_from_local(["lxml==6.1.1"], "arm64")
                        self.assertTrue(ok)
                        cmd = mrun.call_args[0][0]
                        self.assertIn("--no-index", cmd)
                        self.assertTrue(any(a.startswith("--find-links") for a in cmd))
                        self.assertIn("--target", cmd)

    def test_install_from_local_failure_reports(self):
        """本地安装失败应返回 False。"""
        with mock.patch("init.subprocess.run") as mrun:
            mrun.return_value.returncode = 1
            mrun.return_value.stdout = ""
            mrun.return_value.stderr = "boom"
            ok, info = ia.install_from_local(["lxml==6.1.1"], "arm64")
            self.assertFalse(ok)
            self.assertIn("failed", info)

    def test_install_from_internet_uses_pypi(self):
        with mock.patch("init.subprocess.run") as mrun:
            mrun.return_value.returncode = 0
            mrun.return_value.stdout = ""
            mrun.return_value.stderr = ""
            ok, _ = ia.install_from_internet(["lxml==6.1.1"])
            self.assertTrue(ok)
            cmd = mrun.call_args[0][0]
            self.assertNotIn("--no-index", cmd)
            self.assertNotIn("--find-links", cmd)


class TestLaunchers(unittest.TestCase):
    """install_launchers：生成 office-python / office-run 便捷启动器。"""

    def setUp(self):
        self.tmp = Path("/tmp/__test_launchers__")
        if self.tmp.exists():
            import shutil
            shutil.rmtree(self.tmp, ignore_errors=True)
        self.orig_bin = ia.BIN_DIR
        ia.BIN_DIR = self.tmp
        self.orig_py = ia.PY_TARGET
        ia.PY_TARGET = Path("/tmp/__test_runtime__")

    def tearDown(self):
        ia.BIN_DIR = self.orig_bin
        ia.PY_TARGET = self.orig_py
        import shutil
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_creates_two_launchers(self):
        with mock.patch("init.Path.chmod") as mchmod:
            created = ia.install_launchers()
        self.assertEqual(len(created), 2)
        self.assertEqual(mchmod.call_count, 2, "两个启动器都应被 chmod 为可执行")
        for name in ("office-python", "office-run"):
            p = self.tmp / name
            self.assertTrue(p.exists(), f"{name} 应被创建")
            content = p.read_text(encoding="utf-8")
            self.assertIn("PYTHONPATH=", content)
            self.assertIn("exec", content)

    def test_launcher_contains_runtime_path(self):
        ia.install_launchers()
        content = (self.tmp / "office-python").read_text(encoding="utf-8")
        self.assertIn("/tmp/__test_runtime__", content)

    def test_unwritable_dir_returns_empty(self):
        """目录不可写时静默跳过，不抛异常。"""
        with mock.patch("pathlib.Path.mkdir", side_effect=OSError("denied")):
            created = ia.install_launchers()
        self.assertEqual(created, [])


class TestReportQuickStart(unittest.TestCase):
    """write_report：报告应包含运行时路径与快捷命令指引。"""

    def test_report_contains_runtime_and_launcher_dir(self):
        report = {
            "status": "READY",
            "elapsed_seconds": 1.0,
            "detected_arch": "arm64",
            "install_mode": "none",
            "network_install": False,
            "system": {},
            "python": [],
            "system_missing": [],
            "python_missing": [],
            "python_runtime_mib": 0.0,
            "python_runtime_delta_mib": 0.0,
            "runtime_path": "/tmp/__rt__",
            "launcher_dir": "/tmp/__bin__",
            "launchers": [],
            "wheels_exist": {"any": True, "amd64": True, "arm64": True},
        }
        with tempfile.TemporaryDirectory() as td:
            with mock.patch("init.REPORT_DIR", Path(td)):
                ia.write_report(report)
                md = (Path(td) / "init.md").read_text(encoding="utf-8")
                j = json.loads((Path(td) / "init.json").read_text(encoding="utf-8"))
        self.assertIn("/tmp/__rt__", md)
        self.assertIn("/tmp/__bin__", md)
        self.assertIn("Quick start", md)
        self.assertIn("office-python", md)
        self.assertEqual(j["launcher_dir"], "/tmp/__bin__")


class TestReadyCache(unittest.TestCase):
    """ready 缓存：二次运行提速的失效与命中逻辑。"""

    def setUp(self):
        self.tmp = Path("/tmp/__test_ready_cache__")
        if self.tmp.exists():
            import shutil
            shutil.rmtree(self.tmp, ignore_errors=True)
        self.tmp.mkdir(parents=True)
        self.orig_cache = ia.READY_CACHE
        self.orig_target = ia.PY_TARGET
        self.orig_req = ia.REQ_FILE
        ia.READY_CACHE = self.tmp / ".ready.json"
        ia.PY_TARGET = self.tmp / "python"
        ia.PY_TARGET.mkdir(parents=True)
        # 用假 requirements 文件保证哈希稳定可控
        ia.REQ_FILE = self.tmp / "requirements.txt"
        ia.REQ_FILE.write_text("docx==1.0.0\n", encoding="utf-8")

    def tearDown(self):
        ia.READY_CACHE = self.orig_cache
        ia.PY_TARGET = self.orig_target
        ia.REQ_FILE = self.orig_req
        import shutil
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_req_hash_stable(self):
        h1 = ia.req_hash()
        self.assertEqual(h1, ia.req_hash())  # 同一内容哈希稳定
        # 内容变化则哈希变化
        ia.REQ_FILE.write_text("docx==2.0.0\n", encoding="utf-8")
        self.assertNotEqual(h1, ia.req_hash())

    def test_no_cache_file_returns_none(self):
        self.assertIsNone(ia.ready_cache_valid("arm64"))

    def test_hash_mismatch_invalidates(self):
        ia.write_ready_cache("arm64", [{"name": "docx", "ok": True}])
        ia.REQ_FILE.write_text("docx==9.9.9\n", encoding="utf-8")  # 改 requirements
        self.assertIsNone(ia.ready_cache_valid("arm64"))

    def test_arch_mismatch_invalidates(self):
        ia.write_ready_cache("arm64", [{"name": "docx", "ok": True}])
        self.assertIsNone(ia.ready_cache_valid("amd64"))

    def test_corrupted_cache_returns_none(self):
        ia.READY_CACHE.write_text("{not-json", encoding="utf-8")
        self.assertIsNone(ia.ready_cache_valid("arm64"))

    def test_cache_with_failed_row_invalidates(self):
        ia.write_ready_cache("arm64", [{"name": "docx", "ok": False}])
        self.assertIsNone(ia.ready_cache_valid("arm64"))

    def test_valid_cache_roundtrip(self):
        rows = [{"name": "docx", "expected": "1.0.0", "actual": "1.0.0", "ok": True, "import_ok": True}]
        ia.write_ready_cache("arm64", rows)
        got = ia.ready_cache_valid("arm64")
        self.assertEqual(got, rows)

    def test_missing_runtime_dir_invalidates(self):
        ia.write_ready_cache("arm64", [{"name": "docx", "ok": True}])
        import shutil
        shutil.rmtree(ia.PY_TARGET)  # runtime 目录被删
        self.assertIsNone(ia.ready_cache_valid("arm64"))


if __name__ == "__main__":
    unittest.main(verbosity=2)