from __future__ import annotations

from collections import Counter
from typing import Iterable


def accuracy(events: Iterable[dict]) -> float:
    scored = [event for event in events if event.get("correctness") is not None and event.get("actor") == "student"]
    if not scored:
        return 0.0
    return sum(1 for event in scored if event.get("correctness") is True) / len(scored)


def error_counts(events: Iterable[dict]) -> dict[str, int]:
    return dict(Counter(event.get("error_type") for event in events if event.get("error_type")))

