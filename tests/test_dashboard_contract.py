"""Contract tests for the rendered offline dashboard."""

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


def test_experiment_labels(source):
    assert "Average € per day, before vs after" in source
    assert "difference between their changes" in source


def test_budget_slider_explained(source):
    assert "addEventListener('input',update)" in source
    assert "riskExplanation" in source
