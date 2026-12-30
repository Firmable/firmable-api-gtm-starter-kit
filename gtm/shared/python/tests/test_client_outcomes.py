import pytest

from firmable_client import CreditBudget, FirmableClient
from firmable_client.errors import RedirectBlockedError, TransportError, TransportTimeoutError
from firmable_client.testing import TEST_KEY, make_client


class Unreachable:
    def send(self, request):
        raise TransportError("Could not reach the API: boom")


def assert_released(client, outcome):
    entry, = client.ledger.entries
    assert entry["outcome"] == outcome
    assert entry["reserved"] == 0
    assert entry["charge_uncertain"] is False
    assert client.budget.reserved == 0
    assert client.budget.uncertain_requests == 0


def test_billable_transport_error_releases_reservation():
    client = FirmableClient(TEST_KEY, budget=CreditBudget(10), transport=Unreachable())
    with pytest.raises(TransportError) as exc:
        client.get_company(fqdn="acme.example")
    assert exc.value.kind == "transport_error"
    assert exc.value.endpoint == "GET /company"
    assert exc.value.charge_uncertain is False
    assert_released(client, "error")
    assert client.ledger.entries[0]["status"] is None
    summary = client.budget.summary()
    assert summary["reserved_by_this_code"] == 0
    assert summary["published_estimate_upper_bound"] == 0


@pytest.mark.parametrize("response, error, outcome", [
    ({"timeout": True}, TransportTimeoutError, "timeout"),
    ({"status": 302}, RedirectBlockedError, "error"),
])
def test_free_decisions_failure(response, error, outcome):
    client, transport = make_client({"exchanges": [{
        "request": {"method": "GET", "path": "/decisions"}, "response": response,
    }]})
    with pytest.raises(error) as exc:
        client.list_decision_tools()
    assert exc.value.charge_uncertain is False
    assert len(transport.sent) == 1
    assert_released(client, outcome)


@pytest.mark.parametrize("response, expected", [
    ({"decision": "yes", "credits": 0.04}, 0.04),
    ({"results": [{"decision": "yes", "credits": 0.04},
                  {"decision": "no", "credits": 0.04}, {"decision": "unknown"}]}, 0.08),
    ({"results": [{"decision": "yes"}]}, None),
    ({"credits": 1, "results": [{"decision": "yes", "credits": 0.04}]}, 1),
    ({"decision": "unknown"}, None),
])
def test_decision_reported_credits(response, expected):
    client, _ = make_client({"exchanges": [{
        "request": {"method": "POST", "path": "/decisions"}, "response": {"json": response},
    }]})
    question = {"domain": "acme.example"}
    if "results" in response:
        question = {"records": [{"domain": f"company{i}.example"} for i in range(len(response["results"]))]}
    client.make_decision("is_b2b", question)
    entry, = client.ledger.entries
    assert entry["reported_credits"] == expected
    assert client.budget.reported == (expected or 0)
