from __future__ import annotations

from typing import Any

from evaluation.equation_checker import is_correct_answer, parse_numeric_answer


def classify_error(answer: Any, correct_answer: float, error_examples: dict[str, list[float]] | None = None) -> str | None:
    if is_correct_answer(answer, correct_answer):
        return None

    parsed = parse_numeric_answer(answer)
    if parsed is None:
        return "non_numeric"

    for error_type, examples in (error_examples or {}).items():
        if any(abs(parsed - float(example)) <= 1e-6 for example in examples):
            return error_type

    if parsed == -float(correct_answer):
        return "sign_error"
    if abs(parsed) < abs(float(correct_answer)) and float(correct_answer) != 0:
        return "inverse_operation_error"
    return "arithmetic_error"

