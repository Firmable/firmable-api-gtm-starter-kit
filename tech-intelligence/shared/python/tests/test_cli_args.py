from firmable_client.cli import build_parser
from firmable_client.recipe import Recipe


def _recipe() -> Recipe:
    return Recipe(
        name="demo", title="Demo", description="Demo recipe",
        load_config=lambda c: c, read_input=lambda p: [], plan=lambda rows, cfg: [],
        run=lambda ctx: {}, csv_columns=[], csv_rows=lambda result: [], render=lambda report, result: None,
    )


def test_equals_and_space_forms_parse_the_same():
    parser = build_parser(_recipe())
    joined = parser.parse_args(["--input=a.csv", "--config=c.json"])
    spaced = parser.parse_args(["--input", "a.csv", "--config", "c.json"])
    assert joined == spaced
    assert joined.input == "a.csv"
    assert joined.config == "c.json"
