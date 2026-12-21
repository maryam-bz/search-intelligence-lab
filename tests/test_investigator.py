import pytest
from pathlib import Path
from src.engine import diagnostics, load_campaigns
from src.investigator import create_brief, offline_brief
from src.sql_analysis import run_sql

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def diags():
    return diagnostics(load_campaigns(ROOT / "data/synthetic_campaigns.csv"))


def test_six_business_reviews(diags):
    x = create_brief(diags)
    assert len(x) == 6
    assert x[0]["market"] == "France"


def test_generic_low_roas_detected(diags):
    x = create_brief(diags)
    assert all((i["recent"]["roas"] < 1 for i in x if i["channel"] == "generic"))


def test_no_autonomous_budget_action(diags):
    assert "No automated budget changes" in offline_brief(create_brief(diags)[0])


def test_sql_matches_python(diags):
    sql = run_sql(ROOT / "data" / "synthetic_campaigns.csv")
    d = next((i for i in diags if i["market"] == "Germany" and i["channel"] == "brand"))
    s = next(
        (
            i
            for i in sql
            if i["market"] == "Germany"
            and i["channel"] == "brand"
            and (i["period"] == "recent")
        )
    )
    assert s["cost_eur"] == pytest.approx(d["recent"]["cost_eur"], abs=0.005)
    assert s["roas"] == pytest.approx(d["recent"]["roas"], abs=0.005)
