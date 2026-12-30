# -*- coding: utf-8 -*-
"""Regression tests for the rule engine."""

from __future__ import annotations

import copy
import json
import tempfile
import unittest
from pathlib import Path

from pptx import Presentation
from pptx.util import Inches

from pptbrain.report import Report
from pptbrain.rules import RuleContext, run_rules

ROOT = Path(__file__).resolve().parents[1]
EX1 = ROOT / "examples" / "01_reaction_rate"


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


class LessonRuleTests(unittest.TestCase):
    def test_lesson_passes(self):
        lesson = load(EX1 / "lesson.json")
        rep = run_rules("lesson", RuleContext(lesson=lesson), Report("测试"))
        self.assertTrue(rep.passed, [f.message for f in rep.findings if f.level == "fail"])

    def test_missing_obstacle_fails_l01(self):
        lesson = copy.deepcopy(load(EX1 / "lesson.json"))
        lesson["learning_points"].pop("obstacle")
        rep = run_rules("lesson", RuleContext(lesson=lesson), Report("测试"))
        self.assertFalse(rep.passed)
        self.assertTrue(any(f.rule == "L01" and f.level == "fail" for f in rep.findings))

    def test_goal_without_measurable_expression_fails_l02(self):
        lesson = copy.deepcopy(load(EX1 / "lesson.json"))
        lesson["goals"][0]["text"] = "学生认识化学反应速率。"
        lesson["goals"][0]["degree"] = "理解即可。"
        rep = run_rules("lesson", RuleContext(lesson=lesson), Report("测试"))
        self.assertTrue(any(f.rule == "L02" and f.level == "fail" for f in rep.findings))


class PlanRuleTests(unittest.TestCase):
    def run_plan(self, plan: dict) -> Report:
        return run_rules("plan", RuleContext(plan=plan), Report("测试"))

    def test_plan_passes(self):
        rep = self.run_plan(load(EX1 / "slide_plan.json"))
        self.assertTrue(rep.passed, [f.message for f in rep.findings if f.level == "fail"])

    def test_same_click_phenomenon_and_analysis_fails_s07(self):
        plan = copy.deepcopy(load(EX1 / "slide_plan.json"))
        plan["slides"][2]["steps"][0]["content"] = "现象：气泡增多；分析：催化剂加快反应"
        rep = self.run_plan(plan)
        self.assertTrue(any(f.rule == "S07" and f.level == "fail" for f in rep.findings))

    def test_answer_not_last_fails_s08(self):
        plan = copy.deepcopy(load(EX1 / "slide_plan.json"))
        steps = plan["slides"][4]["steps"]
        steps[2], steps[3] = steps[3], steps[2]
        rep = self.run_plan(plan)
        self.assertTrue(any(f.rule == "S08" and f.level == "warn" for f in rep.findings))

    def test_plain_number_formula_fails_c02(self):
        plan = copy.deepcopy(load(EX1 / "slide_plan.json"))
        plan["slides"][2]["steps"][0]["content"] = "现象：H2O2 分解加快"
        rep = self.run_plan(plan)
        self.assertTrue(any(f.rule == "C02" and f.level == "fail" for f in rep.findings))

    def test_report_like_phrase_fails_c01(self):
        plan = copy.deepcopy(load(EX1 / "slide_plan.json"))
        plan["slides"][2]["steps"][0]["content"] = "综上所述，反应变快"
        rep = self.run_plan(plan)
        self.assertTrue(any(f.rule == "C01" and f.level == "fail" for f in rep.findings))


class DeckRuleTests(unittest.TestCase):
    def test_out_of_bounds_shape_fails_d05(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "bad.pptx"
            prs = Presentation()
            prs.slide_width = Inches(13.333)
            prs.slide_height = Inches(7.5)
            slide = prs.slides.add_slide(prs.slide_layouts[6])
            slide.shapes.add_textbox(Inches(13.2), Inches(1), Inches(1), Inches(0.5)).text = "越界"
            prs.save(path)
            rep = run_rules("deck", RuleContext(deck_path=str(path)), Report("测试"))
            self.assertTrue(any(f.rule == "D05" and f.level == "warn" for f in rep.findings))


if __name__ == "__main__":
    unittest.main()
