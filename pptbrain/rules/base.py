# -*- coding: utf-8 -*-
"""Rule registry and shared context."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Literal

from ..report import Report

Scope = Literal["lesson", "plan", "deck"]


@dataclass(frozen=True)
class RuleSpec:
    id: str
    name: str
    scope: Scope
    description: str


@dataclass
class RuleContext:
    lesson: dict | None = None
    plan: dict | None = None
    deck_path: str | None = None
    extras: dict = field(default_factory=dict)


RuleFn = Callable[[RuleContext, Report], None]

_RULES: dict[Scope, list[tuple[RuleSpec, RuleFn]]] = {"lesson": [], "plan": [], "deck": []}


def rule(rule_id: str, name: str, scope: Scope, description: str = ""):
    """Register a rule function. Rules only emit warn/fail; a clean pass is added automatically."""

    def decorator(fn: RuleFn) -> RuleFn:
        _RULES[scope].append((RuleSpec(rule_id, name, scope, description), fn))
        return fn

    return decorator


def specs(scope: Scope | None = None) -> list[RuleSpec]:
    if scope is None:
        return [s for items in _RULES.values() for s, _ in items]
    return [s for s, _ in _RULES[scope]]


def count_rules(scope: Scope) -> int:
    return len(_RULES[scope])


def run_rules(scope: Scope, ctx: RuleContext, report: Report | None = None) -> Report:
    report = report or Report(ctx.plan.get("topic", "") if ctx.plan else ctx.lesson.get("topic", "") if ctx.lesson else "")
    for spec, fn in _RULES[scope]:
        before = len(report.findings)
        fn(ctx, report)
        added = report.findings[before:]
        if not any(f.rule == spec.id and f.level in ("warn", "fail") for f in added):
            report.ok(spec.id, f"{spec.name}：通过")
        elif not any(f.level == "fail" for f in added) and not any(
            f.rule == spec.id and f.level == "pass" for f in added
        ):
            # warnings already explain the issue; do not add a misleading pass
            pass
    return report
