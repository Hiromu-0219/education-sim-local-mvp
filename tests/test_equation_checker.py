from evaluation.equation_checker import is_correct_answer, parse_numeric_answer


def test_parse_numeric_answer_extracts_x_value() -> None:
    assert parse_numeric_answer("x = 18") == 18
    assert parse_numeric_answer("answer: 4") == 4
    assert parse_numeric_answer("x = 3/2") == 1.5


def test_is_correct_answer_with_tolerance() -> None:
    assert is_correct_answer("x = 4.0000001", 4)
    assert not is_correct_answer("x = 5", 4)
    assert not is_correct_answer("I do not know", 4)

