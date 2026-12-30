# -*- coding: utf-8 -*-
"""Build a clean, editable classroom deck from a slide_plan JSON."""

from __future__ import annotations

import json
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import nsdecls, qn
from pptx.util import Emu, Inches, Pt

FONT_CN = "微软雅黑"
FONT_EN = "Georgia"

C = {
    "forest": "163A34",
    "forest2": "24564B",
    "moss": "587A67",
    "gold": "C6A15B",
    "gold_soft": "EADFC8",
    "cream": "F7F4EC",
    "paper": "FFFDF8",
    "ink": "1E2A26",
    "muted": "6A746F",
    "line": "D9D1BF",
    "white": "FFFFFF",
}


def rgb(h: str) -> RGBColor:
    return RGBColor.from_string(h)


def _set_run_font(run, size: float, color: str, bold: bool = False, font: str = FONT_CN, italic: bool = False):
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = rgb(color)
    rPr = run._r.get_or_add_rPr()
    ea = rPr.find(qn("a:ea"))
    if ea is None:
        ea = etree.SubElement(rPr, qn("a:ea"))
    ea.set("typeface", font)
    cs = rPr.find(qn("a:cs"))
    if cs is None:
        cs = etree.SubElement(rPr, qn("a:cs"))
    cs.set("typeface", font)


def add_text(
    slide,
    x,
    y,
    w,
    h,
    text,
    size=20,
    color=C["ink"],
    bold=False,
    align=PP_ALIGN.LEFT,
    font=FONT_CN,
    anchor=MSO_ANCHOR.MIDDLE,
    margin=0.0,
    line_spacing=1.12,
    italic=False,
    name=None,
):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        box.name = name
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = Inches(margin)
    tf.margin_right = Inches(margin)
    tf.margin_top = Inches(0)
    tf.margin_bottom = Inches(0)
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line_spacing
    r = p.add_run()
    r.text = text
    _set_run_font(r, size, color, bold, font, italic)
    return box


def add_rect(slide, x, y, w, h, fill=None, line=None, shape=MSO_SHAPE.RECTANGLE, line_w=0.75, name=None, radius=None):
    sh = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        sh.name = name
    if fill:
        sh.fill.solid()
        sh.fill.fore_color.rgb = rgb(fill)
    else:
        sh.fill.background()
    if line:
        sh.line.color.rgb = rgb(line)
        sh.line.width = Pt(line_w)
    else:
        sh.line.fill.background()
    sh.shadow.inherit = False
    if radius is not None and shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        sh.adjustments[0] = radius
    if sh.has_text_frame:
        sh.text_frame.text = ""
    return sh


def add_line(slide, x1, y1, x2, y2, color=C["line"], width=1.0):
    from pptx.enum.shapes import MSO_CONNECTOR

    ln = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    ln.line.color.rgb = rgb(color)
    ln.line.width = Pt(width)
    return ln


def _blank(prs):
    return prs.slides.add_slide(prs.slide_layouts[6])


def _bg(slide, color=C["cream"]):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = rgb(color)


def _footer(slide, topic: str, no: int, dark: bool = False, number_on_light: bool = False):
    line = C["forest2"] if dark else C["line"]
    color = "D7E1DA" if dark else C["muted"]
    num_color = C["muted"] if number_on_light else color
    add_line(slide, 0.78, 7.07, 12.55, 7.07, line, 0.75)
    add_text(slide, 0.78, 7.12, 9.8, 0.24, topic, 9, color, font=FONT_CN)
    add_text(slide, 11.65, 7.10, 0.9, 0.26, f"{no:02d}", 10.5, num_color, align=PP_ALIGN.RIGHT, font=FONT_EN)


def _cover(prs, s, plan):
    slide = _blank(prs)
    _bg(slide, C["cream"])
    # deep-green left panel
    add_rect(slide, 0, 0, 5.55, 7.5, fill=C["forest"])
    # subtle decoration
    ring = add_rect(slide, 0.06, 0.06, 3.85, 3.85, fill=None, line=C["forest2"], shape=MSO_SHAPE.OVAL, line_w=1.2)
    add_rect(slide, 0.18, 4.78, 2.55, 2.55, fill=None, line=C["forest2"], shape=MSO_SHAPE.OVAL, line_w=1.2)
    add_rect(slide, 4.94, 0.8, 0.08, 2.2, fill=C["gold"])
    add_text(slide, 0.8, 0.78, 4.0, 0.35, "化学 · 课堂教学", 12.5, C["gold"], bold=True)
    title = s.get("title", plan.get("topic", ""))
    title_pt = 36.5 if len(title) <= 6 else (33.0 if len(title) <= 9 else 30.0)
    add_text(slide, 0.8, 1.65, 4.35, 2.65, title, title_pt, C["white"], bold=True, anchor=MSO_ANCHOR.TOP, line_spacing=1.18)
    if s.get("subtitle"):
        add_text(slide, 0.8, 4.55, 4.35, 1.05, s["subtitle"], 17, "E8E2D4", anchor=MSO_ANCHOR.TOP, line_spacing=1.25)
    add_line(slide, 0.8, 6.55, 4.45, 6.55, C["gold"], 1.1)
    add_text(slide, 0.8, 6.7, 4.35, 0.32, plan.get("subject", "高中化学") + " / LESSON PLAN", 9.5, "B9C7BF", font=FONT_EN)
    # right side: hexagon molecular motif
    cx, cy, r = 9.7, 2.65, 0.86
    pts = []
    import math

    for k in range(6):
        ang = math.pi / 3 * k + math.pi / 6
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    for i in range(6):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % 6]
        add_line(slide, x1, y1, x2, y2, C["gold"], 1.35)
        add_rect(slide, x1 - 0.055, y1 - 0.055, 0.11, 0.11, fill=C["gold"], shape=MSO_SHAPE.OVAL)
    add_line(slide, cx, cy, cx + 1.45, cy - 0.8, C["line"], 1.2)
    add_line(slide, cx, cy, cx + 1.4, cy + 0.78, C["line"], 1.2)
    add_rect(slide, cx + 1.33, cy - 0.92, 0.26, 0.26, fill=C["cream"], line=C["gold"], shape=MSO_SHAPE.OVAL, line_w=1.4)
    add_rect(slide, cx + 1.28, cy + 0.65, 0.26, 0.26, fill=C["forest"], line=C["forest"], shape=MSO_SHAPE.OVAL)
    add_text(slide, 8.2, 4.15, 4.35, 0.35, "本课关键词", 11, C["gold"], bold=True)
    meta = s.get("meta") or []
    y = 4.58
    for i, item in enumerate(meta[:3], 1):
        add_text(slide, 8.22, y, 0.36, 0.34, f"0{i}", 10.5, C["gold"], bold=True, font=FONT_EN)
        add_text(slide, 8.68, y, 3.85, 0.42, item, 14.5, C["ink"], bold=(i == 1))
        y += 0.58
    _footer(slide, plan.get("topic", ""), 1, dark=True, number_on_light=True)
    return slide


def _header(slide, s, plan):
    tag = s.get("section") or {"situation": "情境导入", "experiment": "实验探究", "content": "概念建构", "exercise": "随堂练习", "summary": "课堂小结"}.get(s.get("kind"), "课堂推进")
    add_text(slide, 0.80, 0.38, 8.5, 0.26, tag.upper(), 10.5, C["gold"], bold=True)
    add_rect(slide, 0.78, 0.79, 0.07, 0.58, fill=C["gold"])
    add_text(slide, 1.00, 0.68, 11.4, 0.68, s.get("title", ""), 28, C["ink"], bold=True, line_spacing=1.0)
    add_line(slide, 0.78, 1.44, 12.55, 1.44, C["line"], 0.75)


def _lead(slide, lead: str, y: float = 1.62, h: float = 0.84):
    card = add_rect(slide, 0.78, y, 11.77, h, fill=C["gold_soft"], shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.10)
    add_rect(slide, 0.78, y + 0.11, 0.06, h - 0.22, fill=C["gold"])
    add_text(slide, 1.02, y + 0.06, 11.25, h - 0.12, lead, 18.5, C["forest"], bold=True, line_spacing=1.14)
    return y + h


def _steps_layout(n: int, start_y: float, bottom: float = 6.86):
    gap = 0.14 if n >= 4 else 0.18
    avail = bottom - start_y
    h = (avail - gap * (n - 1)) / max(1, n)
    h = min(h, 1.08)
    total = n * h + gap * (n - 1)
    y0 = start_y + max(0.0, (avail - total) / 2)
    return y0, h, gap


def _content_slide(prs, s, plan, no, slide_count):
    slide = _blank(prs)
    _bg(slide, C["cream"])
    _header(slide, s, plan)
    y = 1.66
    if s.get("lead"):
        y = _lead(slide, s["lead"], y) + 0.22
    steps = s.get("steps") or []
    if not steps:
        add_text(slide, 1.0, 3.0, 11.2, 1.0, s.get("lead") or "（本页暂无内容）", 20, C["muted"], align=PP_ALIGN.CENTER)
    else:
        y0, h, gap = _steps_layout(len(steps), y)
        base_size = 18.0 if len(steps) >= 4 else 19.5
        for i, st in enumerate(steps, 1):
            content = st.get("content", "")
            group = st.get("group", f"item{i}")
            click = int(st.get("click", 0) or 0)
            is_ans = group.endswith("_ans") or content.startswith("答案") or content.startswith("答：")
            card_fill = "FFF8E9" if is_ans else C["paper"]
            border = C["gold"] if is_ans else C["line"]
            shape_name = f"a{click}_{group}_{i}" if click > 0 else f"base_{group}_{i}"
            add_rect(
                slide,
                0.78,
                y0 + (i - 1) * (h + gap),
                11.77,
                h,
                fill=card_fill,
                line=border,
                shape=MSO_SHAPE.ROUNDED_RECTANGLE,
                radius=0.10,
                name=shape_name + "_card",
            )
            chip = add_rect(
                slide,
                1.02,
                y0 + (i - 1) * (h + gap) + (h - 0.44) / 2,
                0.44,
                0.44,
                fill=C["gold"] if is_ans else C["forest"],
                shape=MSO_SHAPE.OVAL,
                name=shape_name + "_chip",
            )
            chip_label = add_text(
                slide,
                1.02,
                y0 + (i - 1) * (h + gap) + (h - 0.44) / 2,
                0.44,
                0.44,
                "答" if is_ans else str(i),
                12.5 if is_ans else 12,
                C["white"],
                bold=True,
                align=PP_ALIGN.CENTER,
                name=shape_name + "_num",
            )
            size = base_size
            if len(content) > 56:
                size = max(15.5, base_size - 2.0)
            add_text(
                slide,
                1.68,
                y0 + (i - 1) * (h + gap) + 0.05,
                10.55,
                h - 0.10,
                content,
                size,
                C["ink"],
                bold=is_ans,
                line_spacing=1.14,
                name=shape_name + "_text",
            )
    _footer(slide, plan.get("topic", ""), no)
    if s.get("notes"):
        slide.notes_slide.notes_text_frame.text = str(s["notes"])
    return slide


def _divider(prs, s, plan, no):
    slide = _blank(prs)
    _bg(slide, C["forest"])
    add_rect(slide, 8.62, 0.12, 4.5, 4.5, fill=None, line=C["forest2"], shape=MSO_SHAPE.OVAL, line_w=1.2)
    add_text(slide, 0.9, 2.1, 1.4, 0.9, f"{no:02d}", 44, C["gold"], bold=True, font=FONT_EN)
    add_line(slide, 2.25, 2.55, 3.1, 2.55, C["gold"], 1.2)
    add_text(slide, 0.9, 3.15, 10.5, 1.0, s.get("title", ""), 38, C["white"], bold=True)
    if s.get("subtitle"):
        add_text(slide, 0.9, 4.25, 10.5, 0.5, s["subtitle"], 17, "C7D5CD")
    _footer(slide, plan.get("topic", ""), no, dark=True)
    return slide


def _ending(prs, s, plan, no):
    slide = _blank(prs)
    _bg(slide, C["forest"])
    add_rect(slide, 8.95, 3.42, 3.9, 3.9, fill=None, line=C["forest2"], shape=MSO_SHAPE.OVAL, line_w=1.2)
    add_rect(slide, 0.12, 0.12, 3.0, 3.0, fill=None, line=C["forest2"], shape=MSO_SHAPE.OVAL, line_w=1.2)
    add_text(slide, 0.9, 1.1, 3.5, 0.3, "END / 课堂小结", 10.5, C["gold"], bold=True, font=FONT_EN)
    add_text(slide, 0.9, 1.95, 11.2, 1.15, s.get("title", "谢谢聆听"), 39, C["white"], bold=True)
    if s.get("subtitle"):
        add_text(slide, 0.9, 3.2, 10.6, 1.0, s["subtitle"], 18, "D7E1DA", line_spacing=1.25)
    add_line(slide, 0.9, 4.65, 3.0, 4.65, C["gold"], 1.2)
    steps = s.get("steps") or []
    if steps:
        y = 5.0
        for st in steps[:2]:
            add_text(slide, 0.9, y, 10.8, 0.5, "· " + st.get("content", ""), 16, "C7D5CD")
            y += 0.52
    _footer(slide, plan.get("topic", ""), no, dark=True)
    return slide


# ---------------- click animation injection ----------------
class _Ids:
    def __init__(self, start=1):
        self.n = start

    def __call__(self):
        self.n += 1
        return str(self.n)


def _build_seq_xml(groups, start_id):
    P = "http://schemas.openxmlformats.org/presentationml/2006/main"

    def el(tag):
        return etree.Element(f"{{{P}}}{tag}")

    ids = _Ids(start_id)
    seq = etree.Element(f"{{{P}}}seq", concurrent="1", nextAc="seek")
    ctn = etree.SubElement(seq, f"{{{P}}}cTn", id=ids(), dur="indefinite", nodeType="mainSeq")
    lst = etree.SubElement(ctn, f"{{{P}}}childTnLst")
    for grp in groups:
        gpar = etree.SubElement(lst, f"{{{P}}}par")
        gc = etree.SubElement(gpar, f"{{{P}}}cTn", id=ids(), fill="hold")
        st = etree.SubElement(gc, f"{{{P}}}stCondLst")
        etree.SubElement(st, f"{{{P}}}cond", delay="indefinite")
        gcl = etree.SubElement(gc, f"{{{P}}}childTnLst")
        ipar = etree.SubElement(gcl, f"{{{P}}}par")
        ic = etree.SubElement(ipar, f"{{{P}}}cTn", id=ids(), fill="hold")
        ist = etree.SubElement(ic, f"{{{P}}}stCondLst")
        etree.SubElement(ist, f"{{{P}}}cond", delay="0")
        icl = etree.SubElement(ic, f"{{{P}}}childTnLst")
        for ei, spid in enumerate(grp):
            epar = etree.SubElement(icl, f"{{{P}}}par")
            ec = etree.SubElement(
                epar,
                f"{{{P}}}cTn",
                id=ids(),
                presetID="1",
                presetClass="entr",
                presetSubtype="0",
                fill="hold",
                grpId="0",
                nodeType="clickEffect" if ei == 0 else "withEffect",
            )
            est = etree.SubElement(ec, f"{{{P}}}stCondLst")
            etree.SubElement(est, f"{{{P}}}cond", delay="0")
            ecl = etree.SubElement(ec, f"{{{P}}}childTnLst")
            setel = etree.SubElement(ecl, f"{{{P}}}set")
            bhvr = etree.SubElement(setel, f"{{{P}}}cBhvr")
            bc = etree.SubElement(bhvr, f"{{{P}}}cTn", id=ids(), dur="1", fill="hold")
            bst = etree.SubElement(bc, f"{{{P}}}stCondLst")
            etree.SubElement(bst, f"{{{P}}}cond", delay="0")
            tgt = etree.SubElement(bhvr, f"{{{P}}}tgtEl")
            etree.SubElement(tgt, f"{{{P}}}spTgt", spid=str(int(spid)))
            attrL = etree.SubElement(bhvr, f"{{{P}}}attrNameLst")
            etree.SubElement(attrL, f"{{{P}}}attrName").text = "style.visibility"
            to = etree.SubElement(setel, f"{{{P}}}to")
            etree.SubElement(to, f"{{{P}}}strVal", val="visible")
    prev = etree.SubElement(seq, f"{{{P}}}prevCondLst")
    pc = etree.SubElement(prev, f"{{{P}}}cond", evt="onPrev", delay="0")
    pt = etree.SubElement(pc, f"{{{P}}}tgtEl")
    etree.SubElement(pt, f"{{{P}}}sldTgt")
    nxt = etree.SubElement(seq, f"{{{P}}}nextCondLst")
    nc = etree.SubElement(nxt, f"{{{P}}}cond", evt="onNext", delay="0")
    nt = etree.SubElement(nc, f"{{{P}}}tgtEl")
    etree.SubElement(nt, f"{{{P}}}sldTgt")
    return seq


def add_clicks(slide, groups):
    P_NS = "http://schemas.openxmlformats.org/presentationml/2006/main"

    def P(tag):
        return f"{{{P_NS}}}{tag}"

    groups = [[int(x) for x in g] for g in groups if g]
    if not groups:
        return
    shape_ids = {int(sh.shape_id) for sh in slide.shapes}
    for g in groups:
        for sid in g:
            if sid not in shape_ids:
                raise ValueError(f"shape {sid} not on slide")
    timing = slide._element.find(P("timing"))
    if timing is None:
        xml = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            f'<p:timing {nsdecls("p", "a", "r")}><p:tnLst><p:par><p:cTn id="1" dur="indefinite" '
            'restart="never" nodeType="tmRoot"><p:childTnLst/></p:cTn></p:par></p:tnLst></p:timing>'
        )
        timing = etree.fromstring(xml.encode("utf-8"))
        slide._element.append(timing)
    root_ctn = timing.find(f'.//{P("cTn")}[@nodeType="tmRoot"]')
    if root_ctn is None:
        raise RuntimeError("missing tmRoot")
    cl = root_ctn.find(P("childTnLst"))
    if cl is None:
        cl = etree.SubElement(root_ctn, P("childTnLst"))
    ids = [int(x.get("id")) for x in timing.iter(P("cTn")) if (x.get("id") or "").isdigit()]
    seq = _build_seq_xml(groups, max(ids) if ids else 1)
    cl.insert(0, seq)


def _inject_animations(prs, plan):
    for slide, p in zip(prs.slides, plan.get("slides") or []):
        clicks: dict[int, list[int]] = {}
        for sh in slide.shapes:
            name = sh.name or ""
            if not name.startswith("a"):
                continue
            try:
                n = int(name[1:name.index("_")])
            except Exception:
                continue
            if n > 0:
                clicks.setdefault(n, []).append(sh.shape_id)
        if len(clicks) > 1:
            add_clicks(slide, [clicks[k] for k in sorted(clicks)])


def build_deck(plan: dict, out_path: str | Path) -> Path:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    total = len(plan.get("slides") or [])
    for idx, s in enumerate(plan.get("slides") or [], 1):
        kind = s.get("kind")
        if kind == "cover":
            _cover(prs, s, plan)
        elif kind == "divider":
            _divider(prs, s, plan, idx)
        elif kind == "ending":
            _ending(prs, s, plan, idx)
        else:
            _content_slide(prs, s, plan, idx, total)
    _inject_animations(prs, plan)
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out))
    return out
