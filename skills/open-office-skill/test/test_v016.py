#!/usr/bin/env python3
from __future__ import annotations

import importlib.util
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
sys.path.insert(0, str(ROOT / "scripts"))

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor
from pptx import Presentation
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


class V016RegressionTest(unittest.TestCase):
    def run_script(self, rel, *args, expect=0):
        cp = subprocess.run([PY, str(ROOT / rel), *map(str, args)], text=True, capture_output=True)
        self.assertEqual(cp.returncode, expect, cp.stdout + cp.stderr)
        return cp

    def test_retype_role_mapping_dry_run_and_apply_preserve_text(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td); src = td / "in.docx"; out = td / "out.docx"; rules = td / "rules.json"
            d = Document(); p = d.add_paragraph(); r = p.add_run("第一章 总览"); r.font.size = Pt(20); r.font.color.rgb = RGBColor(255,0,0); d.add_paragraph("正文"); d.save(src)
            rules.write_text(json.dumps({"rules":[{"match":{"index":0},"set":{"style":"Heading 1","keep_with_next":True,"clear_direct_formatting":True}}]}, ensure_ascii=False), encoding="utf-8")
            dry = self.run_script("scripts/docx/retype.py", src, rules, "--dry-run")
            payload = json.loads(dry.stdout); self.assertEqual(payload["tool"], "docx.retype"); self.assertTrue(payload["ok"])
            self.assertFalse(out.exists())
            apply = self.run_script("scripts/docx/retype.py", src, rules, out)
            payload = json.loads(apply.stdout); self.assertEqual(payload["result"]["changed_paragraphs"], [0])
            d2 = Document(out); self.assertEqual(d2.paragraphs[0].text, "第一章 总览"); self.assertEqual(d2.paragraphs[0].style.name, "Heading 1")
            self.assertIsNone(d2.paragraphs[0].runs[0].font.size); self.assertIsNone(d2.paragraphs[0].runs[0].font.color.rgb)

    def test_inspect_deep_numbering_diagnostics_and_continuity(self):
        with tempfile.TemporaryDirectory() as td:
            src = Path(td) / "numbered.docx"; d = Document()
            for i, lvl in enumerate((0,2,2)):
                p = d.add_paragraph(f"Item {i}")
                ppr = p._p.get_or_add_pPr(); numpr = OxmlElement("w:numPr")
                ilvl = OxmlElement("w:ilvl"); ilvl.set(qn("w:val"), str(lvl)); numid = OxmlElement("w:numId"); numid.set(qn("w:val"), "42")
                numpr.append(ilvl); numpr.append(numid); ppr.append(numpr)
            d.save(src)
            cp = self.run_script("scripts/docx/inspect.py", src, "--deep")
            data = json.loads(cp.stdout)
            self.assertEqual(data["paragraphs"][0]["numbering"]["num_id"], 42)
            self.assertEqual(data["paragraphs"][0]["numbering"]["continuity"], "new_sequence")
            self.assertEqual(data["paragraphs"][1]["numbering"]["continuity"], "level_changed")
            self.assertIn("numbering_level_jump", data["paragraphs"][1].get("warnings", []))
            self.assertEqual(data["summary"]["numbering_level_jumps"], [1])

    def test_compare_docs_fidelity_same_content_and_changed_content(self):
        compare_mod = load_module("compare_docs_v016", ROOT / "scripts/quality/compare_docs.py")
        with tempfile.TemporaryDirectory() as td:
            td = Path(td); a = td / "a.docx"; b = td / "b.docx"; c = td / "c.docx"; ppt = td / "same.pptx"
            d = Document(); d.add_paragraph("Alpha"); d.add_paragraph("Beta"); d.save(a)
            d2 = Document(a); d2.styles["Normal"].font.size = Pt(13); d2.save(b)
            d3 = Document(a); d3.paragraphs[1].text = "Gamma"; d3.save(c)
            same = compare_mod.compare(str(a), str(b)); changed = compare_mod.compare(str(a), str(c))
            self.assertTrue(same["pass"], same); self.assertFalse(changed["pass"], changed); self.assertGreater(changed["missing_source_units_total"], 0)
            prs = Presentation(); s = prs.slides.add_slide(prs.slide_layouts[6]); t1=s.shapes.add_textbox(0,0,1000000,500000);t1.text="Alpha";t2=s.shapes.add_textbox(0,600000,1000000,500000);t2.text="Beta";prs.save(ppt)
            cross = compare_mod.compare(str(a), str(ppt)); self.assertEqual(cross["source_coverage"], 1.0); self.assertTrue(cross["pass"], cross)

    def test_layout_consistency_detects_style_drift_and_unsafe_heading(self):
        audit_mod = load_module("layout_consistency_v016", ROOT / "scripts/quality/layout_consistency.py")
        with tempfile.TemporaryDirectory() as td:
            src = Path(td)/"drift.docx"; d=Document()
            d.add_paragraph("Body A"); d.add_paragraph("Body B")
            p=d.add_paragraph(); r=p.add_run("Body C"); r.font.size=Pt(20); r.font.color.rgb=RGBColor(255,0,0)
            styles=d.styles; st=styles.add_style("SemanticHeading", 1); ppr=st._element.get_or_add_pPr(); ol=OxmlElement("w:outlineLvl");ol.set(qn("w:val"),"0");ppr.append(ol)
            d.add_paragraph("Semantic Heading", style="SemanticHeading"); d.save(src)
            result=audit_mod.audit_docx(str(src))
            self.assertFalse(result["pass"]); types=[x["type"] for x in result["issues"]]
            self.assertIn("same_style_format_drift", types); self.assertIn("heading_keep_with_next_missing", types)

    @unittest.skipUnless(shutil.which("pdftoppm"), "pdftoppm (Poppler) required for render cache tests")
    def test_verify_persists_and_reuses_rendered_artifacts(self):
        with tempfile.TemporaryDirectory() as td:
            td=Path(td); pdf=td/"one.pdf"; artifacts=td/"artifacts"
            c=canvas.Canvas(str(pdf), pagesize=A4); c.drawString(72,700,"Hello verify"); c.save()
            args=[pdf,"--artifacts-dir",artifacts,"--max-bottom","1","--max-right","1","--min-top","0","--min-left","0"]
            first=self.run_script("scripts/quality/verify.py",*args); d1=json.loads(first.stdout); self.assertFalse(d1["render_cache"]["reused"]); self.assertTrue(Path(d1["render_cache"]["manifest"]).exists())
            second=self.run_script("scripts/quality/verify.py",*args); d2=json.loads(second.stdout); self.assertTrue(d2["render_cache"]["reused"]); self.assertTrue((artifacts/"verify-result.json").exists())

    @unittest.skipUnless(shutil.which("pdftoppm"), "pdftoppm (Poppler) required for render cache tests")
    def test_render_review_reuses_pdf_render_cache(self):
        with tempfile.TemporaryDirectory() as td:
            td=Path(td); pdf=td/"one.pdf"; out=td/"render"
            c=canvas.Canvas(str(pdf), pagesize=A4); c.drawString(72,700,"Hello render"); c.save()
            first=self.run_script("scripts/quality/render_review.py",pdf,out,"--dpi","90","--json"); d1=json.loads(first.stdout); self.assertFalse(d1["reused"])
            second=self.run_script("scripts/quality/render_review.py",pdf,out,"--dpi","90","--json"); d2=json.loads(second.stdout); self.assertTrue(d2["reused"])

    def test_runtime_probe_reports_system_capability_degradation(self):
        mod = load_module("runtime_probe_v016", ROOT / "scripts/common/runtime_probe.py")
        report = mod.build_report()
        self.assertIn("system_tools", report); self.assertIn("capabilities", report); self.assertIn("degraded", report)
        for name in ("soffice","pdftoppm","pdftotext"):
            self.assertIn(name, report["system_tools"])
        self.assertIn("office_to_pdf", report["capabilities"]); self.assertIn("pdf_render", report["capabilities"])
        cp = self.run_script("scripts/common/runtime_probe.py", "--json-only")
        cli = json.loads(cp.stdout); self.assertIn("capabilities", cli); self.assertIn("degraded", cli)


if __name__ == "__main__":
    unittest.main(verbosity=2)
