from evaluation.error_classifier import classify_error


def test_correct_answer_has_no_error_type() -> None:
    assert classify_error("x = 4", 4, {"sign_error": [-4]}) is None


def test_classifies_configured_error_example() -> None:
    assert classify_error("x = -4", 4, {"sign_error": [-4]}) == "sign_error"


def test_classifies_non_numeric() -> None:
    assert classify_error("not sure", 4, {}) == "non_numeric"

