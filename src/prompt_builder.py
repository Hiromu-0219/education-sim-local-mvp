from __future__ import annotations

from typing import Any


def teacher_context(student: Any, problem: Any, teaching_method: str) -> dict[str, Any]:
    return {
        "student_id": student.student_id,
        "problem_id": problem.problem_id,
        "problem_prompt": problem.prompt,
        "target_skills": problem.target_skills,
        "teaching_method": teaching_method,
        "knowledge_state": student.knowledge_state,
        "confidence": student.confidence,
    }


def student_context(student: Any, problem: Any, answer: float, correctness: bool) -> dict[str, Any]:
    return {
        "student_id": student.student_id,
        "problem_id": problem.problem_id,
        "problem_prompt": problem.prompt,
        "answer": answer,
        "correctness": correctness,
        "confidence": student.confidence,
    }

