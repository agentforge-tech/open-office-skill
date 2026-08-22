#!/usr/bin/env python3
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PYTHON = sys.executable


def run_script(rel, *args, check=True):
    return subprocess.run([PYTHON, str(ROOT / rel), *map(str, args)], text=True, capture_output=True, check=check)


class V012Tests(unittest.TestCase):
    def test_pptx_create_primitives(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            spec = {
                "theme": {"font": "Arial", "text_color": "222222"},
                "slides": [{
                    "title": "Quarterly Review",
                    "elements": [
                        {"type": "rect", "name": "card-bg", "left": .8, "top": 1.5, "width": 3, "height": 1.2, "fill": "EAF2F8"},
                        {"type": "textbox", "name": "card-text", "text": "Revenue 120", "left": 1, "top": 1.75, "width": 2.6, "height": .6, "size_pt": 20, "bold": True},
                        {"type": "table", "name": "tbl", "left": .8, "top": 3, "width": 5.2, "height": 1.6,
                         "rows": [["Region", "Value"], ["A", 10], ["B", 20]], "header_style": {"bold": True, "fill": "D9EAF7"}},
                        {"type": "chart", "name": "chart", "chart_type": "column", "left": 6.2, "top": 2.3, "width": 5.8, "height": 3.6,
                         "categories": ["A", "B"], "series": [{"name": "Value", "values": [10, 20]}]}
                    ]
                }]
            }
            spec_path = td / "spec.json"; out = td / "out.pptx"
            spec_path.write_text(json.dumps(spec), encoding="utf-8")
            run_script("scripts/pptx/create.py", spec_path, out)
            self.assertTrue(out.exists())
            from pptx import Presentation
            prs = Presentation(out)
            names = [s.name for s in prs.slides[0].shapes]
            self.assertIn("card-bg", names); self.assertIn("tbl", names); self.assertIn("chart", names)

    def test_xlsx_analyze(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            from openpyxl import Workbook
            wb = Workbook(); ws = wb.active; ws.title = "Data"
            ws.append(["name", "amount", "date"])
            ws.append(["A", 10, "2026-01-01"]); ws.append(["A", 20, "2026-01-02"]); ws.append(["B", None, None])
            path = td / "data.xlsx"; wb.save(path)
            cp = run_script("scripts/xlsx/analyze.py", path, "--max-categories", "3")
            data = json.loads(cp.stdout)
            sheet = data["sheets"][0]
            self.assertEqual(sheet["rows"], 3)
            self.assertGreater(sheet["quality"]["blank_rate"], 0)
            amount = next(c for c in sheet["columns"] if c["name"] == "amount")
            self.assertEqual(amount["numeric"]["sum"], 30.0)

    def test_pptx_audit_out_of_bounds(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            from pptx import Presentation
            from pptx.util import Inches
            prs = Presentation(); slide = prs.slides.add_slide(prs.slide_layouts[6])
            slide.shapes.add_textbox(Inches(12.5), Inches(7), Inches(2), Inches(1)).text = "outside"
            path = td / "bad.pptx"; prs.save(path)
            cp = run_script("scripts/pptx/audit.py", path, check=False)
            data = json.loads(cp.stdout)
            self.assertFalse(data["ok"])
            self.assertTrue(any(i["type"] == "out_of_bounds" for i in data["issues"]))

    def test_layout_estimator(self):
        from importlib.util import spec_from_file_location, module_from_spec
        p = ROOT / "scripts/common/layout.py"
        spec = spec_from_file_location("layout", p); mod = module_from_spec(spec); spec.loader.exec_module(mod)
        h1 = mod.estimate_row_height(["short"], 12, [3])
        h2 = mod.estimate_row_height(["this is a much longer sentence " * 10], 12, [3])
        self.assertGreater(h2, h1)

    def test_render_audit_background_aware(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            from PIL import Image, ImageDraw
            img = Image.new("RGB", (1000, 600), (20, 40, 60))
            draw = ImageDraw.Draw(img)
            draw.rectangle((100, 100, 500, 250), fill=(240, 240, 240))
            path = td / "dark.png"; img.save(path)
            from importlib.util import spec_from_file_location, module_from_spec
            mp = ROOT / "scripts/quality/render_audit.py"
            spec = spec_from_file_location("render_audit", mp); mod = module_from_spec(spec); spec.loader.exec_module(mod)
            result = mod.audit_image(path, .95, .98, .01, .01, 10, "auto")
            self.assertTrue(result["pass"])
            self.assertEqual(tuple(result["background"]), (20, 40, 60))

    def test_pptx_safe_margin_ignores_background_rect(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            from pptx import Presentation
            from pptx.enum.shapes import MSO_SHAPE
            prs = Presentation(); slide = prs.slides.add_slide(prs.slide_layouts[6])
            slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
            path = td / "background.pptx"; prs.save(path)
            cp = subprocess.run([PYTHON, str(ROOT / "scripts/pptx/audit.py"), str(path), "--safe-margin-ratio", "0.03"], text=True, capture_output=True)
            data = json.loads(cp.stdout)
            self.assertTrue(data["ok"])


if __name__ == "__main__":
    unittest.main()
