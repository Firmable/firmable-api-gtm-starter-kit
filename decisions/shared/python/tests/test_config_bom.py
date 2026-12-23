from firmable_client.io import read_config


def test_read_config_accepts_utf8_bom(tmp_path):
    cfg = tmp_path / "config.json"
    cfg.write_bytes(b"\xef\xbb\xbf" + b'{"ok": true}')
    assert read_config(cfg) == {"ok": True}
