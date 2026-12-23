import pytest

from firmable_client.pricing import (
    estimate_company,
    estimate_company_search,
    estimate_contact_enrich,
    estimate_domain_search,
    estimate_people_search,
    estimate_person,
    estimate_published,
    estimate_technologies,
    reservation_for,
    round4,
    total,
)


@pytest.mark.parametrize(
    ("value", "expected"),
    [(1.23456, 1.2346), (1.23454, 1.2345), (2.5, 2.5)],
)
def test_round4(value, expected):
    assert round4(value) == expected


@pytest.mark.parametrize(
    ("endpoint", "expected"),
    [
        ("company", 1.0),
        ("person", 1.5),
        ("domain_search", 0.4),
        ("company_search", 0.2),
        ("people_search", 0.2),
        ("contact_enrich", 0.5),
        ("technologies", 1.0),
    ],
)
def test_estimate_published_known_endpoints(endpoint, expected):
    assert estimate_published(endpoint) == expected


def test_estimate_published_unknown_endpoint():
    assert estimate_published("unknown") == 1.0


def test_estimate_company_and_person():
    assert estimate_company() == 1.0
    assert estimate_person() == 1.5


def test_estimate_domain_search():
    assert estimate_domain_search(0) == 0.0
    assert estimate_domain_search(1) == 0.4
    assert estimate_domain_search(3) == 1.2


def test_estimate_company_search():
    assert estimate_company_search(0) == 0.2
    assert estimate_company_search(5) == 1.2


def test_estimate_people_search():
    assert estimate_people_search(0) == 0.2
    assert estimate_people_search(10) == 2.2


def test_estimate_contact_enrich():
    assert estimate_contact_enrich(0) == 0.0
    assert estimate_contact_enrich(2) == 1.0


def test_estimate_technologies():
    assert estimate_technologies() == 1.0


@pytest.mark.parametrize(
    ("endpoint", "count", "expected"),
    [
        ("company", 0, 2.0),
        ("domain_search", 2, 1.8),
        ("company_search", 5, 2.2),
        ("people_search", 10, 3.2),
        ("contact_enrich", 2, 2.0),
        ("technologies", 0, 2.0),
        ("unknown", 5, 6.4),
    ],
)
def test_reservation_for(endpoint, count, expected):
    assert reservation_for(endpoint, count) == expected


def test_total():
    assert total(0.1, 0.2) == 0.3
