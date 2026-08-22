#!/usr/bin/env python3
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PY = os.environ.get("OFFICE_PYTHON", sys.executable)
sys.path.insert(0, str(ROOT))

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from scripts.quality import check_pdf


class V015RegressionTest(unittest.TestCase):
    def run_script(self, rel, *args):
        cp = subprocess.run([PY, str(ROOT / rel), *map(str, args)], text=True, capture_output=True)
        self.assertEqual(cp.returncode, 0, cp.stdout + cp.stderr)
        return cp

    def test_docx_inspect_deep_exposes_real_formatting_structure(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td); src = td / "dirty.docx"
            d = Document()
            p = d.add_paragraph()
            r1 = p.add_run("中文A"); r1.font.name = "Arial"; r1.font.size = Pt(10); r1.font.bold = True
            r1._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), "宋体")
            r2 = p.add_run("中文B"); r2.font.size = Pt(16); r2.font.color.rgb = RGBColor(255, 0, 0)
            p.paragraph_format.left_indent = Cm(-0.5)
            d.sections[0].header.paragraphs[0].text = "页眉"
            d.sections[0].footer.paragraphs[0].text = "页脚"
            t = d.add_table(rows=2, cols=3)
            for c, value in zip(t.rows[0].cells, ["A", "B", "C"]): c.text = value
            t.cell(1, 1).merge(t.cell(1, 2)).text = "merged"
            t.cell(0, 0).add_table(rows=1, cols=1).cell(0, 0).text = "nested"
            d.save(src)
            cp = self.run_script("scripts/docx/inspect.py", src, "--deep")
            out = json.loads(cp.stdout)
            para = out["paragraphs"][0]
            self.assertIn("mixed_run_formatting", para.get("warnings", []))
            self.assertIn("negative_left_indent", para.get("warnings", []))
            self.assertEqual(para["runs"][0]["fonts"]["eastAsia"], "宋体")
            self.assertEqual(out["section_detail"][0]["header"], ["页眉"])
            self.assertEqual(out["section_detail"][0]["footer"], ["页脚"])
            self.assertGreaterEqual(out["tables"][0]["nested_table_count"], 1)
            self.assertTrue(any(c["grid_span"] >= 2 for row in out["tables"][0]["cells"] for c in row))

    def test_docx_edit_atomic_layout_fonts_section_header_footer_and_page_field(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td); src = td / "in.docx"; out = td / "out.docx"; ops = td / "ops.json"
            d = Document(); d.add_paragraph("正文"); d.save(src)
            spec = [
                {"op":"set_fonts","target":"paragraph","paragraph":0,"ascii_font":"Arial","hansi_font":"Arial","east_asia_font":"微软雅黑","size_pt":11},
                {"op":"first_line_chars","paragraph":0,"chars":2,"fallback_twips":480},
                {"op":"set_section","section":0,"orientation":"landscape","top_cm":1.8,"bottom_cm":1.8,"header_linked_to_previous":False,"footer_linked_to_previous":False},
                {"op":"set_header_text","section":0,"text":"统一页眉"},
                {"op":"add_page_field","section":0,"location":"footer","clear":True,"prefix":"第","suffix":"页","align":"center"},
                {"op":"add_table","rows":[["需求项","说明","备注"],["A","B","C"]],"merges":[[1,1,1,2]],"widths_cm":[4.6,7.0,3.0]},
            ]
            ops.write_text(json.dumps(spec, ensure_ascii=False), encoding="utf-8")
            self.run_script("scripts/docx/edit.py", src, ops, out)
            d = Document(out)
            rpr = d.paragraphs[0].runs[0]._element.get_or_add_rPr(); rf = rpr.find(qn("w:rFonts"))
            self.assertEqual(rf.get(qn("w:eastAsia")), "微软雅黑")
            ind = d.paragraphs[0]._p.get_or_add_pPr().find(qn("w:ind"))
            self.assertEqual(ind.get(qn("w:firstLineChars")), "200")
            self.assertEqual(d.sections[0].orientation, WD_ORIENT.LANDSCAPE)
            self.assertGreater(d.sections[0].page_width, d.sections[0].page_height)
            self.assertEqual(d.sections[0].header.paragraphs[0].text, "统一页眉")
            footer_xml = d.sections[0].footer._element.xml
            self.assertIn("PAGE", footer_xml)
            table = d.tables[0]
            grid = table._tbl.find(qn("w:tblGrid"))
            self.assertEqual(len(grid.findall(qn("w:gridCol"))), 3)
            widths = [int(c.get(qn("w:w"))) for c in grid.findall(qn("w:gridCol"))]
            self.assertEqual(widths, [int(round(x * 567)) for x in (4.6,7.0,3.0)])
            merged_tc = table.rows[1].cells[1]._tc
            gs = merged_tc.tcPr.find(qn("w:gridSpan"))
            self.assertIsNotNone(gs); self.assertEqual(gs.get(qn("w:val")), "2")

    def test_docx_create_and_format_write_east_asia_fonts(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td); spec = td / "spec.json"; created = td / "created.docx"; formatted = td / "formatted.docx"
            spec.write_text(json.dumps({"body_font":"Arial","east_asia_font":"微软雅黑","content":[{"type":"paragraph","text":"中文正文"}]}, ensure_ascii=False), encoding="utf-8")
            self.run_script("scripts/docx/create.py", spec, created)
            d = Document(created); rf = d.styles["Normal"]._element.rPr.find(qn("w:rFonts"))
            self.assertEqual(rf.get(qn("w:eastAsia")), "微软雅黑")
            self.run_script("scripts/docx/format.py", created, formatted, "--body-font", "Noto Sans CJK SC", "--heading-font", "Noto Sans CJK SC")
            d = Document(formatted); rf = d.styles["Normal"]._element.rPr.find(qn("w:rFonts"))
            self.assertEqual(rf.get(qn("w:eastAsia")), "Noto Sans CJK SC")

    def test_check_pdf_whitespace_normalization_avoids_field_false_negative(self):
        with tempfile.TemporaryDirectory() as td:
            pdf = Path(td) / "field.pdf"
            c = canvas.Canvas(str(pdf), pagesize=A4); c.drawString(72, 700, "Page 1"); c.save()
            class Args: pass
            a = Args(); a.expect_pages=None; a.max_pages=None; a.expect_text="Page1"; a.no_blank=False; a.min_chars=None; a.bbox_margin=None
            result = check_pdf.run_checks(str(pdf), a)
            self.assertTrue(result["ok"], result)
            self.assertEqual(result["checks"]["text_presence"]["matching"], "whitespace-normalized")

    @unittest.skipUnless(shutil.which("pdftotext"), "pdftotext is required for bbox regression")
    def test_check_pdf_bbox_margin_positive_and_negative(self):
        with tempfile.TemporaryDirectory() as td:
            pdf = Path(td) / "bbox.pdf"
            c = canvas.Canvas(str(pdf), pagesize=A4); c.drawString(72, 700, "inside"); c.save()
            ok = check_pdf.bbox_margin_check(str(pdf), "50")
            bad = check_pdf.bbox_margin_check(str(pdf), "100")
            self.assertTrue(ok["pass"], ok)
            self.assertFalse(bad["pass"], bad)
            self.assertTrue(any("left" in v["sides"] for v in bad["violations"]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
