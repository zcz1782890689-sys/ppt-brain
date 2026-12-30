# -*- coding: utf-8 -*-
"""Command line entry point for ppt-brain."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .builder import build_deck
from .report import Report
from .rules import RuleContext, count_rules, run_rules, specs


def _load(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _emit(report: Report, as_json: bool, brief: bool) -> int:
    if as_json:
        print(json.dumps(report.to_dict(), ensure_ascii=False, indent=2))
    else:
        print(report.render(verbose=not brief))
    return 0 if report.passed else 1


def cmd_lesson(args) -> int:
    lesson = _load(args.path)
    report = Report(lesson.get("topic", Path(args.path).stem))
    run_rules("lesson", RuleContext(lesson=lesson), report)
    return _emit(report, args.json, args.brief)


def cmd_plan(args) -> int:
    plan = _load(args.path)
    report = Report(plan.get("topic", Path(args.path).stem))
    ctx = RuleContext(plan=plan)
    run_rules("plan", ctx, report)
    return _emit(report, args.json, args.brief)


def cmd_deck(args) -> int:
    plan = _load(args.plan) if args.plan else None
    title = plan.get("topic") if plan else Path(args.path).stem
    report = Report(title or "")
    ctx = RuleContext(plan=plan, deck_path=args.path)
    run_rules("deck", ctx, report)
    return _emit(report, args.json, args.brief)


def cmd_build(args) -> int:
    plan = _load(args.plan)
    out = build_deck(plan, args.output)
    print(f"已生成：{out}")
    return 0


def cmd_rules(args) -> int:
    rows = specs(args.scope)
    print("| 规则 | 名称 | 范围 | 说明 |")
    print("|---|---|---|---|")
    for sp in rows:
        print(f"| {sp.id} | {sp.name} | {sp.scope} | {sp.description} |")
    print(f"\n共 {len(rows)} 条规则")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="pptbrain", description="化学教学设计与 python-pptx 课件校验工具")
    ap.add_argument("--version", action="version", version=f"ppt-brain {__version__}")
    sub = ap.add_subparsers(dest="command", required=True)

    p = sub.add_parser("lesson", help="校验教案 JSON")
    lp = p.add_subparsers(dest="action", required=True)
    c = lp.add_parser("check", help="运行教学设计规则")
    c.add_argument("path")
    c.add_argument("--json", action="store_true")
    c.add_argument("--brief", action="store_true", help="只显示警告与不通过")
    c.set_defaults(func=cmd_lesson)

    p = sub.add_parser("plan", help="校验 slide_plan JSON")
    pp = p.add_subparsers(dest="action", required=True)
    c = pp.add_parser("check", help="运行分步/版式/语言规则")
    c.add_argument("path")
    c.add_argument("--json", action="store_true")
    c.add_argument("--brief", action="store_true")
    c.set_defaults(func=cmd_plan)

    p = sub.add_parser("deck", help="校验 .pptx 成品")
    pd = p.add_subparsers(dest="action", required=True)
    c = pd.add_parser("check", help="用 python-pptx 核对成品")
    c.add_argument("path")
    c.add_argument("--plan", help="对应 slide_plan JSON；提供后启用标题/分步/动画比对")
    c.add_argument("--json", action="store_true")
    c.add_argument("--brief", action="store_true")
    c.set_defaults(func=cmd_deck)

    p = sub.add_parser("build", help="由 slide_plan JSON 生成可编辑课件")
    p.add_argument("plan")
    p.add_argument("-o", "--output", required=True)
    p.set_defaults(func=cmd_build)

    p = sub.add_parser("rules", help="列出全部校验规则")
    p.add_argument("--scope", choices=["lesson", "plan", "deck"])
    p.set_defaults(func=cmd_rules)

    args = ap.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
