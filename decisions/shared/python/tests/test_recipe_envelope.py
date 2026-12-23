from pathlib import Path

from firmable_client.errors import AuthenticationError, NotFoundError
from firmable_client.recipe import PlannedCall, Recipe, RunContext, build_result, plan_summary
from firmable_client.testing import make_client


def _recipe():
    return Recipe(
        name="demo",
        title="Demo",
        description="Demo recipe",
        load_config=lambda raw: raw,
        read_input=lambda p: [],
        plan=lambda rows, cfg: [
            PlannedCall(endpoint="/company", requests=len(rows), parts=[("company", float(len(rows)))], purpose="lookup")
        ],
        run=lambda ctx: {"rows": [], "summary": {"ok": True}, "coverage": []},
        csv_columns=["row_id"],
        csv_rows=lambda res: [],
        render=lambda report, res: None,
    )


def test_run_rows_continues_on_row_error_and_stops_on_fatal():
    client, _ = make_client({"exchanges": []})
    ctx = RunContext(client, {}, [{"row_id": "1"}, {"row_id": "2"}, {"row_id": "3"}])

    def handle(row):
        if row["row_id"] == "1":
            raise NotFoundError("missing", status=404)
        if row["row_id"] == "2":
            raise AuthenticationError("bad key", status=401)
        return {"row_id": row["row_id"], "status": "ok"}

    out = ctx.run_rows(ctx.rows, handle)
    assert out[0]["status"] == "error"
    assert out[1]["status"] == "error"
    assert out[2]["status"] == "not_processed"
    assert ctx.stopped is not None
    assert len(ctx.errors) == 2


def test_plan_summary_and_build_result_include_stopped_coverage():
    r = _recipe()
    summary = plan_summary(r, [{"row_id": "1"}, {"row_id": "2"}], {})
    assert summary["recipe"] == "demo"
    assert summary["rows"] == 2
    assert summary["requests_upper_bound"] == 2
    assert summary["published_estimate_upper_bound"] == 2.0

    client, _ = make_client({"exchanges": []})
    ctx = RunContext(client, {}, [{"row_id": "1"}])
    ctx.record_error("1", AuthenticationError("bad key", status=401))
    res = build_result(r, ctx, {"rows": [], "summary": {"n": 0}, "coverage": ["base"]},
                       input_path=Path("in.csv"), config={"k": 1}, mode="live")
    assert res["mode"] == "live"
    assert res["input"]["file"] == "in.csv"
    assert res["coverage"][0].startswith("The run stopped early:")
    assert res["coverage"][1] == "base"
