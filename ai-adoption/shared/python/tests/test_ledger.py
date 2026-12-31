import json

from firmable_client.ledger import Ledger, redact, REDACTED

def test_redact_nested():
    value = {"a": ["x fbl_dev_abc y", {"b": "fbl_dev_abc"}], "n": 3}
    assert redact(value, "fbl_dev_abc") == {"a": ["x [REDACTED] y", {"b": "[REDACTED]"}], "n": 3}


def test_redact_no_secret():
    value = "mera key fbl_dev_abc hai"
    assert redact(value, None) == value
    assert redact(value, "") == value


def test_record_drops_headers():
    ledger = Ledger(secret="fbl_dev_abc")
    entry = ledger.record(headers={"Authorization": "Bearer fbl_dev_abc"}, note="fbl_dev_abc")
    assert "headers" not in entry
    assert entry["note"] == "[REDACTED]"
    assert entry["seq"] == 1
    second = ledger.record(note="hello")
    assert second["seq"] == 2

def test_write_creates_ledger_json(tmp_path):
    ledger = Ledger(secret="fbl_dev_abc")
    ledger.record(headers={"Authorization": "Bearer fbl_dev_abc"}, note="fbl_dev_abc")
    ledger.write(tmp_path / "nested" / "dir")
    text = (tmp_path / "nested" / "dir" / "ledger.json").read_text()
    assert json.loads(text) == ledger.entries
    assert "fbl_dev_abc" not in text
