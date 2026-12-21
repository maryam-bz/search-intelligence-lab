"""Deterministic, auditable SEM diagnostics. All data in this portfolio are synthetic."""

from __future__ import annotations
import csv
import json
from collections import defaultdict
from pathlib import Path
from statistics import mean, stdev
from math import sqrt

FIELDS = ("impressions", "clicks", "cost_eur", "conversions", "referral_revenue_eur")


def load_campaigns(path):
    with open(path, newline="", encoding="utf-8") as f:
        records = list(csv.DictReader(f))
    if not records:
        raise ValueError("Campaign dataset is empty")
    for r in records:
        for k in FIELDS:
            r[k] = float(r[k])
        if r["impressions"] < r["clicks"] or r["clicks"] < r["conversions"]:
            raise ValueError("Invalid event-count hierarchy")
        if any(r[k] < 0 for k in FIELDS):
            raise ValueError("Negative value")
    return records


def aggregate(rows):
    x = {k: sum(r[k] for r in rows) for k in FIELDS}
    i, c, cost, conv, rev = (x[k] for k in FIELDS)
    x.update(
        ctr=c / i if i else None,
        cpc=cost / c if c else None,
        cvr=conv / c if c else None,
        cpa=cost / conv if conv else None,
        roas=rev / cost if cost else None,
        net_attributed=rev - cost,
    )
    return x


def safe_delta(current, prior):
    if current is None or prior in (None, 0):
        return None
    return current / prior - 1


def diagnostics(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[(r["market"], r["channel"])].append(r)
    results = []
    for (market, channel), items in sorted(groups.items()):
        early = [r for r in items if r["period"] == "baseline"]
        late = [r for r in items if r["period"] == "recent"]
        if not early or not late:
            continue
        b, c = aggregate(early), aggregate(late)
        dcpc = safe_delta(c["cpc"], b["cpc"])
        dcvr = safe_delta(c["cvr"], b["cvr"])
        droas = safe_delta(c["roas"], b["roas"])
        flags = []
        if dcpc is not None and dcpc >= 0.15:
            flags.append(
                {
                    "signal": "CPC increased >=15%",
                    "severity": "review",
                    "metric": "cpc",
                    "change_pct": round(100 * dcpc, 1),
                    "why": "Investigate auction insights, bid strategy and traffic mix; cause is unknown.",
                }
            )
        if dcvr is not None and dcvr <= -0.15:
            flags.append(
                {
                    "signal": "CVR decreased >=15%",
                    "severity": "review",
                    "metric": "cvr",
                    "change_pct": round(100 * dcvr, 1),
                    "why": "Check landing pages, conversion measurement and query mix; cause is unknown.",
                }
            )
        if droas is not None and droas <= -0.15:
            flags.append(
                {
                    "signal": "ROAS decreased >=15%",
                    "severity": "review",
                    "metric": "roas",
                    "change_pct": round(100 * droas, 1),
                    "why": "Review cost, conversion and referral revenue together; attributed ROAS is not incrementality.",
                }
            )
        if len(late) < 7:
            flags.append(
                {
                    "signal": "Few recent observations",
                    "severity": "caution",
                    "metric": "sample",
                    "change_pct": None,
                    "why": "Avoid conclusions from sparse daily records.",
                }
            )
        results.append(
            {
                "market": market,
                "channel": channel,
                "baseline": b,
                "recent": c,
                "changes": {
                    "cpc_pct": None if dcpc is None else round(dcpc * 100, 1),
                    "cvr_pct": None if dcvr is None else round(dcvr * 100, 1),
                    "roas_pct": None if droas is None else round(droas * 100, 1),
                },
                "flags": flags,
            }
        )
    return results


def _mean_variance(vals):
    return mean(vals), stdev(vals) ** 2 / len(vals) if len(vals) > 1 else float("nan")


def did_experiment(rows):
    """Illustrative difference in differences for daily *total referral contribution*.
    One geography per arm: no design-valid confidence interval is estimated.
    """
    cells = {}
    for group in ("test", "control"):
        for period in ("pre", "post"):
            x = [
                float(r["total_contribution_eur"])
                for r in rows
                if r["group"] == group and r["period"] == period
            ]
            if len(x) < 3:
                raise ValueError("Need >=3 daily observations in every cell")
            cells[(group, period)] = x
    tpre, v1 = _mean_variance(cells["test", "pre"])
    tpost, v2 = _mean_variance(cells["test", "post"])
    cpre, v3 = _mean_variance(cells["control", "pre"])
    cpost, v4 = _mean_variance(cells["control", "post"])
    effect = (tpost - tpre) - (cpost - cpre)
    se = sqrt(v1 + v2 + v3 + v4)
    return {
        "method": "Illustrative difference-in-differences (unadjusted)",
        "effect_eur_per_day": round(effect, 2),
        "ci95_eur_per_day": None,
        "means_eur_per_day": {
            "test_pre": round(tpre, 2),
            "test_post": round(tpost, 2),
            "control_pre": round(cpre, 2),
            "control_post": round(cpost, 2),
        },
        "assumptions": [
            "Parallel trends unverified",
            "No design-valid confidence interval with one geography per arm",
            "No spillovers between geographies",
            "Outcome is total contribution, not ad-attributed revenue",
        ],
        "decision": "Illustration only; no real inference about trivago or specific campaign actions.",
    }


def load_experiment(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def allocation_scenario(markets, budget, risk=0.0, step=100.0):
    """Illustrative greedy allocation on concave net-value curves with a downside haircut.
    Marginal values are MADE-UP assumptions, not estimated from campaign data.
    """
    if budget < 0 or step <= 0 or risk < 0 or risk > 1:
        raise ValueError("Invalid scenario inputs")
    alloc = {x["market"]: 0.0 for x in markets}
    remaining = round(budget, 2)
    while remaining > 1e-8:
        increment = min(step, remaining)

        def gain(m):
            used = alloc[m["market"]]
            # gross marginal contribution per EUR falls with spend; subtract ad spend.
            a = m["assumed_initial_marginal_contribution"] * (1 - risk)
            b = m["diminishing_returns"]
            return (
                a * increment - b * ((used + increment) ** 2 - used**2) / 2 - increment
            )

        pick = max(markets, key=gain)
        if gain(pick) <= 0:
            break
        alloc[pick["market"]] += increment
        remaining -= increment
    expected_net = sum(
        (m["assumed_initial_marginal_contribution"] * (1 - risk) - 1)
        * alloc[m["market"]]
        - m["diminishing_returns"] * alloc[m["market"]] ** 2 / 2
        for m in markets
    )
    return {
        "scenario_budget_eur": budget,
        "risk_haircut": risk,
        "allocation_eur": {k: round(v, 2) for k, v in alloc.items()},
        "unallocated_eur": round(remaining, 2),
        "modeled_net_incremental_value_eur": round(expected_net, 2),
        "warning": "Toy sensitivity model with hypothetical response curves. Not a real bid or budget recommendation.",
    }


def ai_packet(diags, experiment, allocation):
    return {
        "role": "Decision-support analyst, never autonomous bidding agent",
        "data_classification": "synthetic demonstration",
        "signals": [
            {
                "market": d["market"],
                "channel": d["channel"],
                "changes": d["changes"],
                "flags": d["flags"],
            }
            for d in diags
        ],
        "experiment": experiment,
        "allocation_scenario": allocation,
        "guardrails": [
            "Do not claim causal explanations for diagnostic flags.",
            "Do not treat attributed ROAS as incremental value.",
            "Do not suggest executing bids or changing budgets without validated tests and human approval.",
            "Separate observed facts, assumptions, and questions for investigation.",
        ],
    }


def write_outputs(root):
    root = Path(root)
    rows = load_campaigns(root / "data" / "synthetic_campaigns.csv")
    diags = diagnostics(rows)
    exp = did_experiment(
        load_experiment(root / "data" / "synthetic_geo_experiment.csv")
    )
    assumptions = [
        {
            "market": "Germany",
            "assumed_initial_marginal_contribution": 1.48,
            "diminishing_returns": 0.00019,
        },
        {
            "market": "France",
            "assumed_initial_marginal_contribution": 1.62,
            "diminishing_returns": 0.00028,
        },
        {
            "market": "UK",
            "assumed_initial_marginal_contribution": 1.42,
            "diminishing_returns": 0.00014,
        },
    ]
    allocation = allocation_scenario(assumptions, 1800, risk=0.15)
    packet = ai_packet(diags, exp, allocation)
    (root / "output").mkdir(exist_ok=True)
    (root / "output" / "analysis.json").write_text(
        json.dumps(packet, indent=2), encoding="utf-8"
    )
    return rows, diags, exp, assumptions, allocation, packet


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    _, diags, exp, _, _, _ = write_outputs(root)
    print("Analyzed", len(diags), "market/channel combinations")
    print(
        "Synthetic geo experiment DID estimate:", exp["effect_eur_per_day"], "EUR/day"
    )
    print("Wrote output/analysis.json")
