from types import SimpleNamespace

from src.state_manager import StateManager, StateUpdateConfig


def test_lesson_updates_external_state() -> None:
    student = SimpleNamespace(
        knowledge_state={"inverse_operations": 0.3},
        confidence=0.4,
        hint_responsiveness=0.5,
    )
    manager = StateManager(StateUpdateConfig(lesson_delta=0.2))

    before = manager.understanding_for_problem(student, ["inverse_operations"])
    manager.apply_lesson(student, ["inverse_operations"])
    after = manager.understanding_for_problem(student, ["inverse_operations"])

    assert after > before
    assert student.confidence > 0.4


def test_assessment_result_updates_confidence() -> None:
    student = SimpleNamespace(
        knowledge_state={"inverse_operations": 0.3},
        confidence=0.4,
        hint_responsiveness=0.5,
    )
    manager = StateManager()

    manager.apply_assessment_result(student, ["inverse_operations"], True)

    assert student.knowledge_state["inverse_operations"] > 0.3
    assert student.confidence > 0.4

