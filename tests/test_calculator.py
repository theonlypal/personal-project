import pytest

from agentcli.tools.calculator import calculate


def test_basic_precedence():
    assert calculate("2 + 3 * 4") == 14


def test_power_and_parens():
    assert calculate("2 ** 10") == 1024
    assert calculate("(1 + 2) * 3") == 9


def test_unary_minus():
    assert calculate("-5 + 2") == -3


def test_division():
    assert calculate("7 / 2") == 3.5
    assert calculate("7 // 2") == 3
    assert calculate("7 % 2") == 1


def test_rejects_code_execution():
    with pytest.raises(ValueError):
        calculate("__import__('os').system('echo hi')")


def test_rejects_names():
    with pytest.raises(ValueError):
        calculate("foo + 1")
