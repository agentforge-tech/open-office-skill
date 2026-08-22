#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""init_adaptive.py 核心逻辑单元测试（不依赖网络、不实际安装）。"""
import sys
import os
import unittest
from pathlib import Path
from unittest import mock

SKILL = Path("/home/sandbox/.sandbox-agent/skills/open-office-skill")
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
        self.tmp = Path(mock.patch("tempfile.mkdtemp").start() or "/tmp")
        # 构造一个假的 wheels 目录结构
        self.wheels = Path("/tmp/__test_wheels__")
        (self.wheels / "any").mkdir(parents=True, exist_ok=True)
        (self.wheels / "arm64").mkdir(parents=True, exist_ok=True)
        (self.wheels / "amd64").mkdir(parents=True, exist_ok=True)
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
            (self.wheels / "arm64" / fn).write_bytes(b"x")
        for fn in files_amd:
            (self.wheels / "amd64" / fn).write_bytes(b"x")
        self.orig_wheels = ia.WHEELS_DIR
        ia.WHEELS_DIR = self.wheels

    def tearDown(self):
        ia.WHEELS_DIR = self.orig_wheels
        import shutil
        shutil.rmtree(self.wheels, ignore_errors=True)

    def test_available_arm64(self):
        got = set(ia.available_local_specs("arm64"))
        self.assertIn("openpyxl", got)
        self.assertIn("lxml", got)
        self.assertIn("pillow", got)
        self.assertIn("typing-extensions", got)  # 规范化
        # amd64 专属的 charset-normalizer 不应出现在 arm64
        self.assertNotIn("charset-normalizer", got)

    def test_available_amd64(self):
        got = set(ia.available_local_specs("amd64"))
        self.assertIn("charset-normalizer", got)
        self.assertIn("pillow", got)
        self.assertNotIn("typing_extensions", got)  # 未规范化形式不存在

    def test_available_unknown_arch_only_any(self):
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


if __name__ == "__main__":
    unittest.main(verbosity=2)