"""Reproducible fictional search-advertising scenarios. NOT real trivago data."""

import csv
import random
from datetime import date, timedelta
from pathlib import Path

rnd = random.Random(2418)
root = Path(__file__).resolve().parent
rows = []
params = {
    "Germany": (11500, 0.062, 0.48, 0.056, 1.52),
    "France": (9700, 0.052, 0.53, 0.061, 1.42),
    "UK": (8400, 0.058, 0.61, 0.055, 1.61),
}
for j in range(28):
    day = date(2026, 10, 1) + timedelta(days=j)
    for market, (imp0, ctr0, cpc0, cvr0, rev0) in params.items():
        for channel in ("brand", "generic"):
            generic = channel == "generic"
            impress = max(
                20, round(imp0 * (0.6 if generic else 1.0) * rnd.uniform(0.91, 1.1))
            )
            ctr = ctr0 * (0.72 if generic else 1) * rnd.uniform(0.94, 1.06)
            clicks = round(impress * ctr)
            cpc = cpc0 * (1.85 if generic else 1) * rnd.uniform(0.95, 1.05)
            cvr = cvr0 * (0.52 if generic else 1) * rnd.uniform(0.94, 1.06)
            # Inject clear anomalies only for the recent brand period.
            if j >= 14 and channel == "brand" and market == "Germany":
                cpc *= 1.28
            if j >= 14 and channel == "brand" and market == "France":
                cvr *= 0.64
            conversions = round(clicks * cvr)
            cost = round(clicks * cpc, 2)
            revenue = round(
                conversions * rev0 * (11 if generic else 13), 2
            )  # attributed referral revenue
            rows.append(
                {
                    "date": day.isoformat(),
                    "period": "baseline" if j < 14 else "recent",
                    "market": market,
                    "channel": channel,
                    "impressions": impress,
                    "clicks": clicks,
                    "cost_eur": cost,
                    "conversions": conversions,
                    "referral_revenue_eur": revenue,
                }
            )
with open(root / "synthetic_campaigns.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=rows[0])
    w.writeheader()
    w.writerows(rows)
# Illustration deliberately has a test effect; random sample variation remains.
exp = []
for j in range(28):
    period = "pre" if j < 14 else "post"
    for group in ("test", "control"):
        baseline = 1180 if group == "test" else 1140
        trend = 50 if period == "post" else 0
        treatment = 65 if group == "test" and period == "post" else 0
        noise = rnd.gauss(0, 40)
        exp.append(
            {
                "date": (date(2026, 10, 1) + timedelta(days=j)).isoformat(),
                "group": group,
                "period": period,
                "total_contribution_eur": round(
                    baseline + trend + treatment + noise, 2
                ),
            }
        )
with open(
    root / "synthetic_geo_experiment.csv", "w", newline="", encoding="utf-8"
) as f:
    w = csv.DictWriter(f, fieldnames=exp[0])
    w.writeheader()
    w.writerows(exp)
print(
    "Created",
    len(rows),
    "synthetic campaign observations and",
    len(exp),
    "geo experiment observations",
)
