# Synthetic geography experiment: interpretation rules

## Question
Would a targeted increase in branded-search investment create incremental **total** contribution in selected markets compared with a valid control?

## What the included data actually prove
Nothing about trivago. They are manufactured daily outcomes across two groups. Difference-in-differences is provided as arithmetic only. With just one test and one control geography, repeated days cannot be interpreted as independent randomized experimental units. The earlier IID daily-observation 95% confidence interval was removed from the demo because its precision would be misleading. A difference of mean changes is **not** by itself a robust causal claim.

## Before real deployment
1. Define spend treatment and baseline, unit of assignment, and primary outcome (ideally total contribution net of relevant variable costs; incremental spend must also be considered).
2. Select comparable geographies, avoid cross-region contamination, randomize where possible, and use multiple independent matched geographic units.
3. Plot and assess pre-intervention trends; pre-register duration, sample size/power and spillover checks.
4. Check metric quality, seasonality and measurement lag; estimate uncertainty with an experimental design-aware method (e.g. matched-geography or cluster-level inference).
5. Report incremental contribution and marginal ROAS with uncertainty; require human sign-off before scaling.

Google documentation: https://support.google.com/google-ads/answer/18073432 and https://support.google.com/google-ads/answer/14097193
