import pytest

from firmable_client.errors import InputError
from firmable_client.io import read_rows


FILES = [
    ("input.csv", "account_name\nCafé Co\n"),
    ("input.json", '[{"account_name": "Café Co"}]'),
]


@pytest.mark.parametrize("name,text", FILES)
def test_rejects_non_utf8_input(tmp_path, name, text):
    path = tmp_path / name
    path.write_bytes(text.encode("latin-1"))

    with pytest.raises(InputError) as info:
        read_rows(path)
    assert str(info.value) == f"{name} is not valid UTF-8. Save it as UTF-8 (in Excel, choose CSV UTF-8) and try again."


@pytest.mark.parametrize("name,text", FILES)
@pytest.mark.parametrize("encoding", ["utf-8", "utf-8-sig"])
def test_preserves_utf8_with_or_without_bom(tmp_path, name, text, encoding):
    path = tmp_path / name
    path.write_bytes(text.encode(encoding))

    assert read_rows(path) == [{"account_name": "Café Co", "row_id": "row-1"}]
