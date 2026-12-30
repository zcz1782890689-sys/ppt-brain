# -*- coding: utf-8 -*-
"""Core report data structures for ppt-brain."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


LEVEL_TAGS = {"pass": "PASS", "warn": "WARN", "fail": "FAIL"}


@dataclass
class Finding:
    rule: str
    level: str
    message: str
    hint: str = ""
    slide: int | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "rule": self.rule,
            "level": self.level,
            "message": self.message,
            "hint": self.hint,
            "slide": self.slide,
        }


@dataclass
class Report:
    title: str
    findings: list[Finding] = field(default_factory=list)

    def add(self, rule: str, level: str, message: str, hint: str = "", slide: int | None = None) -> None:
        if level not in LEVEL_TAGS:
            raise ValueError(f"unknown level: {level}")
        self.findings.append(Finding(rule, level, message, hint, slide))

    def ok(self, rule: str, message: str, slide: int | None = None) -> None:
        self.add(rule, "pass", message, "", slide)

    def warn(self, rule: str, message: str, hint: str = "", slide: int | None = None) -> None:
        self.add(rule, "warn", message, hint, slide)

    def fail(self, rule: str, message: str, hint: str = "", slide: int | None = None) -> None:
        self.add(rule, "fail", message, hint, slide)

    @property
    def pass_count(self) -> int:
        return sum(1 for f in self.findings if f.level == "pass")

    @property
    def warn_count(self) -> int:
        return sum(1 for f in self.findings if f.level == "warn")

    @property
    def fail_count(self) -> int:
        return sum(1 for f in self.findings if f.level == "fail")

    @property
    def passed(self) -> bool:
        return self.fail_count == 0

    def to_dict(self) -> dict[str, Any]:
        return {
            "title": self.title,
            "passed": self.passed,
            "summary": {
                "pass": self.pass_count,
                "warn": self.warn_count,
                "fail": self.fail_count,
            },
            "findings": [f.to_dict() for f in self.findings],
        }

    def render(self, verbose: bool = True) -> str:
        lines = [f"《{self.title}》体检报告", "=" * 56]
        for f in self.findings:
            if not verbose and f.level == "pass":
                continue
            tag = {"pass": "✓", "warn": "△", "fail": "✗"}[f.level]
            where = f"{f.slide:02d}" if isinstance(f.slide, int) else "全案"
            line = f"  {tag} {f.rule:<4} {where} {f.message}"
            if f.hint:
                line += f" → {f.hint}"
            lines.append(line)
        lines.append("-" * 56)
        lines.append(
            f"通过 {self.pass_count} ｜ 提醒 {self.warn_count} ｜ 不通过 {self.fail_count}"
        )
        lines.append("结论：" + ("可进入下一步。" if self.passed else "先按规则编号修改，再继续。"))
        return "\n".join(lines)
