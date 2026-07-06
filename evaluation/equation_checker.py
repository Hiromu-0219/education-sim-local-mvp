from __future__ import annotations

from fractions import Fraction
import re
from typing import Any


NUMBER_PATTERN = re.compile(r"-?\d+(?:\.\d+)?(?:/\d+(?:\.\d+)?)?")


def parse_numeric_answer(answer: Any) -> float | None:
    """Extract a numeric answer from common student answer formats."""
    if answer is None:
        return None
    if isinstance(answer, int | float):
        return float(answer)

    text = str(answer).strip().lower()
    text = text.replace("x", "").replace("=", " ")
    match = NUMBER_PATTERN.search(text)
    if not match:
        return None

    token = match.group(0)
    try:
        if "/" in token:
            return float(Fraction(token))
        return float(token)
    except (ValueError, ZeroDivisionError):
        return None


def is_correct_answer(answer: Any, correct_answer: float, tolerance: float = 1e-6) -> bool:
    parsed = parse_numeric_answer(answer)
    if parsed is None:
        return False
    return abs(parsed - float(correct_answer)) <= tolerance

