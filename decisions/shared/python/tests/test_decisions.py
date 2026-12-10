import pytest

from firmable_client.decisions import SUBJECT_KEYS, answer_from, check_tools, compare

CATALOGUE = {"tools": [
    {"name": "acme_widget_is_blue", "subject": "company",
     "input_schema": {"properties": {"domain": {}, "colour": {}, "shade": {}}, "required": ["domain", "colour"]}},
    {"name": "acme_person_is_tall", "subject": "person",
     "input_schema": {"properties": {"person_id": {}}, "required": ["person_id"]}},
]}


@pytest.mark.parametrize("answer,want,expected", [
    ("unknown", "yes", "unknown"),
    ("unknown", "no", "unknown"),
    (None, "yes", "error"),
    ("maybe", "no", "error"),
    ("no", "no", "pass"),
    ("yes", "yes", "pass"),
    ("no", "yes", "fail"),
    ("yes", "no", "fail"),
])
def test_compare_never_treats_unknown_as_no(answer, want, expected):
    assert compare(answer, want) == expected


def test_check_tools_accepts_a_valid_check():
    checks = [{"tool": "acme_widget_is_blue", "inputs": {"colour": "blue", "shade": "navy"}}]
    assert check_tools(CATALOGUE, checks, "company") == []


def test_check_tools_flags_a_tool_not_in_the_catalogue():
    problems = check_tools(CATALOGUE, [{"tool": "acme_unknown_tool"}], "company")
    assert problems == ["Decision tool 'acme_unknown_tool' is not in the current tool list from GET /decisions."]


def test_check_tools_flags_a_tool_about_another_subject():
    problems = check_tools(CATALOGUE, [{"tool": "acme_person_is_tall", "inputs": {}}], "company")
    assert problems == ["Decision tool 'acme_person_is_tall' answers about person, not a company."]


def test_check_tools_flags_an_input_key_the_tool_does_not_accept():
    checks = [{"tool": "acme_widget_is_blue", "inputs": {"colour": "blue", "size": "large"}}]
    assert check_tools(CATALOGUE, checks, "company") == [
        "Decision tool 'acme_widget_is_blue' does not accept input(s): size."]


def test_check_tools_flags_a_subject_key_given_as_an_input():
    assert "domain" in SUBJECT_KEYS and "company_id" in SUBJECT_KEYS
    checks = [{"tool": "acme_widget_is_blue", "inputs": {"colour": "blue", "domain": "acme.example"}}]
    assert check_tools(CATALOGUE, checks, "company") == [
        "Decision tool 'acme_widget_is_blue' does not accept input(s): domain."]


def test_check_tools_flags_a_missing_required_input_but_not_a_missing_subject_key():
    # "domain" is required by the schema but is a subject key, so the recipe supplies it. "colour" is not.
    checks = [{"tool": "acme_widget_is_blue", "inputs": {"shade": "navy"}}]
    assert check_tools(CATALOGUE, checks, "company") == [
        "Decision tool 'acme_widget_is_blue' needs input(s): colour."]


def test_answer_from_keeps_missing_fields_as_none():
    record = answer_from({"decision": "unknown", "entity": "not an object", "reasoning": ["not", "an", "object"]})
    assert record["answer"] == "unknown"
    assert record["entity_id"] is None and record["reasoning"] is None
    assert record["confidence"] is None and record["request_id"] is None
    assert answer_from({"entity": {"id": "f900000000001"}})["entity_id"] == "f900000000001"
