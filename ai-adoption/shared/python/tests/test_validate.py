import pytest

from firmable_client import validate
from firmable_client.errors import InvalidResponseError


def test_company_ok():
    validate.company({"id": "f1", "name": "Acme"})


def test_company_no_id():
    with pytest.raises(InvalidResponseError):
        validate.company({"name": "Acme"})
    with pytest.raises(InvalidResponseError):
        validate.company({"id": ""})


def test_person_ok():
    validate.person({"id": "s1", "name": "Shaurya"})


def test_person_no_id():
    with pytest.raises(InvalidResponseError):
        validate.person({"id": ""})


def test_people_search_ok():
    validate.people_search({"success": True, "records": [{"id": "s1"}]})
    validate.people_search({"success": False})


def test_people_search_no_records():
    with pytest.raises(InvalidResponseError):
        validate.people_search({"success": True})
      

def test_decisions_list_ok():
    validate.decisions_list({"tools": [{"name": "email_finder"}, {"name": "phone_finder"}]})


def test_decisions_list_bad():
    with pytest.raises(InvalidResponseError):
        validate.decisions_list({"tools": [{"name": "email_finder"}, {}]})
    with pytest.raises(InvalidResponseError):
        validate.decisions_list({})


def test_decision_row_ok():
    validate.decision_row({"decision": "yes"})
    validate.decision_row({"decision": None, "error": "timeout"})


def test_decision_row_bad():
    with pytest.raises(InvalidResponseError):
        validate.decision_row({"decision": "maybe"})
    with pytest.raises(InvalidResponseError):
        validate.decision_row({"decision": None})


def test_decision_ok():
    validate.decision({"decision": "unknown"})
    validate.decision({"results": [{"decision": "yes"}, {"decision": "no"}]})


def test_decision_batch_bad_row():
    with pytest.raises(InvalidResponseError):
        validate.decision({"results": [{"decision": "yes"}, {"decision": "maybe"}]})


def test_ai_adoption_ok():
    validate.ai_adoption({"company": {"id": "f1"}})
    validate.ai_adoption({"company": None})


def test_ai_adoption_bad():
    with pytest.raises(InvalidResponseError):
        validate.ai_adoption({})
    with pytest.raises(InvalidResponseError):
        validate.ai_adoption({"company": "Acme"})


def test_ai_adoption_batch_bad_row():
    with pytest.raises(InvalidResponseError):
        validate.ai_adoption({"results": [{"company": {"id": "f1"}}, {}]})


def test_tech_intel_ok():
    validate.tech_intel({"tech_intelligence": [], "total": 5})
    validate.tech_intel({"tech_intelligence": [], "total": None})
    validate.tech_intel({"tech_intelligence": []})


def test_tech_intel_bad():
    with pytest.raises(InvalidResponseError):
        validate.tech_intel({"tech_intelligence": [], "total": "five"})
    with pytest.raises(InvalidResponseError):
        validate.tech_intel({"total": 5})


def test_extra_fields_ok():
    validate.company({"id": "f1", "new_field": 1})
