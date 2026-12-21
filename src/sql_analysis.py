"""Example SQL reporting layer implemented with Python's built-in SQLite."""

import csv, sqlite3
from pathlib import Path

SQL = """SELECT market, channel, period,
 ROUND(SUM(cost_eur),2) AS cost_eur, SUM(clicks) AS clicks,
 SUM(conversions) AS conversions,
 ROUND(SUM(referral_revenue_eur),2) AS referral_revenue_eur,
 ROUND(1.0*SUM(referral_revenue_eur)/NULLIF(SUM(cost_eur),0),3) AS roas,
 ROUND(1.0*SUM(cost_eur)/NULLIF(SUM(conversions),0),2) AS cpa_eur
 FROM campaign_daily GROUP BY market,channel,period ORDER BY market,channel,period"""


def run_sql(csv_path):
    with sqlite3.connect(":memory:") as con:
        con.execute(
            """CREATE TABLE campaign_daily(date TEXT,period TEXT,market TEXT,channel TEXT,
          impressions INTEGER,clicks INTEGER,cost_eur REAL,conversions INTEGER,referral_revenue_eur REAL)"""
        )
        with open(csv_path, newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        con.executemany(
            "INSERT INTO campaign_daily VALUES (?,?,?,?,?,?,?,?,?)",
            [
                (
                    r["date"],
                    r["period"],
                    r["market"],
                    r["channel"],
                    int(r["impressions"]),
                    int(r["clicks"]),
                    float(r["cost_eur"]),
                    int(r["conversions"]),
                    float(r["referral_revenue_eur"]),
                )
                for r in rows
            ],
        )
        con.row_factory = sqlite3.Row
        return [dict(row) for row in con.execute(SQL)]


if __name__ == "__main__":
    import json

    print(
        json.dumps(
            run_sql(
                Path(__file__).resolve().parents[1] / "data" / "synthetic_campaigns.csv"
            ),
            indent=2,
        )
    )
