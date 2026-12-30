# -*- coding: utf-8 -*-
"""Slide-plan rules (S01–S10): instructional-design gates + click-step discipline."""

from __future__ import annotations

from .base import RuleContext, rule
from ..report import Report

KIND_EXEMPT = {"cover", "divider", "roadmap", "ending"}
PHEN_WORDS = ("现象", "结果")
ANALYSIS_WORDS = ("分析", "结论", "本质")


def _slides(ctx: RuleContext) -> list[dict]:
    return (ctx.plan or {}).get("slides") or []


@rule("S01", "存在封面页", "plan", "计划第一屏应为封面")
def check_cover(ctx: RuleContext, report: Report) -> None:
    kinds = [s.get("kind") for s in _slides(ctx)]
    if "cover" not in kinds:
        report.fail("S01", "无封面页", "首页声明 kind=cover")


@rule("S02", "学练交织", "plan", "每个含知识/实验内容的板块，必须有随堂练习页")
def check_section_exercise(ctx: RuleContext, report: Report) -> None:
    sections: dict[str, list[dict]] = {}
    for s in _slides(ctx):
        sec = s.get("section") or "导入"
        sections.setdefault(sec, []).append(s)
    for sec, pages in sections.items():
        has_content = any(p.get("kind") in ("content", "experiment") for p in pages)
        has_exercise = any(p.get("kind") == "exercise" for p in pages)
        if has_content and not has_exercise:
            report.fail("S02", f"板块「{sec}」有知识/实验页但无小练页", "在板块末尾加 kind=exercise 页面")


@rule("S03", "情境回访", "plan", "情境至少回访 3 次，避免导入后消失")
def check_revisit(ctx: RuleContext, report: Report) -> None:
    n = sum(1 for s in _slides(ctx) if s.get("revisit"))
    if n < 3:
        report.fail("S03", f"情境回访仅 {n} 处（要求 ≥3）", "在环节结束处补回访句并标记 revisit=true")


@rule("S04", "证据问题", "plan", "至少有一处需要证据回答的探究/诊断性问题")
def check_evidence_question(ctx: RuleContext, report: Report) -> None:
    ok = any(
        s.get("evidence") and s.get("problem_type") in ("探究性", "诊断性")
        for s in _slides(ctx)
    )
    if not ok:
        report.fail("S04", "无必须拿证据回答的问题", "至少一页标记 evidence=true 且 problem_type 为探究性/诊断性")


@rule("S05", "习题证据动作", "plan", "习题页须有可见证据或评价动作")
def check_exercise_evidence(ctx: RuleContext, report: Report) -> None:
    if not any(s.get("kind") == "exercise" and s.get("evidence") for s in _slides(ctx)):
        report.fail("S05", "习题页无证据动作", "标记 evidence=true，并安排答案点击、互评或板演")


@rule("S06", "目标覆盖", "plan", "知识/实验/练习页应标注对应目标")
def check_targets(ctx: RuleContext, report: Report) -> None:
    for s in _slides(ctx):
        if s.get("kind") not in KIND_EXEMPT and not s.get("targets"):
            report.warn("S06", f"「{s.get('title', '')[:16]}…」未标注对应目标", "声明 targets，例如 [\"T1\"]", slide=s.get("no"))


@rule("S07", "现象与分析分步", "plan", "同一个点击组不能同时给出实验现象和分析结论")
def check_stepwise(ctx: RuleContext, report: Report) -> None:
    for s in _slides(ctx):
        if s.get("kind") not in ("content", "experiment"):
            continue
        steps = s.get("steps") or []
        contents = [st.get("content", "") for st in steps]
        joined = " ".join(contents)
        has_phen = any(k in joined for k in PHEN_WORDS)
        has_an = any(k in joined for k in ANALYSIS_WORDS)
        if not steps and (s.get("has_image") or "实验" in s.get("title", "")):
            report.warn("S07", f"「{s.get('title', '')[:16]}…」无分步点击组", "把屏显内容拆成 steps", slide=s.get("no"))
        if has_phen and has_an:
            same_group = any(
                any(p in c for p in PHEN_WORDS) and any(a in c for a in ANALYSIS_WORDS)
                for c in contents
            )
            if same_group or len(steps) < 2:
                report.fail("S07", "现象与分析同组出现", "拆成两次点击：先现象，后分析/结论", slide=s.get("no"))


@rule("S08", "答案独立且最后", "plan", "练习题答案必须单独成组，并放在最后一次点击")
def check_answer_last(ctx: RuleContext, report: Report) -> None:
    for s in _slides(ctx):
        if s.get("kind") != "exercise":
            continue
        steps = s.get("steps") or []
        if not steps:
            report.fail("S08", "习题页没有步骤", "把题目解析和答案拆成 steps", slide=s.get("no"))
            continue
        groups = [st.get("group", "") for st in steps]
        contents = [st.get("content", "") for st in steps]
        has_ans = any(g.endswith("_ans") for g in groups) or any("答案" in c for c in contents)
        if not has_ans:
            report.fail("S08", "答案未声明独立点击组", "使用 group=a_ans 或 content 以「答案：」开头", slide=s.get("no"))
        elif not (groups[-1].endswith("_ans") or "答案" in contents[-1] or contents[-1].startswith("答")):
            report.warn("S08", "答案不在最后一次点击", "把答案步骤移到最后", slide=s.get("no"))


@rule("S09", "动画克制", "plan", "课堂课件只使用 Appear 出现动画")
def check_animation_kind(ctx: RuleContext, report: Report) -> None:
    for s in _slides(ctx):
        ak = s.get("anim_kind")
        if ak and ak != "appear":
            report.fail("S09", f"出现非 Appear 动画：{ak}", "改为 appear 或删除动画", slide=s.get("no"))


@rule("S10", "页码连续", "plan", "slide.no 唯一且连续")
def check_numbering(ctx: RuleContext, report: Report) -> None:
    nums = [s.get("no") for s in _slides(ctx)]
    if any(not isinstance(n, int) for n in nums):
        report.fail("S10", "存在缺页码的页面", "为每页填写整数 no")
        return
    if len(nums) != len(set(nums)):
        report.fail("S10", "页码重复", "保证每页 no 唯一")
    elif nums != list(range(1, len(nums) + 1)):
        report.warn("S10", "页码不是从 1 开始连续递增", "按顺序重编 no")
