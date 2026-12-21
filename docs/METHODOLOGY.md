# Methodology and limitations (v2)

All market records are synthetic. Aggregate first, divide second: CTR = clicks/impressions; CPC = spend/clicks; CVR = conversions/clicks; CPA = spend/conversions; attributed ROAS = attributed referral revenue/spend. Zero denominators yield null. Comparing baseline and recent 14-day windows is descriptive, not a significance test. Thresholds for alerts are illustrative and the workflow additionally reviews persistently low attributed ROAS, not only changes.

Google diagnostic figures are separately simulated, only for learning reporting terminology; no platform access was used. Search impression share, lost IS rank/budget and Auction Insights should be checked in real accounts, subject to availability and reporting definitions. Hypotheses about competition, query mix, tracking or landing pages remain hypotheses.

The geo experiment: difference-in-differences is shown as arithmetic; single treated/control units are inadequate for design-aware causal uncertainty, so v2 omits the original misleading IID interval. See EXPERIMENT_DESIGN.md.

The allocation model maximizes fictional incremental net return under assumed concave marginal curves and downside adjustment, and is disconnected from the campaign/geo observations by design; see MODEL_CARD.md.

AI: A real API integration is optional. The offline preview is deterministic, and should not be represented as AI-generated. See AI_INTEGRATION.md.
