import pytest

from firmable_client import CreditBudget, FirmableClient
from firmable_client.testing import make_client


def test_init_rejects_empty_api_key():
    with pytest.raises(ValueError, match="API key"):
        FirmableClient("", budget=CreditBudget(10))


@pytest.mark.parametrize("timeout", [0, -1, -0.5])
def test_init_rejects_non_positive_timeout(timeout):
    with pytest.raises(ValueError, match="timeout"):
        FirmableClient("k", budget=CreditBudget(10), timeout=timeout)


@pytest.mark.parametrize(
    "kwargs",
    [
        {},
        {"fqdn": "a.example", "id": "f1"},
        {"fqdn": ""},
        {"fqdn": None},
        {"bogus": "x"},
    ],
)
def test_get_company_rejects_invalid_identifiers(kwargs):
    client, transport = make_client({"exchanges": []})
    with pytest.raises(ValueError, match="company lookup needs exactly one"):
        client.get_company(**kwargs)
    assert transport.sent == []
    assert client.budget.reserved == 0


@pytest.mark.parametrize(
    "kwargs",
    [
        {},
        {"fqdn": "a.example"},
        {"id": "p1", "work_email": "jane@a.example"},
        {"work_email": ""},
    ],
)
def test_get_person_rejects_invalid_identifiers(kwargs):
    client, transport = make_client({"exchanges": []})
    with pytest.raises(ValueError, match="person lookup needs exactly one"):
        client.get_person(**kwargs)
    assert transport.sent == []
    assert client.budget.reserved == 0


def test_get_tech_intel_page_rejects_invalid_identifiers():
    client, transport = make_client({"exchanges": []})
    with pytest.raises(ValueError, match="company lookup needs exactly one"):
        client.get_tech_intel_page({"fqdn": "a.example", "id": "f1"})
    assert transport.sent == []
    assert client.budget.reserved == 0


def test_search_people_rejects_empty_company_id():
    client, transport = make_client({"exchanges": []})
    with pytest.raises(ValueError, match="companyId"):
        client.search_people({"companyId": "", "position": "CTO"})
    assert transport.sent == []
    assert client.budget.reserved == 0
