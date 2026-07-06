from __future__ import annotations

from dataclasses import dataclass
import random


def clamp(value: float, minimum: float = 0.0, maximum: float = 1.0) -> float:
    return max(minimum, min(maximum, value))


@dataclass
class StateUpdateConfig:
    correct_delta: float = 0.08
    incorrect_delta: float = -0.04
    lesson_delta: float = 0.14
    confidence_correct_delta: float = 0.08
    confidence_incorrect_delta: float = -0.07
    min_value: float = 0.0
    max_value: float = 1.0


class StateManager:
    def __init__(self, config: StateUpdateConfig | None = None) -> None:
        self.config = config or StateUpdateConfig()

    def understanding_for_problem(self, student: object, target_skills: list[str]) -> float:
        values = [student.knowledge_state.get(skill, 0.0) for skill in target_skills]
        return sum(values) / len(values) if values else 0.0

    def probability_correct(self, student: object, target_skills: list[str]) -> float:
        understanding = self.understanding_for_problem(student, target_skills)
        confidence_effect = 0.15 * (student.confidence - 0.5)
        return clamp(understanding + confidence_effect, 0.05, 0.95)

    def decide_correctness(self, student: object, target_skills: list[str], rng: random.Random) -> bool:
        return rng.random() < self.probability_correct(student, target_skills)

    def apply_assessment_result(self, student: object, target_skills: list[str], correctness: bool) -> None:
        delta = self.config.correct_delta if correctness else self.config.incorrect_delta
        confidence_delta = self.config.confidence_correct_delta if correctness else self.config.confidence_incorrect_delta
        for skill in target_skills:
            current = student.knowledge_state.get(skill, 0.0)
            student.knowledge_state[skill] = clamp(current + delta, self.config.min_value, self.config.max_value)
        student.confidence = clamp(student.confidence + confidence_delta, self.config.min_value, self.config.max_value)

    def apply_lesson(self, student: object, target_skills: list[str]) -> None:
        lesson_gain = self.config.lesson_delta * student.hint_responsiveness
        for skill in target_skills:
            current = student.knowledge_state.get(skill, 0.0)
            student.knowledge_state[skill] = clamp(current + lesson_gain, self.config.min_value, self.config.max_value)
        student.confidence = clamp(student.confidence + lesson_gain * 0.5, self.config.min_value, self.config.max_value)

