from firmable_client.pricing import (
    estimate_ai_adoption,
    estimate_company,
    estimate_decision,
    estimate_person,
    estimate_tech_intel_page,
    reservation_for,
    round4,
    total,
)


def test_round4_rounds_half_away_from_zero():
    assert round4(2.5) == 2.5
    assert round4(0.00005) == 0.0001
    assert round4(-0.00005) == -0.0001


def test_estimate_company_and_person():
    assert estimate_company() == [("company", 1.0)]
    assert estimate_person() == [("person", 1.0)]


def test_estimate_decision():
    assert estimate_decision(10, True) == [("decision", 0.8)]
    assert estimate_decision(25, False) == [("decision", 1.0)]


def test_estimate_ai_adoption():
    assert estimate_ai_adoption(3, False) == [("ai_adoption", 0.6)]
    assert estimate_ai_adoption(3, True) == [("ai_adoption_evidence", 9.0)]


def test_estimate_tech_intel_page():
    assert estimate_tech_intel_page(True, True) == [
        ("tech_intel", 5.0),
        ("tech_intel_evidence", 0.2),
    ]
    assert estimate_tech_intel_page(False, False) == []


def test_total():
    assert total(estimate_tech_intel_page(True, True)) == 5.2
    assert total([]) == 0.0


def test_reservation_for_without_fractional_category():
    assert reservation_for([estimate_company()]) == 1.0


def test_reservation_for_adds_one_allowance_per_category():
    assert reservation_for(
        [estimate_decision(25, False), estimate_decision(25, False)]
    ) == 3.0


def test_reservation_for_zero_value_part_adds_no_allowance():
    assert reservation_for([estimate_decision(0, False)]) == 0.0


def test_reservation_for_tech_intel_evidence():
    assert reservation_for(
        [
            estimate_tech_intel_page(True, True),
            estimate_tech_intel_page(False, True),
        ]
    ) == 6.4
