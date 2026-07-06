from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import random
from typing import Any

import yaml
from pydantic import BaseModel, Field

from evaluation.error_classifier import classify_error
from src.logger import EventLog, ExperimentLogger
from src.model_client import create_model_client
from src.prompt_builder import student_context, teacher_context
from src.report_generator import write_markdown_report
from src.state_manager import StateManager, StateUpdateConfig


class StudentProfile(BaseModel):
    student_id: str
    display_name: str
    knowledge_state: dict[str, float]
    error_tendency: dict[str, float]
    confidence: float
    hint_responsiveness: float


class Problem(BaseModel):
    problem_id: str
    prompt: str
    equation: str
    correct_answer: float
    target_skills: list[str]
    error_examples: dict[str, list[float]] = Field(default_factory=dict)


class ExperimentConfig(BaseModel):
    experiment_id: str
    random_seed: int = 42
    model_backend: str = "dummy"
    model_name: str | None = None
    output_dir: str = "logs"
    teaching_method: str = "worked_example"
    lesson_rounds: int = 1
    pre_test_problem_ids: list[str]
    lesson_problem_ids: list[str]
    post_test_problem_ids: list[str]
    state_update: dict[str, float] = Field(default_factory=dict)


def load_yaml(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_experiment(root: Path) -> tuple[ExperimentConfig, list[StudentProfile], dict[str, Problem]]:
    config = ExperimentConfig(**load_yaml(root / "configs" / "experiment.yaml"))
    students = [StudentProfile(**item) for item in load_yaml(root / "configs" / "students.yaml")["students"]]
    problems = {
        item["problem_id"]: Problem(**item)
        for item in load_yaml(root / "configs" / "problems.yaml")["problems"]
    }
    return config, students, problems


class Orchestrator:
    def __init__(self, root: Path) -> None:
        self.root = root
        self.config, self.students, self.problems = load_experiment(root)
        self.rng = random.Random(self.config.random_seed)
        self.model_client = create_model_client(self.config.model_backend, self.config.model_name)
        self.state_manager = StateManager(StateUpdateConfig(**self.config.state_update))
        self.logger = ExperimentLogger(root / self.config.output_dir, self.config.experiment_id)
        self.turn_id = 0

    def run(self) -> dict[str, Path]:
        for student in self.students:
            self._run_phase("pre_test", student, self.config.pre_test_problem_ids)
            for _ in range(self.config.lesson_rounds):
                self._run_lesson(student, self.config.lesson_problem_ids)
            self._run_phase("post_test", student, self.config.post_test_problem_ids)

        jsonl = self.logger.write_jsonl()
        csv = self.logger.write_csv()
        report = write_markdown_report(self.logger.output_dir, self.config.experiment_id, self.logger.events)
        return {"jsonl": jsonl, "csv": csv, "report": report}

    def _next_turn(self) -> int:
        self.turn_id += 1
        return self.turn_id

    def _timestamp(self) -> str:
        return datetime.now(timezone.utc).isoformat()

    def _run_phase(self, phase: str, student: StudentProfile, problem_ids: list[str]) -> None:
        for problem_id in problem_ids:
            problem = self.problems[problem_id]
            understanding_before = self.state_manager.understanding_for_problem(student, problem.target_skills)
            correctness = self.state_manager.decide_correctness(student, problem.target_skills, self.rng)
            answer = problem.correct_answer if correctness else self._sample_wrong_answer(student, problem)
            error_type = classify_error(answer, problem.correct_answer, problem.error_examples)
            utterance = self.model_client.generate_student_utterance(
                student_context(student, problem, answer, correctness)
            )
            self.state_manager.apply_assessment_result(student, problem.target_skills, correctness)
            understanding_after = self.state_manager.understanding_for_problem(student, problem.target_skills)
            self.logger.add(EventLog(
                experiment_id=self.config.experiment_id,
                turn_id=self._next_turn(),
                timestamp=self._timestamp(),
                phase=phase,
                actor="student",
                student_id=student.student_id,
                problem_id=problem.problem_id,
                teaching_method=self.config.teaching_method,
                utterance=utterance,
                answer=answer,
                correctness=correctness,
                error_type=error_type,
                understanding_before=understanding_before,
                understanding_after=understanding_after,
                metadata={"target_skills": problem.target_skills, "prompt": problem.prompt},
            ))

    def _run_lesson(self, student: StudentProfile, problem_ids: list[str]) -> None:
        for problem_id in problem_ids:
            problem = self.problems[problem_id]
            understanding_before = self.state_manager.understanding_for_problem(student, problem.target_skills)
            utterance = self.model_client.generate_teacher_utterance(
                teacher_context(student, problem, self.config.teaching_method)
            )
            self.state_manager.apply_lesson(student, problem.target_skills)
            understanding_after = self.state_manager.understanding_for_problem(student, problem.target_skills)
            self.logger.add(EventLog(
                experiment_id=self.config.experiment_id,
                turn_id=self._next_turn(),
                timestamp=self._timestamp(),
                phase="lesson",
                actor="teacher",
                student_id=student.student_id,
                problem_id=problem.problem_id,
                teaching_method=self.config.teaching_method,
                utterance=utterance,
                answer=None,
                correctness=None,
                error_type=None,
                understanding_before=understanding_before,
                understanding_after=understanding_after,
                metadata={"target_skills": problem.target_skills, "prompt": problem.prompt},
            ))

    def _sample_wrong_answer(self, student: StudentProfile, problem: Problem) -> float:
        weighted_error_types = list(student.error_tendency.items())
        total = sum(max(weight, 0.0) for _, weight in weighted_error_types)
        pick = self.rng.random() * total if total > 0 else 0
        cumulative = 0.0
        selected = "arithmetic_error"
        for error_type, weight in weighted_error_types:
            cumulative += max(weight, 0.0)
            if pick <= cumulative:
                selected = error_type
                break

        examples = problem.error_examples.get(selected) or []
        if examples:
            return float(self.rng.choice(examples))
        return float(problem.correct_answer + self.rng.choice([-2, -1, 1, 2, 3]))

