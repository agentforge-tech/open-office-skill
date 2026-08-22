#!/usr/bin/env python3
from __future__ import annotations

import sys as _sys
from pathlib import Path as _P
_self_dir = str(_P(__file__).resolve().parent)
_sys.path = [p for p in _sys.path if p not in ("", _self_dir)]

import argparse
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common.runtime import RUNTIME_PYTHON  # noqa: F401

from pptx import Presentation
from pptx.chart.data import ChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt


def _rgb(value: str) -> RGBColor:
    return RGBColor.from_string(str(value).replace("#", ""))


def _inch(value, default=0.0):
    return Inches(float(default if value is None else value))


def _align(value):
    return {
        "left": PP_ALIGN.LEFT,
        "center": PP_ALIGN.CENTER,
        "right": PP_ALIGN.RIGHT,
        "justify": PP_ALIGN.JUSTIFY,
    }.get(str(value or "left").lower(), PP_ALIGN.LEFT)


def _style_text_frame(tf, style: dict, theme: dict):
    font_name = style.get("font", theme.get("font"))
    font_size = style.get("size_pt", theme.get("body_size_pt"))
    color = style.get("color", theme.get("text_color"))
    bold = style.get("bold")
    italic = style.get("italic")
    align = style.get("align")
    for para in tf.paragraphs:
        if align:
            para.alignment = _align(align)
        for run in para.runs:
            if font_name:
                run.font.name = font_name
            if font_size is not None:
                run.font.size = Pt(float(font_size))
            if bold is not None:
                run.font.bold = bool(bold)
            if italic is not None:
                run.font.italic = bool(italic)
            if color:
                run.font.color.rgb = _rgb(color)


def _apply_shape_style(shape, element: dict, theme: dict):
    fill = element.get("fill")
    if fill:
        shape.fill.solid()
        shape.fill.fore_color.rgb = _rgb(fill)
    line = element.get("line")
    if line:
        shape.line.color.rgb = _rgb(line)
    if element.get("line_width_pt") is not None:
        shape.line.width = Pt(float(element["line_width_pt"]))
    if element.get("name"):
        shape.name = str(element["name"])


def _add_textbox(slide, element: dict, theme: dict):
    shape = slide.shapes.add_textbox(
        _inch(element.get("left", 1)), _inch(element.get("top", 1)),
        _inch(element.get("width", 4)), _inch(element.get("height", 1)),
    )
    shape.text_frame.clear()
    lines = element.get("paragraphs")
    if lines is None:
        lines = [element.get("text", "")]
    for i, item in enumerate(lines):
        para = shape.text_frame.paragraphs[0] if i == 0 else shape.text_frame.add_paragraph()
        if isinstance(item, dict):
            para.text = str(item.get("text", ""))
            if item.get("level") is not None:
                para.level = int(item["level"])
            if item.get("align"):
                para.alignment = _align(item["align"])
        else:
            para.text = str(item)
    _style_text_frame(shape.text_frame, element, theme)
    _apply_shape_style(shape, element, theme)
    return shape


def _add_rect(slide, element: dict, theme: dict):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE if element.get("rounded") else MSO_SHAPE.RECTANGLE,
        _inch(element.get("left", 1)), _inch(element.get("top", 1)),
        _inch(element.get("width", 2)), _inch(element.get("height", 1)),
    )
    if "text" in element:
        shape.text = str(element.get("text", ""))
        _style_text_frame(shape.text_frame, element, theme)
    _apply_shape_style(shape, element, theme)
    return shape


def _add_image(slide, element: dict, theme: dict):
    kwargs = {}
    if element.get("width") is not None:
        kwargs["width"] = _inch(element["width"])
    if element.get("height") is not None:
        kwargs["height"] = _inch(element["height"])
    shape = slide.shapes.add_picture(
        str(element["path"]), _inch(element.get("left", 1)), _inch(element.get("top", 1)), **kwargs
    )
    if element.get("name"):
        shape.name = str(element["name"])
    return shape


def _add_table(slide, element: dict, theme: dict):
    rows = element.get("rows") or []
    if not rows:
        raise ValueError("table element requires non-empty rows")
    cols = max(len(r) for r in rows)
    shape = slide.shapes.add_table(
        len(rows), cols,
        _inch(element.get("left", 1)), _inch(element.get("top", 1)),
        _inch(element.get("width", 6)), _inch(element.get("height", 2)),
    )
    table = shape.table
    widths = element.get("column_widths") or []
    for c, width in enumerate(widths[:cols]):
        table.columns[c].width = _inch(width)
    header_rows = int(element.get("header_rows", 1))
    for r_idx, row in enumerate(rows):
        for c_idx in range(cols):
            value = row[c_idx] if c_idx < len(row) else ""
            cell = table.cell(r_idx, c_idx)
            cell.text = str(value)
            style = dict(element)
            if r_idx < header_rows:
                style.update(element.get("header_style", {}))
            else:
                style.update(element.get("cell_style", {}))
            _style_text_frame(cell.text_frame, style, theme)
            fill = style.get("fill")
            if fill:
                cell.fill.solid()
                cell.fill.fore_color.rgb = _rgb(fill)
    if element.get("name"):
        shape.name = str(element["name"])
    return shape


def _chart_type(value: str):
    mapping = {
        "column": XL_CHART_TYPE.COLUMN_CLUSTERED,
        "bar": XL_CHART_TYPE.BAR_CLUSTERED,
        "line": XL_CHART_TYPE.LINE,
        "pie": XL_CHART_TYPE.PIE,
        "area": XL_CHART_TYPE.AREA,
    }
    key = str(value or "column").lower()
    if key not in mapping:
        raise ValueError(f"unsupported chart type: {value}")
    return mapping[key]


def _add_chart(slide, element: dict, theme: dict):
    categories = element.get("categories") or []
    series = element.get("series") or []
    if not categories or not series:
        raise ValueError("chart element requires categories and series")
    data = ChartData()
    data.categories = categories
    for item in series:
        data.add_series(str(item.get("name", "Series")), item.get("values") or [])
    chart_shape = slide.shapes.add_chart(
        _chart_type(element.get("chart_type")),
        _inch(element.get("left", 1)), _inch(element.get("top", 1)),
        _inch(element.get("width", 6)), _inch(element.get("height", 3)),
        data,
    )
    chart = chart_shape.chart
    chart.has_legend = bool(element.get("legend", len(series) > 1))
    if element.get("title"):
        chart.has_title = True
        chart.chart_title.text_frame.text = str(element["title"])
    if element.get("name"):
        chart_shape.name = str(element["name"])
    return chart_shape


def _add_element(slide, element: dict, theme: dict):
    kind = str(element.get("type", "textbox")).lower()
    if kind in ("textbox", "text"):
        return _add_textbox(slide, element, theme)
    if kind in ("rect", "rectangle"):
        return _add_rect(slide, element, theme)
    if kind == "image":
        return _add_image(slide, element, theme)
    if kind == "table":
        return _add_table(slide, element, theme)
    if kind == "chart":
        return _add_chart(slide, element, theme)
    raise ValueError(f"unsupported element type: {kind}")


def build_presentation(spec: dict) -> Presentation:
    prs = Presentation()
    page = spec.get("page", {})
    prs.slide_width = Inches(float(page.get("width_in", 13.333)))
    prs.slide_height = Inches(float(page.get("height_in", 7.5)))
    theme = spec.get("theme", {}) if isinstance(spec.get("theme", {}), dict) else {}

    for slide_spec in spec.get("slides", []):
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        # Backward-compatible title/bullets shorthand.
        if slide_spec.get("title"):
            title_style = {
                "type": "textbox", "text": slide_spec.get("title", ""),
                "left": .7, "top": .45, "width": 12, "height": .7,
                "size_pt": theme.get("title_size_pt", 28), "bold": True,
                "font": theme.get("font"), "color": theme.get("title_color", theme.get("text_color")),
                "name": "title",
            }
            _add_textbox(slide, title_style, theme)
        if slide_spec.get("bullets"):
            bullet_spec = {
                "type": "textbox", "paragraphs": slide_spec["bullets"],
                "left": .9, "top": 1.5, "width": 11.6, "height": 5.2,
                "size_pt": theme.get("body_size_pt", 18), "font": theme.get("font"),
                "color": theme.get("text_color"), "name": "body",
            }
            _add_textbox(slide, bullet_spec, theme)
        for element in slide_spec.get("elements", []):
            _add_element(slide, element, theme)
    return prs


def main():
    p = argparse.ArgumentParser(description="Create PPTX from composable primitives: text, rect, image, table and chart.")
    p.add_argument("spec")
    p.add_argument("output")
    args = p.parse_args()
    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    prs = build_presentation(spec)
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    prs.save(args.output)
    print(json.dumps({"output": str(Path(args.output).resolve()), "slides": len(prs.slides)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
