import pytest

from firmable_client import validate
from firmable_client.errors import InvalidResponseError


@pytest.mark.parametrize("check,response", [
    (validate.company, {"id": "f900000000001"}),
    (validate.person, {"id": "f900000000002"}),
    (validate.people_search, {"success": True, "records": []}),
    (validate.people_search, {"success": False, "totalPeople": 0}),
    (validate.decisions_list, {"tools": [{"name": "fictional_tool"}]}),
    (validate.decision_row, {"decision": "yes"}),
    (validate.decision_row, {"decision": "no"}),
    (validate.decision_row, {"decision": "unknown"}),
    (validate.decision_row, {"decision": None, "error": "Fixture failure"}),
    (validate.decision, {"decision": "yes"}),
    (validate.decision, {"results": [{"decision": "yes"}, {"decision": "unknown"}]}),
    (validate.ai_adoption, {"company": {"id": "f900000000001"}}),
    (validate.ai_adoption, {"company": None}),
    (validate.ai_adoption, {"results": [{"company": None}, {"company": {}}]}),
    (validate.tech_intel, {"tech_intelligence": [], "total": 0}),
    (validate.tech_intel, {"tech_intelligence": [], "total": None}),
    (validate.tech_intel, {"tech_intelligence": []}),
], ids=[
    "company", "person", "people-search-records", "people-search-no-match",
    "decisions-list", "decision-row-yes", "decision-row-no",
    "decision-row-unknown", "decision-row-error", "decision-single",
    "decision-batch", "ai-adoption-company", "ai-adoption-null",
    "ai-adoption-batch", "tech-intel-total", "tech-intel-null-total",
    "tech-intel-missing-total",
])
def test_accepts_valid_response(check, response):
    check(response)


@pytest.mark.parametrize("check,response", [
    (validate.company, {}),
    (validate.company, {"id": ""}),
    (validate.company, {"id": 1}),
    (validate.person, {}),
    (validate.person, {"id": None}),
    (validate.people_search, {"success": True}),
    (validate.people_search, {"records": {}}),
    (validate.decisions_list, {"tools": {}}),
    (validate.decisions_list, {"tools": [{"name": 1}]}),
    (validate.decision_row, {"decision": None}),
    (validate.decision_row, {"decision": "maybe"}),
    (validate.decision, {"results": {}}),
    (validate.decision, {"results": [{"decision": "yes"}, {"decision": "maybe"}]}),
    (validate.ai_adoption, {}),
    (validate.ai_adoption, {"company": []}),
    (validate.ai_adoption, {"results": {}}),
    (validate.ai_adoption, {"results": [{"company": None}, {}]}),
    (validate.tech_intel, {"tech_intelligence": {}}),
    (validate.tech_intel, {"tech_intelligence": [], "total": "0"}),
    (validate.tech_intel, {"tech_intelligence": [], "total": 1.5}),
], ids=[
    "company-missing-id", "company-empty-id", "company-numeric-id",
    "person-missing-id", "person-null-id", "people-search-missing-records",
    "people-search-invalid-records", "decisions-list-invalid-tools",
    "decisions-list-invalid-name", "decision-row-null-without-error",
    "decision-row-invalid", "decision-invalid-batch", "decision-invalid-row",
    "ai-adoption-missing-company", "ai-adoption-invalid-company",
    "ai-adoption-invalid-batch", "ai-adoption-invalid-row",
    "tech-intel-invalid-list", "tech-intel-string-total", "tech-intel-float-total",
])
def test_rejects_invalid_response(check, response):
    with pytest.raises(InvalidResponseError):
        check(response)


@pytest.mark.parametrize("check", [
    validate.company, validate.person, validate.people_search,
    validate.decisions_list, validate.decision_row, validate.decision,
    validate.ai_adoption, validate.tech_intel,
])
def test_rejects_non_object_response(check):
    with pytest.raises(InvalidResponseError):
        check([])


def test_allows_unknown_fields():
    validate.company({"id": "f900000000001", "new_field": 1})
