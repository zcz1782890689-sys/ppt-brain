# -*- coding: utf-8 -*-
"""Deck rules (D01–D07) executed against a real .pptx via python-pptx."""

from __future__ import annotations

import re
from pathlib import Path

from .base import RuleContext, rule
from ..deck import inspect_deck, norm_text
from ..report import Report
from .language_rules import BANNED, FORMULA_TRAPS

NUM = re.compile(r"\d+(?:\.\d+)?")


def get_audit(ctx: RuleContext) -> dict:
    if "deck" not in ctx.extras:
        if not ctx.deck_path:
            raise FileNotFoundError("未提供 deck_path")
        ctx.extras["deck"] = inspect_deck(ctx.deck_path)
    return ctx.extras["deck"]


@rule("D01", "文件可读与页数一致", "deck", "能正常打开；有 slide_plan 时页数必须一致")
def check_readable(ctx: RuleContext, report: Report) -> None:
    try:
        audit = get_audit(ctx)
    except Exception as exc:
        report.fail("D01", f"无法打开 PPTX：{exc}", "确认文件为有效的 .pptx")
        return
    if ctx.plan:
        want = len(ctx.plan.get("slides") or [])
        got = audit["slide_count"]
        if want != got:
            report.fail("D01", f"计划 {want} 页 ≠ 成品 {got} 页", "重出课件或更新计划")


@rule("D02", "标题上下一致", "deck", "计划页标题必须出现在对应成品页")
def check_titles(ctx: RuleContext, report: Report) -> None:
    if not ctx.plan:
        return
    try:
        audit = get_audit(ctx)
    except Exception:
        return
    deck_slides = audit["slides"]
    for i, p in enumerate(ctx.plan.get("slides") or []):
        if i >= len(deck_slides):
            break
        title = p.get("title", "")
        if title and norm_text(title) not in norm_text(deck_slides[i]["text"]):
            report.fail("D02", f"计划标题未出现在第 {i + 1} 页：{title[:18]}", "对齐计划标题与页面标题", slide=i + 1)


@rule("D03", "分步关键信息落地", "deck", "计划里的关键数字与化学式要出现在成品页")
def check_step_facts(ctx: RuleContext, report: Report) -> None:
    if not ctx.plan:
        return
    try:
        audit = get_audit(ctx)
    except Exception:
        return
    deck_slides = audit["slides"]
    for i, p in enumerate(ctx.plan.get("slides") or []):
        if i >= len(deck_slides):
            break
        st = norm_text(deck_slides[i]["text"])
        for step in p.get("steps") or []:
            content = step.get("content", "")
            tokens = NUM.findall(content)
            tokens += [right for right in FORMULA_TRAPS.values() if right in content]
            if tokens and not any(norm_text(t) in st for t in tokens):
                report.fail(
                    "D03",
                    f"计划分步关键数字/化学式未落到成品：{tokens[:3]}",
                    "重建该页或修改计划",
                    slide=i + 1,
                )


@rule("D04", "多步页有登场动画", "deck", "计划中多步页面必须注入 timing 动画")
def check_timing(ctx: RuleContext, report: Report) -> None:
    if not ctx.plan:
        return
    try:
        audit = get_audit(ctx)
    except Exception:
        return
    for i, p in enumerate(ctx.plan.get("slides") or []):
        if i >= len(audit["slides"]):
            break
        steps = p.get("steps") or []
        clicks = {s.get("click", 0) for s in steps if s.get("click", 0) > 0}
        if len(steps) > 1 and len(clicks) > 1 and not audit["slides"][i]["has_timing"]:
            report.fail("D04", "多步页缺少点击动画 timing", "用 builder 重建或注入 Appear 动画", slide=i + 1)


@rule("D05", "形状不越界", "deck", "所有形状应位于画布范围内（允许 2000 EMU 误差）")
def check_bounds(ctx: RuleContext, report: Report) -> None:
    try:
        audit = get_audit(ctx)
    except Exception:
        return
    for s in audit["slides"]:
        if s["out_of_bounds"]:
            report.warn("D05", f"形状越界：{s['out_of_bounds'][:3]}", "目检该页并内收", slide=s["no"])


@rule("D06", "无空白页", "deck", "每页至少包含文字或图片")
def check_blank(ctx: RuleContext, report: Report) -> None:
    try:
        audit = get_audit(ctx)
    except Exception:
        return
    for s in audit["slides"]:
        if not s["text"].strip() and s["picture_count"] == 0:
            report.fail("D06", "页面无文字也无图片", "删除空白页或补内容", slide=s["no"])


@rule("D07", "成品语言与化学式", "deck", "成品全文扫描禁词与普通数字下标")
def check_deck_language(ctx: RuleContext, report: Report) -> None:
    try:
        audit = get_audit(ctx)
    except Exception:
        return
    for s in audit["slides"]:
        text = s["text"]
        hits = [w for w in BANNED if w in text]
        if hits:
            report.fail("D07", f"禁词：{'、'.join(hits)}", "改写为课堂口语", slide=s["no"])
        for plain, right in FORMULA_TRAPS.items():
            pattern = r"(?<![0-9A-Za-z(=+])" + re.escape(plain) + r"(?!₀₁₂₃₄₅₆₇₈₉⁻⁺)"
            if re.search(pattern, text):
                report.fail("D07", f"化学式「{plain}」应写作「{right}」", "统一 Unicode 下标", slide=s["no"])
