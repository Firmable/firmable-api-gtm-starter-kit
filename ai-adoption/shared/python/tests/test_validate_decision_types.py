import pytest

from firmable_client import InvalidResponseError, validate
from firmable_client.testing import make_client

BAD_DECISIONS = [["yes"], {"a": 1}, 1, True]


def _exchange(method, path, response, query=None, body=None, times=1):
    req = {"method": method, "path": path}
    if query is not None:
        req["query"] = query
    if body is not None:
        req["body"] = body
    return {"request": req, "response": response, "times": times}


@pytest.mark.parametrize("decision", BAD_DECISIONS, ids=["list", "object", "number", "bool"])
def test_decision_rejects_non_string_directly(decision):
    with pytest.raises(InvalidResponseError, match="not yes, no or unknown"):
        validate.decision({"decision": decision})


@pytest.mark.parametrize("decision", BAD_DECISIONS, ids=["list", "object", "number", "bool"])
def test_decision_rejects_non_string_in_batch(decision):
    with pytest.raises(InvalidResponseError, match="not yes, no or unknown"):
        validate.decision({"results": [{"decision": decision}]})


@pytest.mark.parametrize("decision", ["yes", "no", "unknown"])
def test_decision_still_accepts_valid_answers(decision):
    validate.decision({"decision": decision})
    validate.decision({"results": [{"decision": decision}]})


def test_documented_error_row_still_passes():
    validate.decision({"decision": None, "error": "tool failed"})


def test_client_records_invalid_response_for_non_string_decision():
    scenario = {"exchanges": [_exchange("POST", "/decisions", {"json": {"decision": ["yes"]}})]}
    client, _ = make_client(scenario)
    with pytest.raises(InvalidResponseError) as excinfo:
        client.make_decision("is_located_in", {"domain": "acme.example"})
    assert "['yes']" in str(excinfo.value)
    assert len(client.ledger.entries) == 1
    assert client.ledger.entries[0]["outcome"] == "invalid_response"
    assert client.budget.uncertain_requests == 1
