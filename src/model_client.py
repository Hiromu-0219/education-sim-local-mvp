from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class ModelClient(ABC):
    @abstractmethod
    def generate_teacher_utterance(self, context: dict[str, Any]) -> str:
        raise NotImplementedError

    @abstractmethod
    def generate_student_utterance(self, context: dict[str, Any]) -> str:
        raise NotImplementedError


class DummyModelClient(ModelClient):
    def generate_teacher_utterance(self, context: dict[str, Any]) -> str:
        problem = context.get("problem_prompt", "the problem")
        method = context.get("teaching_method", "worked_example")
        if method == "worked_example":
            return f"Let's solve this step by step: {problem}. First isolate the x term, then divide to find x."
        return f"Think about what operation will undo the equation: {problem}."

    def generate_student_utterance(self, context: dict[str, Any]) -> str:
        answer = context.get("answer")
        is_correct = context.get("correctness")
        confidence = context.get("confidence", 0.5)
        if is_correct:
            return f"I think x = {answer}. I used the inverse operation and it makes sense."
        if confidence < 0.4:
            return f"I'm not sure, but maybe x = {answer}."
        return f"I think the answer is x = {answer}, but I may have made a step error."


class TransformersModelClient(ModelClient):
    def __init__(self, model_name: str = "distilgpt2") -> None:
        try:
            from transformers import pipeline
        except ImportError as exc:
            raise RuntimeError("Install transformers to use model_backend=transformers.") from exc
        self.generator = pipeline("text-generation", model=model_name)

    def _generate(self, prompt: str) -> str:
        try:
            result = self.generator(prompt, max_new_tokens=48, num_return_sequences=1)
            text = result[0].get("generated_text", prompt)
            return text[len(prompt):].strip() or prompt
        except Exception:
            return prompt

    def generate_teacher_utterance(self, context: dict[str, Any]) -> str:
        prompt = f"Teacher explains a linear equation briefly: {context.get('problem_prompt', '')}\nTeacher:"
        return self._generate(prompt)

    def generate_student_utterance(self, context: dict[str, Any]) -> str:
        prompt = f"Student answers x={context.get('answer')} with uncertainty.\nStudent:"
        return self._generate(prompt)


def create_model_client(backend: str, model_name: str | None = None) -> ModelClient:
    if backend == "dummy":
        return DummyModelClient()
    if backend == "transformers":
        return TransformersModelClient(model_name or "distilgpt2")
    raise ValueError(f"Unsupported model backend: {backend}")

