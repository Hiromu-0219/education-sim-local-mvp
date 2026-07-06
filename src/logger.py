from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd
from pydantic import BaseModel, Field


class EventLog(BaseModel):
    experiment_id: str
    turn_id: int
    timestamp: str
    phase: str
    actor: str
    student_id: str | None = None
    problem_id: str | None = None
    teaching_method: str | None = None
    utterance: str = ""
    answer: float | str | None = None
    correctness: bool | None = None
    error_type: str | None = None
    understanding_before: float | None = None
    understanding_after: float | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class ExperimentLogger:
    def __init__(self, output_dir: Path, experiment_id: str) -> None:
        self.output_dir = output_dir
        self.experiment_id = experiment_id
        self.events: list[EventLog] = []
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def add(self, event: EventLog) -> None:
        self.events.append(event)

    def write_jsonl(self) -> Path:
        path = self.output_dir / f"{self.experiment_id}.jsonl"
        with path.open("w", encoding="utf-8") as f:
            for event in self.events:
                f.write(json.dumps(event.model_dump(), ensure_ascii=False) + "\n")
        return path

    def write_csv(self) -> Path:
        path = self.output_dir / f"{self.experiment_id}.csv"
        rows = [event.model_dump() for event in self.events]
        pd.DataFrame(rows).to_csv(path, index=False)
        return path

