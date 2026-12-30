# -*- coding: utf-8 -*-
"""End-to-end checks: every bundled example must build and pass all rules."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from pptbrain.builder import build_deck
from pptbrain.report import Report
from pptbrain.rules import RuleContext, run_rules

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = sorted((ROOT / "examples").glob("[0-9][0-9]_*"))


class ExampleTests(unittest.TestCase):
    def test_three_examples_exist(self):
        self.assertEqual(len(EXAMPLES), 3)

    def test_each_example_builds_and_passes(self):
        for example in EXAMPLES:
            with self.subTest(example=example.name):
                lesson = json.loads((example / "lesson.json").read_text(encoding="utf-8"))
                plan = json.loads((example / "slide_plan.json").read_text(encoding="utf-8"))

                lesson_rep = run_rules("lesson", RuleContext(lesson=lesson), Report(lesson["topic"]))
                self.assertEqual(lesson_rep.fail_count, 0, [f.message for f in lesson_rep.findings if f.level == "fail"])

                plan_rep = run_rules("plan", RuleContext(plan=plan), Report(plan["topic"]))
                self.assertEqual(plan_rep.fail_count, 0, [f.message for f in plan_rep.findings if f.level == "fail"])

                with tempfile.TemporaryDirectory() as td:
                    out = Path(td) / "demo.pptx"
                    build_deck(plan, out)
                    deck_rep = run_rules(
                        "deck", RuleContext(plan=plan, deck_path=str(out)), Report(plan["topic"])
                    )
                    self.assertEqual(deck_rep.fail_count, 0, [f.message for f in deck_rep.findings if f.level == "fail"])
                    self.assertEqual(deck_rep.warn_count, 0, [f.message for f in deck_rep.findings if f.level == "warn"])


if __name__ == "__main__":
    unittest.main()
