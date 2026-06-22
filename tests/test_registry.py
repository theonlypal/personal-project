import json

from agentcli.tools import registry


def test_expected_tools_present():
    assert set(registry.AVAILABLE_TOOLS) == {
        "calculator",
        "read_file",
        "list_dir",
        "http_get",
    }


def test_dispatch_calculator():
    assert registry.dispatch("calculator", {"expression": "6 * 7"}) == "42"


def test_dispatch_unknown_tool():
    assert registry.dispatch("nope", {}).startswith("ERROR")


def test_dispatch_bad_params():
    assert registry.dispatch("calculator", {"wrong": "1"}).startswith("ERROR")


def test_calculator_error_is_returned_not_raised():
    assert registry.dispatch("calculator", {"expression": "1 +"}).startswith("ERROR")


def test_definitions_are_valid_json():
    parsed = json.loads(registry.definitions_json())
    assert isinstance(parsed, list)
    assert {t["name"] for t in parsed} == set(registry.AVAILABLE_TOOLS)
