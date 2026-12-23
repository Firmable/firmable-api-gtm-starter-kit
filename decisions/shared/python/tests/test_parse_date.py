import datetime as dt

import pytest

from firmable_client.errors import ConfigError
from firmable_client.recipe import parse_date


def test_parse_date_accepts_strict_yyyy_mm_dd():
    assert parse_date("2026-11-24", "evaluation_date") == dt.date(2026, 11, 24)


@pytest.mark.parametrize(
    "bad",
    [
        "20261124",
        "2026-W48-2",
        "2026-11-24T00:00:00",
        "2026-11-24 ",
        "2026-13-01",
        "2026-02-30",
        "2026-1-5",
        "",
    ],
)
def test_parse_date_rejects_non_yyyy_mm_dd_strings(bad):
    with pytest.raises(ConfigError, match="YYYY-MM-DD"):
        parse_date(bad, "evaluation_date")
