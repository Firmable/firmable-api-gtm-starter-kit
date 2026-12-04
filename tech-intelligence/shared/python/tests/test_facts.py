from firmable_client.facts import COMPANY_FIELDS, PERSON_FIELDS, company_facts, person_facts


def test_company_facts_returns_none_for_non_objects():
    assert company_facts(None) is None
    assert company_facts("x") is None


def test_company_facts_fills_missing_fields_with_none_and_adds_nothing():
    facts = company_facts({"id": "f900000000001", "name": "Acme Example", "unlisted_field": "ignored"})
    assert set(facts) == set(COMPANY_FIELDS)
    assert facts["id"] == "f900000000001" and facts["name"] == "Acme Example"
    assert all(facts[k] is None for k in COMPANY_FIELDS if k not in ("id", "name"))


def test_person_facts_returns_none_for_non_objects():
    assert person_facts(None) is None
    assert person_facts("x") is None


def test_person_facts_reads_the_current_company():
    facts = person_facts({"id": "f900000000002", "name": "Pat Example",
                          "current_company": {"id": "f900000000001", "name": "Acme Example"}})
    assert set(facts) == set(PERSON_FIELDS) | {"current_company_id", "current_company_name"}
    assert facts["current_company_id"] == "f900000000001"
    assert facts["current_company_name"] == "Acme Example"
    assert facts["position"] is None


def test_person_facts_sets_current_company_to_none_when_missing_or_not_an_object():
    expected_keys = set(PERSON_FIELDS) | {"current_company_id", "current_company_name"}
    for person in ({"id": "f900000000002"}, {"id": "f900000000002", "current_company": "Acme Example"}):
        facts = person_facts(person)
        assert set(facts) == expected_keys
        assert facts["current_company_id"] is None and facts["current_company_name"] is None
