# -*- coding: utf-8 -*-
"""Language and chemistry-notation rules (C01–C02)."""

from __future__ import annotations

import re

from .base import RuleContext, rule
from ..report import Report

BANNED = (
    "值得注意的是", "综上所述", "总而言之", "众所周知", "让我们", "接下来让我们",
    "赋能", "抓手", "底层逻辑", "闭环", "颗粒度", "沉浸式体验", "有效提升",
    "完美诠释", "深度赋能", "价值输出", "一言以蔽之",
)

FORMULA_TRAPS = {
    "H2O2": "H₂O₂", "FeCl3": "FeCl₃", "Cl2": "Cl₂", "CO2": "CO₂",
    "O2": "O₂", "H2O": "H₂O", "CaCO3": "CaCO₃", "Ca(OH)2": "Ca(OH)₂",
    "SO2": "SO₂", "SO3": "SO₃", "NH3": "NH₃", "N2": "N₂", "H2": "H₂",
    "CuCl2": "CuCl₂", "Ca(ClO)2": "Ca(ClO)₂", "CH4": "CH₄",
}


def _iter_text(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            if k in ("fonts", "theme", "kind", "group", "problem_type", "anim_kind"):
                continue
            yield from _iter_text(v)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            yield from _iter_text(v)


def iter_plan_text(plan: dict):
    for s in plan.get("slides", []):
        parts = [s.get("title", ""), s.get("lead", ""), s.get("subtitle", "")]
        parts += [st.get("content", "") for st in (s.get("steps") or [])]
        yield s.get("no"), " ".join(p for p in parts if p)


def scan_formula(texts: list[str]) -> list[tuple[str, str]]:
    hits = []
    for text in texts:
        for plain, right in FORMULA_TRAPS.items():
            pattern = r"(?<![0-9A-Za-z(=+])" + re.escape(plain) + r"(?!₀₁₂₃₄₅₆₇₈₉⁻⁺)"
            if re.search(pattern, text):
                hits.append((plain, right))
    return sorted(set(hits))


@rule("C01", "去模板化表达", "plan", "拦截报告腔/AI 腔禁词")
def check_banned(ctx: RuleContext, report: Report) -> None:
    for no, text in iter_plan_text(ctx.plan or {}):
        hits = [w for w in BANNED if w in text]
        if hits:
            report.fail("C01", f"禁词：{'、'.join(hits)}", "改写为课堂口语，短句直说", slide=no)


@rule("C02", "化学式规范", "plan", "化学式数字下标使用 Unicode 字符")
def check_formula(ctx: RuleContext, report: Report) -> None:
    for no, text in iter_plan_text(ctx.plan or {}):
        for plain, right in scan_formula([text]):
            report.fail("C02", f"化学式「{plain}」应写作「{right}」", "统一 Unicode 下标", slide=no)
