from firmable_client.cli import _credits_line, _limit_note


def test_limit_note_formats_whole_float_without_decimal():
    text = _limit_note({"reservation_upper_bound": 4.96}, 3.0)
    assert "(4.96)" in text
    assert "(3)" in text
    assert "(3.0)" not in text


def test_credits_line_formats_whole_floats_and_keeps_fractions():
    zero = _credits_line({
        "published_estimate_upper_bound": 0.0,
        "response_reported_credits": 0.0,
        "requests_with_uncertain_charge": 0,
    })
    assert "published estimate 0, reported in responses 0, uncertain requests 0." in zero

    frac = _credits_line({
        "published_estimate_upper_bound": 5.0,
        "response_reported_credits": 0.04,
        "requests_with_uncertain_charge": 1,
    })
    assert "published estimate 5, reported in responses 0.04, uncertain requests 1." in frac
