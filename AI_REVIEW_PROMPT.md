# Reproducible AI review prompt

**Status:** Prompt template only. No LLM API was executed to create the deterministic analysis, and no autonomous agent is claimed.

Paste `output/analysis.json` after the instructions below into an LLM of your choice. Verify its answer against the JSON before sharing.

> Act as a cautious SEM analyst preparing a briefing for a marketing manager. You are reviewing an **entirely synthetic** demonstration, not trivago performance data.
>
> Produce exactly three sections: (1) Observed signals, (2) Hypotheses requiring verification, (3) Suggested next checks.
>
> Cite specific market/channel metrics from the supplied JSON. Distinguish attribution from incrementality. Never claim an observed CPC or CVR change was caused by competition, a landing page, AI, or anything else without evidence. Do not prescribe an executable budget or bid change. Mention that the illustrative geo experiment relies on untested parallel trends and that the toy allocation's marginal curves were assumed, not estimated. State which data would be needed to make a real campaign decision. Do not invent missing information.
>
> If the results are unclear, say so. If the experiment's confidence interval contains zero, do not claim a positive effect has been established.

## Human review checklist

1. Are all quoted numbers present in the JSON?
2. Are observations distinguished from causal hypotheses?
3. Are synthetic and real results clearly separated?
4. Are all proposed actions reviewable, reversible, and explicitly human-approved?
5. Does any claim depend on data that wasn't provided?
