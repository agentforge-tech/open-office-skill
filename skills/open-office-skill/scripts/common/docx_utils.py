#!/usr/bin/env python3
from __future__ import annotations

from typing import Iterable

from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt


def _rpr(target):
    el = getattr(target, "_element", None)
    if el is None:
        raise TypeError("target does not expose a DOCX XML element")
    if el.tag == qn("w:r"):
        return el.get_or_add_rPr()
    if el.tag == qn("w:style"):
        return el.get_or_add_rPr()
    if hasattr(el, "get_or_add_rPr"):
        return el.get_or_add_rPr()
    raise TypeError(f"unsupported font target: {type(target)!r}")


def set_fonts(target, ascii_font: str | None = None, hansi_font: str | None = None,
              east_asia_font: str | None = None, size_pt: float | None = None,
              bold: bool | None = None, italic: bool | None = None) -> None:
    """Set latin/east-Asian fonts together to avoid silent CJK fallback.

    ``target`` may be a Run or a character/paragraph Style.
    """
    fallback = ascii_font or hansi_font or east_asia_font
    if fallback and hasattr(target, "font"):
        target.font.name = fallback
    if size_pt is not None and hasattr(target, "font"):
        target.font.size = Pt(float(size_pt))
    if bold is not None and hasattr(target, "font"):
        target.font.bold = bool(bold)
    if italic is not None and hasattr(target, "font"):
        target.font.italic = bool(italic)

    rpr = _rpr(target)
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    if ascii_font or fallback:
        rfonts.set(qn("w:ascii"), ascii_font or fallback)
    if hansi_font or fallback:
        rfonts.set(qn("w:hAnsi"), hansi_font or fallback)
    if east_asia_font or fallback:
        rfonts.set(qn("w:eastAsia"), east_asia_font or fallback)


def set_first_line_chars(paragraph, chars: float = 2.0, fallback_twips: int | None = None) -> None:
    """Set Word's character-unit first-line indentation plus an optional twip fallback."""
    ppr = paragraph._p.get_or_add_pPr()
    ind = ppr.find(qn("w:ind"))
    if ind is None:
        ind = OxmlElement("w:ind")
        ppr.append(ind)
    ind.set(qn("w:firstLineChars"), str(int(round(float(chars) * 100))))
    if fallback_twips is not None:
        ind.set(qn("w:firstLine"), str(int(fallback_twips)))


def set_table_layout(table, widths_cm: Iterable[float]) -> None:
    """Force table grid, total width and cell widths to agree, including gridSpan cells."""
    widths = [float(w) for w in widths_cm]
    if not widths:
        raise ValueError("widths_cm must not be empty")
    twips = [int(round(w * 567)) for w in widths]
    tbl = table._tbl
    tbl_pr = tbl.tblPr

    tbl_w = tbl_pr.find(qn("w:tblW"))
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        tbl_pr.insert(0, tbl_w)
    tbl_w.set(qn("w:w"), str(sum(twips)))
    tbl_w.set(qn("w:type"), "dxa")

    layout = tbl_pr.find(qn("w:tblLayout"))
    if layout is None:
        layout = OxmlElement("w:tblLayout")
        tbl_pr.append(layout)
    layout.set(qn("w:type"), "fixed")

    grid = tbl.find(qn("w:tblGrid"))
    if grid is None:
        grid = OxmlElement("w:tblGrid")
        tbl.insert(1, grid)
    for node in list(grid.findall(qn("w:gridCol"))):
        grid.remove(node)
    for width in twips:
        col = OxmlElement("w:gridCol")
        col.set(qn("w:w"), str(width))
        grid.append(col)

    for tr in tbl.findall(qn("w:tr")):
        grid_col = 0
        for tc in tr.findall(qn("w:tc")):
            tc_pr = tc.get_or_add_tcPr()
            span = 1
            gs = tc_pr.find(qn("w:gridSpan"))
            if gs is not None and gs.get(qn("w:val")):
                span = max(1, int(gs.get(qn("w:val"))))
            if grid_col >= len(twips):
                break
            width = sum(twips[grid_col:min(grid_col + span, len(twips))])
            tc_w = tc_pr.find(qn("w:tcW"))
            if tc_w is None:
                tc_w = OxmlElement("w:tcW")
                tc_pr.insert(0, tc_w)
            tc_w.set(qn("w:w"), str(width))
            tc_w.set(qn("w:type"), "dxa")
            grid_col += span


def add_page_field(paragraph, prefix: str = "", suffix: str = "", font_size_pt: float | None = None) -> None:
    """Append a live PAGE field to a paragraph."""
    if prefix:
        paragraph.add_run(prefix)
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), " PAGE ")
    run = OxmlElement("w:r")
    if font_size_pt is not None:
        rpr = OxmlElement("w:rPr")
        size = OxmlElement("w:sz")
        size.set(qn("w:val"), str(int(round(float(font_size_pt) * 2))))
        rpr.append(size)
        run.append(rpr)
    text = OxmlElement("w:t")
    text.text = "1"
    run.append(text)
    fld.append(run)
    paragraph._p.append(fld)
    if suffix:
        paragraph.add_run(suffix)


def set_section(section, *, orientation: str | None = None, start_type: str | None = None,
                top_cm: float | None = None, bottom_cm: float | None = None,
                left_cm: float | None = None, right_cm: float | None = None,
                header_linked_to_previous: bool | None = None,
                footer_linked_to_previous: bool | None = None,
                different_first_page_header_footer: bool | None = None) -> None:
    """Explicitly set section orientation/start type/margins.

    Orientation always sets width/height consistently so a newly-created section does not
    silently inherit a conflicting orientation flag.
    """
    if orientation:
        key = orientation.lower()
        if key not in {"portrait", "landscape"}:
            raise ValueError("orientation must be portrait or landscape")
        target = WD_ORIENT.PORTRAIT if key == "portrait" else WD_ORIENT.LANDSCAPE
        width, height = section.page_width, section.page_height
        if key == "portrait" and width is not None and height is not None and width > height:
            section.page_width, section.page_height = height, width
        elif key == "landscape" and width is not None and height is not None and width < height:
            section.page_width, section.page_height = height, width
        section.orientation = target
    if start_type:
        key = start_type.lower().replace("-", "_")
        mapping = {
            "continuous": WD_SECTION.CONTINUOUS,
            "new_page": WD_SECTION.NEW_PAGE,
            "new_column": WD_SECTION.NEW_COLUMN,
            "even_page": WD_SECTION.EVEN_PAGE,
            "odd_page": WD_SECTION.ODD_PAGE,
        }
        if key not in mapping:
            raise ValueError(f"unsupported section start_type: {start_type}")
        section.start_type = mapping[key]
    for value, attr in ((top_cm, "top_margin"), (bottom_cm, "bottom_margin"),
                        (left_cm, "left_margin"), (right_cm, "right_margin")):
        if value is not None:
            setattr(section, attr, Cm(float(value)))
    if header_linked_to_previous is not None:
        section.header.is_linked_to_previous = bool(header_linked_to_previous)
    if footer_linked_to_previous is not None:
        section.footer.is_linked_to_previous = bool(footer_linked_to_previous)
    if different_first_page_header_footer is not None:
        section.different_first_page_header_footer = bool(different_first_page_header_footer)
