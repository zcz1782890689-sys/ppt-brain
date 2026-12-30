# -*- coding: utf-8 -*-
"""Layout rules (V01–V08) for slide plans."""

from __future__ import annotations

import re

from .base import RuleContext, rule
from ..report import Report

KIND_EXEMPT = {"cover", "divider", "roadmap", "ending"}


def _slides(ctx: RuleContext) -> list[dict]:
    return (ctx.plan or {}).get("slides") or []


@rule("V01", "标题字号", "plan", "课堂投影标题不小于 24 pt，建议 28 pt 以上")
def check_title_size(ctx: RuleContext, report: Report) -> None:
    for s in _slides(ctx):
        if s.get("kind") in KIND_EXEMPT:
            continue
        pt = s.get("title_pt") or 0
        if pt and pt < 24:
            report.fail("V01", f"标题 {pt}pt < 24pt", "标题建议 ≥28pt", slide=s.get("no"))
        elif 24 <= pt < 28:
            report.warn("V01", f"标题 {pt}pt 偏小", "建议 ≥28pt", slide=s.get("no"))


@rule("V02", "正文字号", "plan", "正文不小于 12 pt，课堂建议 18 pt 以上")
def check_body_size(ctx: RuleContext, report: Report) -> None:
    for s in _slides(ctx):
        if s.get("kind") in KIND_EXEMPT:
            continue
        pt = s.get("body_pt") or 0
        if pt and pt < 12:
            report.fail("V02", f"正文 {pt}pt < 12pt", "删内容或拆页，正文建议 ≥18pt", slide=s.get("no"))
        elif 12 <= pt < 18:
            report.warn("V02", f"正文 {pt}pt 偏小", "课堂投影建议 ≥18pt", slide=s.get("no"))


@rule("V03", "字体数量", "plan", "单页字体不超过 2 种")
def check_fonts(ctx: RuleContext, report: Report) -> None:
    for s in _slides(ctx):
        fonts = {f for f in (s.get("fonts") or []) if f}
        if len(fonts) > 2:
            report.fail("V03", f"字体 {len(fonts)} 种 > 2", "标题 1 种 + 正文 1 种", slide=s.get("no"))


@rule("V04", "强调色数量", "plan", "单页最多 1 个装饰性强调色")
def check_accent(ctx: RuleContext, report: Report) -> None:
    for s in _slides(ctx):
        if isinstance(s.get("accent"), int) and s["accent"] > 1:
            report.fail("V04", f"强调色 {s['accent']} 种 > 1", "使用单强调色 + 中性色", slide=s.get("no"))


@rule("V05", "图注邻近", "plan", "有图页须声明图注/说明紧跟图片")
def check_caption(ctx: RuleContext, report: Report) -> None:
    for s in _slides(ctx):
        if s.get("has_image") and not s.get("caption_next") and s.get("kind") not in ("cover", "divider"):
            report.warn("V05", "有图但未声明图注邻近", "图注紧跟图片，设置 caption_next=true", slide=s.get("no"))


@rule("V06", "一页一个主观点", "plan", "避免一页两个并列主标题")
def check_single_focus(ctx: RuleContext, report: Report) -> None:
    for s in _slides(ctx):
        if s.get("second_title"):
            report.warn("V06", "一页出现两个主观点", "拆页或把次级内容降为辅助标注", slide=s.get("no"))


@rule("V07", "单页文字密度", "plan", "单页中文超过 200 字时提示精简")
def check_density(ctx: RuleContext, report: Report) -> None:
    for s in _slides(ctx):
        parts = [s.get("title", ""), s.get("lead", "")]
        parts += [st.get("content", "") for st in (s.get("steps") or [])]
        n = len(re.findall(r"[\u4e00-\u9fff]", " ".join(parts)))
        if n > 200:
            report.warn("V07", f"中文约 {n} 字，密度偏高", "讲解放备注，屏幕只留关键词与图", slide=s.get("no"))


@rule("V08", "点击次数上限", "plan", "单页点击组超过 6 次时检查是否可合并")
def check_click_budget(ctx: RuleContext, report: Report) -> None:
    for s in _slides(ctx):
        steps = s.get("steps") or []
        clicks = len({st.get("click", 0) for st in steps if st.get("click", 0) > 0})
        if clicks > 6:
            report.warn("V08", f"单页 {clicks} 次点击，操作偏多", "合并次要信息，保留关键认知冲突的点击", slide=s.get("no"))
