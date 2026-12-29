from firmable_client.pricing import (
    estimate_ai_adoption,
    estimate_company,
    estimate_decision,
    estimate_tech_intel_page,
    reservation_for,
    round4,
)


def test_round4():
    assert round4(2.5) == 2.5
    assert round4(0.00005) == 0.0001
    assert round4(-0.00005) == -0.0001
  
  
def test_estimate_decision():
    assert estimate_decision(10, True) == [("decision", 0.8)]
    assert estimate_decision(25, False) == [("decision", 1.0)]


def test_estimate_ai_adoption():
    assert estimate_ai_adoption(3, False) == [("ai_adoption", 0.6)]
    assert estimate_ai_adoption(3, True) == [("ai_adoption_evidence", 9.0)]


def test_estimate_tech_intel_page():
    result = estimate_tech_intel_page(True, True)
    assert ("tech_intel", 5.0) in result
    assert ("tech_intel_evidence", 0.2) in result
    assert estimate_tech_intel_page(False, False) == []


def test_reservation_for():
    assert reservation_for([estimate_company()]) == 1.0
    assert reservation_for([estimate_decision(25, False), estimate_decision(25, False)]) == 3.0
    assert reservation_for([estimate_decision(0, False)]) == 0.0
    assert reservation_for([estimate_tech_intel_page(True, True), estimate_tech_intel_page(False, True)]) == 6.4
