# -*- coding: utf-8 -*-
"""Lesson-design rules (L01–L08)."""

from __future__ import annotations

from .base import RuleContext, rule
from ..report import Report

OBSERVABLE_VERBS = (
    "说出", "写出", "画出", "设计", "解释", "判断", "鉴别", "计算", "归纳",
    "比较", "分析", "预测", "验证", "完成", "演示", "记录", "整理", "评价",
    "复述", "表达", "举例", "说明", "提出", "筛选", "绘制", "论证",
)
BAD_VERBS = ("掌握", "了解", "理解", "知道", "体会", "感受", "认识", "培养", "提高")
FORBIDDEN_PREFIX = ("使学生", "帮助学生", "让学生", "培养出", "教会")
OBSTACLE_LAYERS = ("知识层面", "方法层面", "思维层面")
DEVELOP_LAYERS = ("知识发展", "能力发展", "观念发展")
SITUATION_FIVE = ("真实性", "驱动性", "适切性", "连贯性", "时效性")
CHAIN_TYPES = ("引入性", "递进性", "探究性", "诊断性")


def _as_list(value) -> list:
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


@rule("L01", "学情三点定位", "lesson", "已知点、障碍点（知识/方法/思维三层）、发展点（知识/能力/观念三层）齐全")
def check_learning_points(ctx: RuleContext, report: Report) -> None:
    lesson = ctx.lesson or {}
    lp = lesson.get("learning_points") or {}
    if not _as_list(lp.get("known")):
        report.fail("L01", "缺「已知点」", "补生活经验、知识基础或技能起点")
    obs = lp.get("obstacle") or {}
    missing = [k for k in OBSTACLE_LAYERS if not obs.get(k)]
    if missing:
        report.fail("L01", "障碍点缺层：" + "、".join(missing), "按知识/方法/思维三层补写学生会在哪里卡住")
    dev = lp.get("develop") or {}
    missing = [k for k in DEVELOP_LAYERS if not dev.get(k)]
    if missing:
        report.fail("L01", "发展点缺层：" + "、".join(missing), "按知识/能力/观念三层补写目标水平")


@rule("L02", "教学目标 ABCD", "lesson", "目标须包含行为主体、可观测动词、条件、程度")
def check_goals(ctx: RuleContext, report: Report) -> None:
    lesson = ctx.lesson or {}
    goals = lesson.get("goals") or []
    if not goals:
        report.fail("L02", "未填写教学目标", "至少写 1 条 ABCD 目标")
        return
    targets = set()
    for i, goal in enumerate(goals, 1):
        tid = goal.get("target") or f"#{i}"
        if not goal.get("target"):
            report.warn("L02", f"目标 {i} 缺 target 编号", "用于活动与评价对齐，例如 T1")
        elif goal["target"] in targets:
            report.fail("L02", f"目标编号重复：{tid}", "每个目标使用唯一编号")
        targets.add(goal.get("target"))
        text = goal.get("text", "")
        if not text:
            report.fail("L02", f"{tid} 缺目标文本", "先写行为动词与核心内容")
            continue
        if any(text.startswith(p) for p in FORBIDDEN_PREFIX):
            report.fail("L02", f"{tid} 行为主体错误：{text[:6]}…", "行为主体应是学生，删掉「使学生/帮助学生」")
        hits = [v for v in OBSERVABLE_VERBS if v in text]
        if not hits:
            report.fail("L02", f"{tid} 没有可观测行为动词", "改用「说出/写出/解释/设计/预测」等")
        elif any(b in text for b in BAD_VERBS):
            report.fail("L02", f"{tid} 含不可观测动词", "把「理解/掌握」改成可观察的表现")
        if not goal.get("condition"):
            report.fail("L02", f"{tid} 缺行为条件", "写清在什么任务或证据下完成")
        if not goal.get("degree"):
            report.fail("L02", f"{tid} 缺行为程度", "写清准确率、数量或质量要求")


@rule("L03", "目标—活动—评价对齐", "lesson", "每条目标均有活动落实、有评价证据回指")
def check_alignment(ctx: RuleContext, report: Report) -> None:
    lesson = ctx.lesson or {}
    goal_ids = {g.get("target") for g in lesson.get("goals", []) if g.get("target")}
    if not goal_ids:
        return
    activities = lesson.get("activities") or []
    evals = lesson.get("evaluations") or lesson.get("evals") or []
    act_ids = {a.get("target") for a in activities}
    eval_ids = {e.get("target") for e in evals}
    miss_act = sorted(goal_ids - act_ids)
    if miss_act:
        report.fail("L03", "这些目标没有对应活动：" + "、".join(miss_act), "把活动挂到具体目标条")
    miss_eval = sorted(goal_ids - eval_ids)
    if miss_eval:
        report.fail("L03", "这些目标没有对应评价：" + "、".join(miss_eval), "每条目标配一条可见证据")
    orphan = sorted((act_ids | eval_ids) - goal_ids, key=str)
    if orphan:
        report.warn("L03", "活动/评价引用了未知目标：" + "、".join(map(str, orphan)), "核对 target 编号")
    for target in sorted(goal_ids, key=str):
        if sum(1 for e in evals if e.get("target") == target) > 1:
            report.warn("L03", f"{target} 对应多条评价", "评价目标与教学目标保持一一对应")


def _grams(text: str) -> set[str]:
    s = "".join(ch for ch in text if ch not in "，。、；：（）()—— 　")
    return {s[i:i + 2] for i in range(len(s) - 1)}


@rule("L04", "教学难点可溯源", "lesson", "难点须来自学情障碍点，不能悬空")
def check_hard_point(ctx: RuleContext, report: Report) -> None:
    lesson = ctx.lesson or {}
    hard = lesson.get("hard") or ""
    obs = (lesson.get("learning_points") or {}).get("obstacle") or {}
    obs_text = " ".join(v for v in obs.values() if v)
    if not hard:
        report.fail("L04", "缺教学难点", "补写难点并说明来自哪一条学情障碍")
        return
    if not obs_text:
        report.fail("L04", "缺学情障碍点，无法溯源难点", "先补 S1 障碍点")
        return
    declared = lesson.get("hard_from")
    if declared:
        miss = [x for x in _as_list(declared) if x not in obs_text]
        if miss:
            report.fail("L04", "hard_from 未在障碍点原句中找到", "让难点声明对应 S1 原句")
        return
    overlap = len(_grams(hard) & _grams(obs_text)) / max(1, len(_grams(hard)))
    if overlap < 0.3:
        report.fail("L04", f"难点与障碍点关键词重合率仅 {overlap:.0%}", "补 hard_from 或重写难点来源")
    elif overlap < 0.5:
        report.warn("L04", f"难点与障碍点关键词重合率 {overlap:.0%}", "建议用 hard_from 显式声明来源")


@rule("L05", "教材与课标定位", "lesson", "写清教材位置、课标三层要求与栏目功能")
def check_textbook(ctx: RuleContext, report: Report) -> None:
    lesson = ctx.lesson or {}
    tb = lesson.get("textbook") or {}
    if not tb.get("macro"):
        report.fail("L05", "缺教材宏观位置", "写清册次、章、节、页码与起始课地位")
    layers = tb.get("layers") or {}
    for key in ("内容要求", "学业要求", "教学提示"):
        if not layers.get(key):
            report.fail("L05", f"缺课标「{key}」", "按官方课标逐条对应")
    columns = tb.get("columns") or {}
    if not columns:
        report.fail("L05", "未逐栏说明教材栏目功能", "至少列出本课用到的栏目及其教学功能")
    elif any(not v for v in columns.values()):
        report.fail("L05", "存在只有栏目名、没有功能说明的条目", "写清栏目对认知建构或能力培养的作用")


@rule("L06", "情境五特征", "lesson", "真实性、驱动性、适切性、连贯性、时效性及素材—知识—难点对齐")
def check_situation(ctx: RuleContext, report: Report) -> None:
    lesson = ctx.lesson or {}
    sit = lesson.get("situation") or {}
    feats = sit.get("features") or {}
    missing = [k for k in SITUATION_FIVE if not feats.get(k)]
    if missing:
        report.fail("L06", "情境缺筛选理由：" + "、".join(missing), "逐条说明情境特征")
    if not _as_list(sit.get("alignment")):
        report.fail("L06", "情境缺「素材要素—知识点—难点」对齐句", "写出情境中的哪一处对应哪个知识点")


@rule("L07", "问题链四特征", "lesson", "指向性、递进性、启发性、系统性及四类型约束")
def check_chain(ctx: RuleContext, report: Report) -> None:
    lesson = ctx.lesson or {}
    chain = lesson.get("problem_chain") or []
    goal_ids = {g.get("target") for g in lesson.get("goals", []) if g.get("target")}
    if not chain:
        report.fail("L07", "未建立问题链", "先立主问题，再分引入/递进/探究/诊断")
        return
    for i, p in enumerate(chain, 1):
        if not p.get("q"):
            report.fail("L07", f"第 {i} 问缺问题文本")
        if not p.get("target"):
            report.fail("L07", f"第 {i} 问未挂目标", "每问标注对应目标条")
        elif goal_ids and p["target"] not in goal_ids:
            report.fail("L07", f"第 {i} 问目标 {p['target']} 不存在", "对齐 goals.target")
        if p.get("type") not in CHAIN_TYPES:
            report.fail("L07", f"第 {i} 问类型不合法", "使用 引入性/递进性/探究性/诊断性")
    types = [p.get("type") for p in chain if p.get("type")]
    if types and types[0] != "引入性":
        report.fail("L07", "问题链未用引入性开篇", "把引入性主问题放首位")
    if "诊断性" in types and types[-1] != "诊断性":
        report.fail("L07", "问题链未用诊断性收尾", "把反例/陷阱诊断放到最后")
    if "探究性" in types and "诊断性" in types and types.index("探究性") > types.index("诊断性"):
        report.fail("L07", "探究性晚于诊断性", "先探究证据，再诊断反例")
    if "递进性" not in types:
        report.fail("L07", "缺递进性追问", "中段至少安排一次前后依赖的追问")
    if not any(p.get("evidence") for p in chain):
        report.fail("L07", "全是可猜的问题，缺证据问", "至少一问必须拿实验或文本证据才能回答")
    if not {"引入性", "递进性"} <= set(types):
        report.fail("L07", "问题类型配置不全", "至少包含引入性与递进性")
    if lesson.get("kind") == "experiment" and "探究性" not in types:
        report.fail("L07", "实验课问题链缺探究性", "补变量控制或对照实验追问")
    for p in chain:
        q = p.get("q", "")
        if p.get("type") == "探究性" and not any(k in q for k in ("变量", "对照")):
            report.fail("L07", "探究性追问缺变量或对照意识", "补「如何控制变量/如何设置对照」")
        if p.get("type") == "诊断性" and not any(k in q for k in ("反例", "陷阱")):
            report.fail("L07", "诊断性追问缺反例出口", "设置陷阱后给出反例重建证据链")


@rule("L08", "板书设计", "lesson", "主板书与副板书均须给出")
def check_board(ctx: RuleContext, report: Report) -> None:
    lesson = ctx.lesson or {}
    board = lesson.get("board") or {}
    if not _as_list(board.get("main")):
        report.fail("L08", "缺主板书", "补核心概念、方程式或结构图")
    if not _as_list(board.get("side")):
        report.fail("L08", "缺副板书", "补学生生成、易错点或数据记录")
