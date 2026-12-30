# -*- coding: utf-8 -*-
"""Import rule modules for their registration side effects."""

from .base import RuleContext, RuleSpec, rule, run_rules, specs, count_rules  # noqa: F401
from . import lesson_rules  # noqa: F401
from . import slide_rules  # noqa: F401
from . import layout_rules  # noqa: F401
from . import language_rules  # noqa: F401
from . import deck_rules  # noqa: F401
