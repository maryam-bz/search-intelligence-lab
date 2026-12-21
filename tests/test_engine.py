import pytest
from pathlib import Path
from src.engine import (
    aggregate,
    diagnostics,
    did_experiment,
    allocation_scenario,
    load_campaigns,
    load_experiment,
)

ROOT = Path(__file__).resolve().parents[1]


def test_loaded_data():
    assert len(load_campaigns(ROOT / "data/synthetic_campaigns.csv")) == 168


def test_weighted_aggregates():
    a = aggregate(
        [
            {
                "impressions": 100,
                "clicks": 10,
                "cost_eur": 5,
                "conversions": 2,
                "referral_revenue_eur": 20,
            },
            {
                "impressions": 100,
                "clicks": 20,
                "cost_eur": 20,
                "conversions": 1,
                "referral_revenue_eur": 20,
            },
        ]
    )
    assert a["ctr"] == pytest.approx(0.15)
    assert a["cpc"] == pytest.approx(25 / 30)
    assert a["roas"] == pytest.approx(40 / 25)


def test_zero_denominators():
    a = aggregate(
        [
            {
                "impressions": 0,
                "clicks": 0,
                "cost_eur": 0,
                "conversions": 0,
                "referral_revenue_eur": 0,
            }
        ]
    )
    assert a["cpc"] is None
    assert a["roas"] is None


def test_germany_cpc_alert():
    x = next(
        (
            d
            for d in diagnostics(load_campaigns(ROOT / "data/synthetic_campaigns.csv"))
            if d["market"] == "Germany" and d["channel"] == "brand"
        )
    )
    assert any((f["metric"] == "cpc" for f in x["flags"]))


def test_france_cvr_alert():
    x = next(
        (
            d
            for d in diagnostics(load_campaigns(ROOT / "data/synthetic_campaigns.csv"))
            if d["market"] == "France" and d["channel"] == "brand"
        )
    )
    assert any((f["metric"] == "cvr" for f in x["flags"]))


def test_did_direction():
    e = did_experiment(load_experiment(ROOT / "data/synthetic_geo_experiment.csv"))
    assert e["effect_eur_per_day"] > 0
    assert e["ci95_eur_per_day"] is None


def test_allocation_budget():
    m = [
        {
            "market": "A",
            "assumed_initial_marginal_contribution": 1.4,
            "diminishing_returns": 0.0002,
        },
        {
            "market": "B",
            "assumed_initial_marginal_contribution": 1.5,
            "diminishing_returns": 0.0002,
        },
    ]
    a = allocation_scenario(m, 1000, step=100)
    assert sum(a["allocation_eur"].values()) <= 1000
    assert a["unallocated_eur"] >= 0


def test_allocation_rejects_bad_risk():
    with pytest.raises(ValueError):
        allocation_scenario([], 1000, risk=1.5)


def test_no_positive_returns_keep_unallocated():
    m = [
        {
            "market": "A",
            "assumed_initial_marginal_contribution": 0.7,
            "diminishing_returns": 0.001,
        }
    ]
    a = allocation_scenario(m, 1000)
    assert a["unallocated_eur"] == 1000
