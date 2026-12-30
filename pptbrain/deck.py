# -*- coding: utf-8 -*-
"""python-pptx based structural inspection helpers."""

from __future__ import annotations

import re
from pathlib import Path

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE


def norm_text(s: str) -> str:
    s = re.sub(r"\s+", "", s or "")
    s = re.sub(r"[：:，,。.？?！!；;「」『』“”\"'（）()【】\[\]·—\-]", "", s)
    return s


def _shape_texts(shape) -> list[str]:
    out: list[str] = []
    if getattr(shape, "has_text_frame", False):
        txt = shape.text_frame.text.strip()
        if txt:
            out.append(txt)
    if shape.shape_type == MSO_SHAPE_TYPE.GROUP:
        for sub in shape.shapes:
            out.extend(_shape_texts(sub))
    if getattr(shape, "has_table", False):
        for row in shape.table.rows:
            for cell in row.cells:
                if cell.text.strip():
                    out.append(cell.text.strip())
    return out


def _all_shapes(shapes):
    for sh in shapes:
        yield sh
        if sh.shape_type == MSO_SHAPE_TYPE.GROUP:
            yield from _all_shapes(sh.shapes)


def inspect_deck(path: str | Path) -> dict:
    prs = Presentation(str(path))
    W, H = int(prs.slide_width), int(prs.slide_height)
    slides_out = []
    for idx, slide in enumerate(prs.slides, 1):
        texts: list[str] = []
        shape_count = 0
        picture_count = 0
        out_of_bounds = []
        for sh in _all_shapes(slide.shapes):
            shape_count += 1
            if sh.shape_type == MSO_SHAPE_TYPE.PICTURE:
                picture_count += 1
            texts.extend(_shape_texts(sh))
            try:
                left, top, width, height = sh.left, sh.top, sh.width, sh.height
                if None not in (left, top, width, height):
                    if (
                        left < -2000
                        or top < -2000
                        or left + width > W + 2000
                        or top + height > H + 2000
                    ):
                        out_of_bounds.append(sh.name or f"shape-{shape_count}")
            except Exception:
                pass
        xml = slide._element.xml
        notes = ""
        if slide.has_notes_slide:
            notes = slide.notes_slide.notes_text_frame.text or ""
        slides_out.append(
            {
                "no": idx,
                "text": "\n".join(texts),
                "shape_count": shape_count,
                "picture_count": picture_count,
                "has_timing": "<p:timing" in xml,
                "out_of_bounds": out_of_bounds,
                "notes": notes,
            }
        )
    return {
        "slide_count": len(slides_out),
        "width": W,
        "height": H,
        "slides": slides_out,
    }
