"""Deterministic evidence packaging and constrained AI briefing; all inputs synthetic."""

from __future__ import annotations
import json, os, re, urllib.request


def _get(diags, market, channel):
    return next(d for d in diags if d["market"] == market and d["channel"] == channel)


def create_brief(diags):
    output = []
    for market, channel in [
        ("France", "brand"),
        ("Germany", "brand"),
        ("Germany", "generic"),
        ("France", "generic"),
        ("UK", "generic"),
        ("UK", "brand"),
    ]:
        d = _get(diags, market, channel)
        b, c = d["baseline"], d["recent"]
        ch = d["changes"]
        observations = [
            f"Spend: EUR {b['cost_eur']:,.0f} → EUR {c['cost_eur']:,.0f}",
            f"Clicks: {b['clicks']:,.0f} → {c['clicks']:,.0f}",
            f"Attributed referral revenue: EUR {b['referral_revenue_eur']:,.0f} → EUR {c['referral_revenue_eur']:,.0f}",
            f"ROAS: {b['roas']:.2f} → {c['roas']:.2f}",
        ]
        if market == "France" and channel == "brand":
            issue = "Conversion efficiency fell despite broadly stable acquisition volume and spend."
            next_steps = [
                "Check conversion action definitions and reporting lag",
                "Segment device, query mix and landing page",
                "Check hotel offer availability and tracking changes",
            ]
            priority = "HIGH"
        elif market == "Germany" and channel == "brand":
            issue = "Cost per click rose materially without a corresponding increase in clicks or conversions."
            next_steps = [
                "Check Change History and Smart Bidding targets",
                "Inspect Auction Insights and Search impression share",
                "Segment search terms, device and conversion lag",
            ]
            priority = "HIGH"
        elif channel == "generic":
            issue = "Low, stable attributed ROAS: persistent performance-level risk not detected by change-only alerts."
            next_steps = [
                "Confirm whether revenue value captures the intended business value",
                "Check marginal contribution, incrementality and longer-term outcomes",
                "Segment query intent and review bidding targets before changing spend",
            ]
            priority = "REVIEW"
        else:
            issue = "No material deterioration under the selected alert thresholds."
            next_steps = [
                "Monitor; validate attribution and conversion lag before any budget move"
            ]
            priority = "MONITOR"
        output.append(
            {
                "market": market,
                "channel": channel,
                "priority": priority,
                "finding": issue,
                "observations": observations,
                "next_checks": next_steps,
                "changes_pct": ch,
                "baseline": b,
                "recent": c,
                "decision": "Investigate; no autonomous bid or budget action.",
            }
        )
    return output


SYSTEM_PROMPT = """You are a cautious SEM analysis assistant. ONLY use facts in the provided JSON evidence. Write concise sections: Verified observations, Hypotheses (unverified), Specific Google Ads / Microsoft Ads checks, Business decision / approval gate, Caveats. DO NOT invent metrics, sources, auction activity or causal explanations. Never instruct an automatic bid or budget change. Distinguish attributed referral revenue from true incremental contribution. Treat all data as synthetic. Return plain text, no markdown tables."""


def offline_brief(item):
    # Transparent deterministic fallback, NOT an LLM.
    return (
        "VERIFIED OBSERVATIONS (synthetic)\n"
        + "\n".join("• " + x for x in item["observations"])
        + "\n\nINVESTIGATION PRIORITY\n"
        + item["finding"]
        + "\n\nPOSSIBLE EXPLANATIONS — NOT VERIFIED\nAuction, traffic mix, measurement, and site experience require independent evidence.\n"
        + "\nNEXT CHECKS\n"
        + "\n".join("• " + x for x in item["next_checks"])
        + "\n\nDECISION GATE\nNo automated budget changes. Validate evidence and obtain human approval.\n"
        + "\nLIMITATION\nSynthetic data, no actual ad-platform access or causal estimate."
    )


def llm_brief(
    item,
    api_key=None,
    model="gpt-4.1-mini",
    endpoint="https://api.openai.com/v1/chat/completions",
):
    """Optional real LLM integration; requires user's own key. Never send proprietary data."""
    key = api_key or os.getenv("OPENAI_API_KEY")
    if not key:
        raise RuntimeError(
            "Set OPENAI_API_KEY for live LLM output; use offline_brief otherwise."
        )
    if not endpoint.startswith("https://"):
        raise ValueError("HTTPS required")
    payload = {
        "model": model,
        "temperature": 0,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": json.dumps(item, ensure_ascii=False)},
        ],
    }
    req = urllib.request.Request(
        endpoint,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        result = json.load(resp)
    answer = result["choices"][0]["message"]["content"]
    if not answer or len(answer) > 14000:
        raise ValueError("Unusable AI response")
    return answer


if __name__ == "__main__":
    from pathlib import Path
    from src.engine import write_outputs

    root = Path(__file__).resolve().parents[1]
    _, diags, *_ = write_outputs(root)
    item = create_brief(diags)[0]
    print(llm_brief(item) if os.getenv("OPENAI_API_KEY") else offline_brief(item))
