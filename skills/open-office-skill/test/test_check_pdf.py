#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""check_pdf.py 自动质量断言单元测试（使用真实生成的 PDF，不依赖网络）。

运行方式（需 runtime 环境）：
    office-run test/test_check_pdf.py
"""
import sys
import tempfile
import unittest
from pathlib import Path

# 注入 runtime 并导入被测模块
_skill = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_skill))
_runtime = Path.home() / ".sandbox-agent" / "runtime" / "open-office-skill" / "python"
if _runtime.is_dir():
    sys.path.insert(0, str(_runtime))

from scripts.quality import check_pdf  # noqa: E402
from reportlab.pdfgen import canvas  # noqa: E402
from reportlab.lib.pagesizes import A4  # noqa: E402


class TestCheckPdf(unittest.TestCase):
    """对 check_pdf.run_checks 的断言行为验证。"""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.dir = Path(cls.tmp.name)
        # 3 页 PDF：第 1、3 页有英文文本，第 2 页空白
        cls.pdf = cls.dir / "sample.pdf"
        c = canvas.Canvas(str(cls.pdf), pagesize=A4)
        c.drawString(72, 700, "Report title")
        c.drawString(72, 680, "total 101")
        c.showPage()
        c.showPage()  # 空白页
        c.drawString(72, 700, "Conclusion page")
        c.save()

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def _run(self, **kwargs):
        class Args:
            pass
        a = Args()
        a.input = str(self.pdf)
        a.expect_pages = kwargs.get("expect_pages")
        a.max_pages = kwargs.get("max_pages")
        a.expect_text = kwargs.get("expect_text")
        a.no_blank = kwargs.get("no_blank", False)
        a.min_chars = kwargs.get("min_chars")
        return check_pdf.run_checks(a.input, a)

    def test_pages_exact_match(self):
        r = self._run(expect_pages=3)
        self.assertTrue(r["ok"])
        self.assertEqual(r["pages"], 3)

    def test_pages_mismatch_fails(self):
        r = self._run(expect_pages=5)
        self.assertFalse(r["ok"])
        self.assertFalse(r["checks"]["pages"]["pass"])

    def test_max_pages(self):
        self.assertTrue(self._run(max_pages=5)["ok"])
        self.assertFalse(self._run(max_pages=2)["ok"])

    def test_text_presence_found(self):
        r = self._run(expect_text="Report title,total")
        self.assertTrue(r["ok"])
        self.assertEqual(r["checks"]["text_presence"]["missing"], [])

    def test_text_presence_missing_fails(self):
        r = self._run(expect_text="Report title,GHOST_KEYWORD")
        self.assertFalse(r["ok"])
        self.assertIn("GHOST_KEYWORD", r["checks"]["text_presence"]["missing"])

    def test_blank_page_detected(self):
        r = self._run(no_blank=True)
        self.assertFalse(r["ok"])
        self.assertEqual(r["checks"]["blank_pages"]["blank_pages"], [2])

    def test_min_chars_flags_blank(self):
        r = self._run(min_chars=10)
        self.assertFalse(r["ok"])
        self.assertIn(2, r["checks"]["min_chars"]["low_pages"])

    def test_no_assertions_pass(self):
        r = self._run()
        self.assertTrue(r["ok"])
        self.assertEqual(r["checks"], {})

    def test_blank_page_helper(self):
        self.assertTrue(check_pdf.blank_page("   \n  "))
        self.assertFalse(check_pdf.blank_page("text"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
