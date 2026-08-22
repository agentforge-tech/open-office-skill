#!/usr/bin/env python3
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PY = os.environ.get("OFFICE_PYTHON", sys.executable)

class AtomicEditTest(unittest.TestCase):
    def run_script(self, rel, *args):
        cp = subprocess.run([PY, str(ROOT / rel), *map(str, args)], text=True, capture_output=True)
        self.assertEqual(cp.returncode, 0, cp.stdout + cp.stderr)
        return cp

    def test_docx_edit(self):
        from docx import Document
        with tempfile.TemporaryDirectory() as td:
            td = Path(td); src=td/'a.docx'; out=td/'b.docx'; ops=td/'ops.json'
            d=Document(); d.add_paragraph('old'); d.add_table(rows=1, cols=1); d.save(src)
            ops.write_text(json.dumps([{"op":"set_paragraph_text","paragraph":0,"text":"new"},{"op":"set_cell","table":0,"row":0,"col":0,"text":"x"}]), encoding='utf-8')
            self.run_script('scripts/docx/edit.py', src, ops, out)
            d=Document(out); self.assertEqual(d.paragraphs[0].text,'new'); self.assertEqual(d.tables[0].cell(0,0).text,'x')

    def test_xlsx_edit(self):
        from openpyxl import Workbook, load_workbook
        with tempfile.TemporaryDirectory() as td:
            td=Path(td); src=td/'a.xlsx'; out=td/'b.xlsx'; ops=td/'ops.json'
            wb=Workbook(); wb.active['A1']='x'; wb.save(src)
            ops.write_text(json.dumps([{"op":"set_cell","cell":"B2","value":42},{"op":"set_formula","cell":"B3","formula":"SUM(B2:B2)"},{"op":"freeze_panes","cell":"A2"}]), encoding='utf-8')
            self.run_script('scripts/xlsx/edit.py', src, ops, out)
            wb=load_workbook(out, data_only=False); ws=wb.active
            self.assertEqual(ws['B2'].value,42); self.assertEqual(ws['B3'].value,'=SUM(B2:B2)'); self.assertEqual(ws.freeze_panes,'A2')

    def test_pptx_edit(self):
        from pptx import Presentation
        from pptx.util import Inches
        with tempfile.TemporaryDirectory() as td:
            td=Path(td); src=td/'a.pptx'; out=td/'b.pptx'; ops=td/'ops.json'
            p=Presentation(); s=p.slides.add_slide(p.slide_layouts[6]); s.shapes.add_textbox(Inches(1),Inches(1),Inches(3),Inches(1)).text='old'; p.save(src)
            ops.write_text(json.dumps([{"op":"set_shape_text","slide":0,"shape":0,"text":"new"},{"op":"move_resize","slide":0,"shape":0,"left_in":2,"width_in":4}]), encoding='utf-8')
            self.run_script('scripts/pptx/edit.py', src, ops, out)
            p=Presentation(out); self.assertEqual(p.slides[0].shapes[0].text,'new'); self.assertAlmostEqual(p.slides[0].shapes[0].left/Inches(1),2,places=2)

if __name__ == '__main__': unittest.main()
