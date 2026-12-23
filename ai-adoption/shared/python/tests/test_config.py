import json

import pytest

from firmable_client.errors import ConfigError
from firmable_client.io import read_config


@pytest.mark.parametrize("prefix", ["", "\ufeff"])
def test_read_config_object(tmp_path, prefix):
    data = {"fetch_company": True, "label": "inside\ufeffvalue"}
    p = tmp_path / "config.json"
    p.write_text(prefix + json.dumps(data, ensure_ascii=False), encoding="utf-8")
    assert read_config(p) == data


@pytest.mark.parametrize("kind", ["missing", "directory"])
def test_read_config_not_file(tmp_path, kind):
    p = tmp_path / "config.json"
    if kind == "directory":
        p.mkdir()
    with pytest.raises(ConfigError, match="^Config file not found:"):
        read_config(p)


@pytest.mark.parametrize("text", ["{nope", " \ufeff{}", "\ufeff\ufeff{}"])
def test_read_config_invalid_json(tmp_path, text):
    p = tmp_path / "config.json"
    p.write_text(text, encoding="utf-8")
    with pytest.raises(ConfigError, match="is not valid JSON"):
        read_config(p)


@pytest.mark.parametrize("text", ["[]", '"value"', "null"])
def test_read_config_needs_object(tmp_path, text):
    p = tmp_path / "config.json"
    p.write_text(text, encoding="utf-8")
    with pytest.raises(ConfigError, match=r"must hold a JSON object\.$"):
        read_config(p)
