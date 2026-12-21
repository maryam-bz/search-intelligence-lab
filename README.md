# Search Intelligence Lab — application portfolio

**Independent project by Maryam Bahrami Zanjani · December 2026**  
[Open the live dashboard](https://maryam-bz.github.io/search-intelligence-lab/) or open `portfolio_demo.html` offline. All data are synthetic. Not affiliated with trivago.

## Why it exists
An experimental SEM decision-support workflow built during a career transition from physics and energy optimization. The goal is to show a reproducible path from marketing signals to human-reviewed investigation, not simulate years of Google Ads experience.

## Features and truth labels

| Feature | Actually implemented | Important limit |
|---|---|---|
| Executive overview | Priority findings, baseline/recent comparisons, branded/generic coverage | Priority ordering is illustrative and not based on verified contribution margins |
| Investigation | Six market/channel views; CPC, CVR, CPA, ROAS; next checks | Google Ads metrics are **separately fabricated** for learning, not scraped from ad accounts |
| SQL | SQLite aggregation, compared to Python results | No production data warehouse or Looker connection |
| AI investigator | Deterministic offline preview + optional runnable LLM API call | Offline preview is **not AI**; optional LLM execution needs own key and human review |
| Geo experiment | Test/control time series, transparent DiD arithmetic | One test/control geo, nonrandom data. **No valid causal interval** or actual incrementality result |
| Allocation | Interactive diminishing-return scenario and downside adjustment | Response parameters fictional, not inferred from experimental evidence. Not a bid recommendation |
| Tests | `uv run pytest -v` | Tests validate calculations/code, not business assumptions |

## Reproduce with uv and Python 3.12+

Run these commands from the repository root. uv manages the local `.venv`.

```bash
uv sync --locked
uv run black .
uv run pytest -v
uv run python -m src.engine
uv run python -m src.sql_analysis
uv run python -m src.investigator  # deterministic fallback, clearly labelled
uv run python build_dashboard.py
```

Optional **real LLM** briefing with your own OpenAI API key:

```bash
OPENAI_API_KEY=your-key uv run python -m src.investigator
```

API calls can incur costs and should only be used with authorized data. The optional generator has prompt constraints but **does not automatically verify LLM factuality**; always cross-check the output against JSON and request human approval. No ad-platform API or live budget changes exist.

## Files

- `templates/dashboard.html` — Jinja2 template used by `build_dashboard.py`

- `portfolio_demo.html` — offline presentation (no external JavaScript dependencies)
- `src/engine.py` — deterministic KPI, flags, DiD arithmetic, assumed allocation scenario
- `src/investigator.py` — evidence packets, deterministic example and optional live API integration
- `src/sql_analysis.py` — SQLite reporting
- `data/` — synthetic datasets, including separate fabricated platform diagnostics
- `docs/PLATFORM_INVESTIGATION.md` — Google Ads investigation questions
- `docs/EXPERIMENT_DESIGN.md` — uncertainty and design limitations
- `docs/MODEL_CARD.md` — response-curve assumptions
- `docs/AI_INTEGRATION.md` — AI boundaries and review
- `tests/` — unit tests

## Sources for platform definitions
- trivago role: https://careers.trivago.com/job/r8968537002/
- Google Ads impression share: https://support.google.com/google-ads/answer/7103314
- Google Ads Auction Insights: https://support.google.com/google-ads/answer/2579754
- Google geo studies: https://support.google.com/google-ads/answer/18073432

**What I learned:** Stable campaign data can conceal persistent economic problems. Accurate metrics don't establish causality. An optimization output is only as credible as the evidence used to calibrate it. An LLM can help draft a decision memo, but it should not determine the numbers or execute marketing spend.


## December 20, 2026 interaction and clarity fixes

- Fixed a JavaScript initialization bug: campaign metric keys are lowercase in the data (`cpc`, `cvr`, `cpa`, `roas`), so the detail panels and budget slider now initialize correctly.
- Differentiated all four branded/generic baseline/recent ROAS series using distinct fills, outlines, and baseline hatch patterns.
- Replaced a noisy daily geography time series with pre/post average daily contribution for test and control, plus a worked difference-in-differences explanation. The arithmetic result is **illustrative, not credible causal evidence**.
- Added a visible explanation that the downside slider discounts assumed marginal contribution and recomputes allocations and net hypothetical value.
- Verified campaign tabs, prefilled evidence, slider at 15% and 55%, and no horizontal overflow in headless Chromium at 1400px and 390px.

The standalone HTML includes Plotly locally and can be opened in a normal browser without a server or API key. The optional live-LLM workflow is separate.

## GitHub Pages

In **Settings → Pages → Build and deployment**, select **GitHub Actions** as the source once. The existing `gh-pages` branch stores the generated site.

Each push to `main` runs Black and pytest, rebuilds the dashboard with uv, updates `gh-pages`, and deploys the same files to Pages. The workflow uses the built-in GitHub token. To republish manually, run **Actions → Publish dashboard → Run workflow** on `main`.
