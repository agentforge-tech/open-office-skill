#!/usr/bin/env python3
from __future__ import annotations

import sys as _sys
from pathlib import Path as _P
import argparse, json
_self_dir = str(_P(__file__).resolve().parent)
_sys.path = [p for p in _sys.path if p not in ("", _self_dir)]
_sys.path.insert(0, str(_P(__file__).resolve().parents[1]))

from common.runtime import RUNTIME_PYTHON  # noqa: F401
from docx import Document
from docx.oxml.ns import qn


def _pt(value):
    return round(value.pt, 2) if value is not None else None


def _cm(value):
    return round(value.cm, 3) if value is not None else None


def _rgb(run):
    color = run.font.color.rgb
    return str(color) if color is not None else None


def _rfonts(run):
    rpr = run._element.rPr
    rf = rpr.find(qn("w:rFonts")) if rpr is not None else None
    if rf is None:
        return {"ascii": None, "hAnsi": None, "eastAsia": None}
    return {k: rf.get(qn(f"w:{k}")) for k in ("ascii", "hAnsi", "eastAsia")}


def _run_info(run, index):
    return {
        "index": index,
        "text": run.text,
        "font": run.font.name,
        "fonts": _rfonts(run),
        "size_pt": _pt(run.font.size),
        "bold": run.bold,
        "italic": run.italic,
        "underline": bool(run.underline) if run.underline is not None else None,
        "color": _rgb(run),
    }


def _paragraph_info(para, index, deep=False):
    pf = para.paragraph_format
    info = {"index": index, "style": para.style.name if para.style else None, "text": para.text}
    if deep:
        info.update({
            "alignment": str(para.alignment) if para.alignment is not None else None,
            "indent_cm": {
                "left": _cm(pf.left_indent), "right": _cm(pf.right_indent), "first_line": _cm(pf.first_line_indent)
            },
            "spacing_pt": {"before": _pt(pf.space_before), "after": _pt(pf.space_after)},
            "line_spacing": pf.line_spacing,
            "runs": [_run_info(r, ri) for ri, r in enumerate(para.runs)],
        })
        signatures = {(r["font"], tuple(sorted(r["fonts"].items())), r["size_pt"], r["bold"], r["italic"], r["color"]) for r in info["runs"] if r["text"]}
        warnings = []
        if len(signatures) > 1:
            warnings.append("mixed_run_formatting")
        if pf.left_indent is not None and pf.left_indent.cm < 0:
            warnings.append("negative_left_indent")
        if pf.first_line_indent is not None and pf.first_line_indent.cm < 0:
            warnings.append("negative_first_line_indent")
        if warnings:
            info["warnings"] = warnings
    return info


def _cell_merge_info(cell):
    tcpr = cell._tc.tcPr
    gs = tcpr.find(qn("w:gridSpan")) if tcpr is not None else None
    vm = tcpr.find(qn("w:vMerge")) if tcpr is not None else None
    return {
        "grid_span": int(gs.get(qn("w:val"))) if gs is not None and gs.get(qn("w:val")) else 1,
        "v_merge": (vm.get(qn("w:val")) or "continue") if vm is not None else None,
        "nested_tables": len(cell.tables),
    }


def _table_info(table, index, deep=False):
    info = {"index": index, "rows": len(table.rows), "cols": len(table.columns),
            "preview": [[c.text for c in r.cells] for r in table.rows[:5]]}
    if deep:
        grid = table._tbl.find(qn("w:tblGrid"))
        grid_widths = []
        if grid is not None:
            for col in grid.findall(qn("w:gridCol")):
                raw = col.get(qn("w:w"))
                grid_widths.append(int(raw) if raw and raw.isdigit() else raw)
        info["grid_width_twips"] = grid_widths
        info["cells"] = []
        nested_total = 0
        for ri, row in enumerate(table.rows):
            row_info = []
            for ci, cell in enumerate(row.cells):
                merge = _cell_merge_info(cell); nested_total += merge["nested_tables"]
                row_info.append({"row": ri, "col": ci, "text": cell.text, **merge})
            info["cells"].append(row_info)
        info["nested_table_count"] = nested_total
    return info


def _container_text(container):
    return [p.text for p in container.paragraphs if p.text.strip()]


def _section_info(section, index):
    return {
        "index": index,
        "orientation": str(section.orientation),
        "page_cm": {"width": _cm(section.page_width), "height": _cm(section.page_height)},
        "margins_cm": {"top": _cm(section.top_margin), "bottom": _cm(section.bottom_margin),
                       "left": _cm(section.left_margin), "right": _cm(section.right_margin)},
        "start_type": str(section.start_type),
        "header": _container_text(section.header),
        "footer": _container_text(section.footer),
        "different_first_page_header_footer": bool(section.different_first_page_header_footer),
        "header_linked_to_previous": bool(section.header.is_linked_to_previous),
        "footer_linked_to_previous": bool(section.footer.is_linked_to_previous),
    }


def inspect_docx(path: str, deep: bool = False, include_empty: bool = False) -> dict:
    doc = Document(path)
    paragraphs = []
    for i, para in enumerate(doc.paragraphs):
        if include_empty or para.text.strip() or (deep and para.runs):
            paragraphs.append(_paragraph_info(para, i, deep))
    result = {"paragraphs": paragraphs, "tables": [_table_info(t, ti, deep) for ti, t in enumerate(doc.tables)], "sections": len(doc.sections)}
    if deep:
        result["section_detail"] = [_section_info(s, i) for i, s in enumerate(doc.sections)]
        result["summary"] = {
            "paragraphs_total": len(doc.paragraphs),
            "mixed_run_paragraphs": [p["index"] for p in paragraphs if "mixed_run_formatting" in p.get("warnings", [])],
            "tables_total": len(doc.tables),
            "sections_total": len(doc.sections),
        }
    return result


def main():
    p = argparse.ArgumentParser(description="Inspect DOCX structure; --deep exposes run formatting, sections, headers/footers and table merge/layout details.")
    p.add_argument("input")
    p.add_argument("--deep", action="store_true", help="include run-level formatting, section/header/footer, merge/grid and anomaly signals")
    p.add_argument("--include-empty", action="store_true")
    a = p.parse_args()
    print(json.dumps(inspect_docx(a.input, a.deep, a.include_empty), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
