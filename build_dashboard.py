"""Build standalone, accessible, offline portfolio with genuine interactive decisions."""

from pathlib import Path
import csv
import json

from jinja2 import Environment, FileSystemLoader, StrictUndefined
import plotly.graph_objects as go
from plotly.offline import plot
from src.engine import write_outputs
from src.investigator import create_brief, offline_brief
from src.sql_analysis import run_sql, SQL

ROOT = Path(__file__).resolve().parent
BLUE = "#1265AE"
TEAL = "#1397A7"
ORANGE = "#F3A444"
CORAL = "#E56F66"
NAVY = "#19344F"
MUTED = "#60758B"


def figure(fig, include=False, height=350):
    fig.update_layout(
        height=height,
        autosize=True,
        title=None,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Arial, sans-serif", color=MUTED, size=12),
        margin=dict(l=58, r=24, t=40, b=78),
        legend=dict(
            orientation="h",
            x=0.5,
            xanchor="center",
            y=-0.26,
            yanchor="top",
            font=dict(size=11),
            bgcolor="rgba(0,0,0,0)",
        ),
        xaxis=dict(showgrid=False, automargin=True, tickfont=dict(size=11)),
        yaxis=dict(
            gridcolor="#E8EFF5", zeroline=False, automargin=True, tickfont=dict(size=11)
        ),
        hoverlabel=dict(bgcolor="#fff", font=dict(color=NAVY, size=12)),
    )
    return plot(
        fig,
        output_type="div",
        include_plotlyjs=include,
        config={"displayModeBar": False, "responsive": True},
    )


def build_dashboard(root: Path = ROOT):
    rows, diags, exp, assumptions, *_ = write_outputs(root)
    brief = create_brief(diags)
    sql = run_sql(root / "data" / "synthetic_campaigns.csv")
    fig = go.Figure()
    for market, col in [("Germany", BLUE), ("France", TEAL), ("UK", ORANGE)]:
        daily = sorted(
            [r for r in rows if r["market"] == market and r["channel"] == "brand"],
            key=lambda x: x["date"],
        )
        fig.add_trace(
            go.Scatter(
                x=[x["date"][5:] for x in daily],
                y=[x["cost_eur"] / x["clicks"] for x in daily],
                name=market,
                mode="lines+markers",
                line=dict(color=col, width=2.6),
                marker=dict(size=4),
                hovertemplate="%{x}<br>€%{y:.2f} CPC<extra>" + market + "</extra>",
            )
        )
    fig.add_vline(x=13.5, line_color="#9AABBB", line_dash="dot") if False else None
    fig.update_yaxes(tickprefix="€", tickformat=".2f")
    chart_cpc = figure(fig, True)

    fig = go.Figure()
    for ch, col in [("brand", BLUE), ("generic", "#D47A1F")]:
        for period, opacity in [("baseline", 1), ("recent", 1)]:
            names = ["Germany", "France", "UK"]
            ys = [
                next(d for d in diags if d["market"] == m and d["channel"] == ch)[
                    period
                ]["roas"]
                for m in names
            ]
            fig.add_trace(
                go.Bar(
                    name=ch.title() + " · " + period.title(),
                    x=names,
                    y=ys,
                    marker=dict(
                        color=(
                            {"brand": "#A6CBEB", "generic": "#F9D39F"}[ch]
                            if period == "baseline"
                            else col
                        ),
                        line=dict(color=col, width=1.5 if period == "baseline" else 0),
                        pattern=dict(
                            shape="/" if period == "baseline" else "",
                            fgcolor=col,
                            solidity=0.16 if period == "baseline" else 0.3,
                        ),
                    ),
                    hovertemplate="%{x}<br>%{y:.2f}x attributed ROAS<extra>"
                    + ch.title()
                    + " · "
                    + period.title()
                    + "</extra>",
                )
            )
    fig.add_hline(
        y=1,
        line_color=CORAL,
        line_dash="dash",
        annotation_text="1.0x attributed break-even",
        annotation_position="top left",
        annotation_font_color=CORAL,
    )
    fig.update_layout(
        barmode="group",
        bargap=0.24,
        legend=dict(
            orientation="h",
            x=0.5,
            xanchor="center",
            y=-0.3,
            yanchor="top",
            font=dict(size=10),
        ),
    )
    fig.update_yaxes(ticksuffix="x", tickformat=".1f")
    chart_roas = figure(fig, height=360)

    fig = go.Figure()
    for m, col in [("Germany", BLUE), ("France", TEAL), ("UK", ORANGE)]:
        d = next(x for x in diags if x["market"] == m and x["channel"] == "brand")
        fig.add_trace(
            go.Bar(
                name=m,
                x=["Baseline", "Recent"],
                y=[d["baseline"]["cpa"], d["recent"]["cpa"]],
                marker_color=col,
                hovertemplate="%{x}: €%{y:.2f}<extra>" + m + "</extra>",
            )
        )
    fig.update_layout(barmode="group")
    fig.update_yaxes(tickprefix="€")
    chart_cpa = figure(fig, height=330)

    with (root / "data" / "synthetic_geo_experiment.csv").open(
        newline="", encoding="utf-8"
    ) as file:
        geo_rows = list(csv.DictReader(file))
    geo_means = {}
    for group in ["test", "control"]:
        for period in ["pre", "post"]:
            vals = [
                float(r["total_contribution_eur"])
                for r in geo_rows
                if r["group"] == group and r["period"] == period
            ]
            geo_means[(group, period)] = sum(vals) / len(vals)
    fig = go.Figure()
    for group, col in [("test", BLUE), ("control", "#D47A1F")]:
        fig.add_trace(
            go.Scatter(
                x=["Before", "After"],
                y=[geo_means[(group, p)] for p in ["pre", "post"]],
                name=group.title() + " region",
                mode="lines+markers+text",
                line=dict(color=col, width=3.5),
                marker=dict(size=10),
                text=[f"€{geo_means[(group,p)]:,.0f}" for p in ["pre", "post"]],
                textposition="top center",
                textfont=dict(color=col, size=12),
                hovertemplate="%{x}: €%{y:,.2f} per day<extra>"
                + group.title()
                + "</extra>",
            )
        )
    fig.update_layout(
        margin=dict(l=65, r=38, t=42, b=84),
        yaxis_title="Avg daily total contribution (€)",
        xaxis_title=None,
    )
    fig.update_yaxes(tickprefix="€", tickformat=",.0f")
    chart_geo = figure(fig, height=375)
    exp_parts = {
        g: geo_means[(g, "post")] - geo_means[(g, "pre")] for g in ["test", "control"]
    }
    geo_summary = (
        f"Test region: €{geo_means[('test','pre')]:,.0f} → €{geo_means[('test','post')]:,.0f} per day "
        f"(change {exp_parts['test']:+.1f}). Control region: €{geo_means[('control','pre')]:,.0f} → €{geo_means[('control','post')]:,.0f} "
        f"(change {exp_parts['control']:+.1f}). Difference between changes: {exp['effect_eur_per_day']:+.1f} €/day."
    )

    with (root / "data" / "synthetic_platform_diagnostics.csv").open(
        newline="", encoding="utf-8"
    ) as file:
        platform = list(csv.DictReader(file))
    # Programmatically driven tab UI; facts and recommendations generated from Python evidence
    obj = []
    for item in brief:
        obj.append(
            {
                "id": item["market"] + "_" + item["channel"],
                "market": item["market"],
                "channel": item["channel"],
                "priority": item["priority"],
                "finding": item["finding"],
                "next_checks": item["next_checks"],
                "observations": item["observations"],
                "offline": offline_brief(item),
                "baseline": {
                    k: item["baseline"][k]
                    for k in [
                        "cost_eur",
                        "clicks",
                        "conversions",
                        "cpc",
                        "cvr",
                        "cpa",
                        "roas",
                        "referral_revenue_eur",
                    ]
                },
                "recent": {
                    k: item["recent"][k]
                    for k in [
                        "cost_eur",
                        "clicks",
                        "conversions",
                        "cpc",
                        "cvr",
                        "cpa",
                        "roas",
                        "referral_revenue_eur",
                    ]
                },
                "platform": (
                    [r for r in platform if r["market"] == item["market"]]
                    if item["channel"] == "brand"
                    else []
                ),
            }
        )

    env = Environment(
        loader=FileSystemLoader(ROOT / "templates"),
        autoescape=True,
        undefined=StrictUndefined,
    )
    content = env.get_template("dashboard.html").render(
        cases=obj,
        assumptions=assumptions,
        sql=sql,
        sql_code=SQL,
        chart_cpc=chart_cpc,
        chart_roas=chart_roas,
        chart_cpa=chart_cpa,
        chart_geo=chart_geo,
        experiment_effect=f"{exp['effect_eur_per_day']:+.1f} €",
        geo_summary=geo_summary,
    )
    (root / "portfolio_demo.html").write_text(content, encoding="utf-8")
    (root / "output" / "campaign_briefs.json").write_text(
        json.dumps(obj, indent=2, ensure_ascii=False)
    )
    (root / "output" / "sql_results.json").write_text(json.dumps(sql, indent=2))


if __name__ == "__main__":
    build_dashboard()
