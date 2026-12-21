"""Contract tests for the rendered offline dashboard."""

import json
import shutil
from pathlib import Path

import pytest

from build_dashboard import build_dashboard

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def source(tmp_path_factory):
    root = tmp_path_factory.mktemp("dashboard")
    shutil.copytree(ROOT / "data", root / "data")
    build_dashboard(root)
    return (root / "portfolio_demo.html").read_text(encoding="utf-8")


def test_priority_cards(source):
    assert source.count('<article class="priority">') == 3


def test_correct_js_metric_keys(source):
    for field in ("cpc", "cvr", "cpa", "roas"):
        assert f"['{field}',x=>" in source
    assert "['CPC',x=>" not in source


def test_experiment_comparison(source):
    section = source.split('<section id="experiment"', 1)[1].split("</section>", 1)[0]
    assert "Did the advertising intervention create additional value?" in section
    assert '"barmode":"group"' in section
    args = section.split("Plotly.newPlot(", 1)[1]
    traces, _ = json.JSONDecoder().raw_decode(args.split(",", 1)[1].lstrip())
    assert [trace["name"] for trace in traces] == ["Test region", "Control region"]
    for trace in traces:
        assert trace["type"] == "bar"
        assert trace["x"] == ["Before", "After"]
    assert "+€123.6" in section
    assert "+€52.1" in section
    assert "+€71.5 / day" in section


def test_budget_slider_explained(source):
    assert "addEventListener('input',update)" in source
    assert "riskExplanation" in source
