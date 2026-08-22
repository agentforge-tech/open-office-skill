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


def _numpr_values(ppr):
    if ppr is None:
        return None
    numpr = ppr.find(qn("w:numPr"))
    if numpr is None:
        return None
    num_id_node = numpr.find(qn("w:numId"))
    ilvl_node = numpr.find(qn("w:ilvl"))
    if num_id_node is None or num_id_node.get(qn("w:val")) is None:
        return None
    return {
        "num_id": int(num_id_node.get(qn("w:val"))),
        "level": int(ilvl_node.get(qn("w:val"))) if ilvl_node is not None and ilvl_node.get(qn("w:val")) is not None else 0,
    }


def _numbering_definitions(doc):
    try:
        root = doc.part.numbering_part.element
    except Exception:
        return {}, {}
    nums = {}
    for num in root.findall(qn("w:num")):
        raw = num.get(qn("w:numId"))
        abs_node = num.find(qn("w:abstractNumId"))
        if raw is None or abs_node is None or abs_node.get(qn("w:val")) is None:
            continue
        nums[int(raw)] = int(abs_node.get(qn("w:val")))
    abstracts = {}
    for abstract in root.findall(qn("w:abstractNum")):
        raw = abstract.get(qn("w:abstractNumId"))
        if raw is None:
            continue
        levels = {}
        for lvl in abstract.findall(qn("w:lvl")):
            ilvl = int(lvl.get(qn("w:ilvl")) or 0)
            start = lvl.find(qn("w:start")); fmt = lvl.find(qn("w:numFmt")); text = lvl.find(qn("w:lvlText"))
            levels[ilvl] = {
                "start": int(start.get(qn("w:val"))) if start is not None and start.get(qn("w:val")) else None,
                "format": fmt.get(qn("w:val")) if fmt is not None else None,
                "level_text": text.get(qn("w:val")) if text is not None else None,
            }
        abstracts[int(raw)] = levels
    return nums, abstracts


def _paragraph_numbering(para, nums, abstracts):
    direct = _numpr_values(para._p.pPr)
    source = "paragraph"
    value = direct
    if value is None and para.style is not None:
        value = _numpr_values(para.style._element.pPr)
        source = "style"
    if value is None:
        return None
    num_id, level = value["num_id"], value["level"]
    abstract_id = nums.get(num_id)
    level_def = abstracts.get(abstract_id, {}).get(level, {}) if abstract_id is not None else {}
    return {**value, "source": source, "abstract_num_id": abstract_id, **level_def}


def _paragraph_info(para, index, deep=False, numbering=None):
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
            "numbering": numbering,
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


def _apply_numbering_continuity(paragraphs):
    previous = None
    runs = []
    current = None
    for info in paragraphs:
        n = info.get("numbering")
        if not n:
            if current is not None:
                current["end_paragraph"] = current.get("end_paragraph", current["start_paragraph"])
                runs.append(current); current = None
            previous = None
            continue
        warnings = info.setdefault("warnings", [])
        if previous is None:
            n["continuity"] = "new_sequence"
        elif n["num_id"] != previous["num_id"]:
            n["continuity"] = "num_id_changed"
        elif n["level"] == previous["level"]:
            n["continuity"] = "continues"
        else:
            n["continuity"] = "level_changed"
            if n["level"] > previous["level"] + 1:
                warnings.append("numbering_level_jump")
        if current is None or current["num_id"] != n["num_id"]:
            if current is not None:
                runs.append(current)
            current = {"num_id": n["num_id"], "start_paragraph": info["index"], "end_paragraph": info["index"], "paragraphs": 1}
        else:
            current["end_paragraph"] = info["index"]; current["paragraphs"] += 1
        previous = n
    if current is not None:
        runs.append(current)
    return runs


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
    nums, abstracts = _numbering_definitions(doc) if deep else ({}, {})
    paragraphs = []
    for i, para in enumerate(doc.paragraphs):
        if include_empty or para.text.strip() or (deep and para.runs):
            paragraphs.append(_paragraph_info(para, i, deep, _paragraph_numbering(para, nums, abstracts) if deep else None))
    result = {"paragraphs": paragraphs, "tables": [_table_info(t, ti, deep) for ti, t in enumerate(doc.tables)], "sections": len(doc.sections)}
    if deep:
        numbering_runs = _apply_numbering_continuity(paragraphs)
        result["section_detail"] = [_section_info(s, i) for i, s in enumerate(doc.sections)]
        result["summary"] = {
            "paragraphs_total": len(doc.paragraphs),
            "mixed_run_paragraphs": [p["index"] for p in paragraphs if "mixed_run_formatting" in p.get("warnings", [])],
            "numbered_paragraphs": [p["index"] for p in paragraphs if p.get("numbering")],
            "numbering_level_jumps": [p["index"] for p in paragraphs if "numbering_level_jump" in p.get("warnings", [])],
            "numbering_runs": numbering_runs,
            "tables_total": len(doc.tables),
            "sections_total": len(doc.sections),
        }
    return result


def main():
    p = argparse.ArgumentParser(description="Inspect DOCX structure; --deep exposes run formatting, numbering, sections, headers/footers and table merge/layout details.")
    p.add_argument("input")
    p.add_argument("--deep", action="store_true", help="include run-level formatting, numbering diagnostics, section/header/footer, merge/grid and anomaly signals")
    p.add_argument("--include-empty", action="store_true")
    a = p.parse_args()
    print(json.dumps(inspect_docx(a.input, a.deep, a.include_empty), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
