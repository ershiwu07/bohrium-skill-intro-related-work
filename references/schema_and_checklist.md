# Introduction & Related Work Grounding Rules

- **Claim-Evidence Ledger (`scripts/evidence.py`)**: Every claim in `context`, `prior_work`, `comparison`, `gap`, and `contribution` must bind to exact substring quotes and locators in `sources`.
- **Distinct Comparator & Comparison Axis**: A `comparison` claim requires `>= 2` distinct prior works (`work_id`) and an explicit `comparison_axis` (never unsupported cross-protocol rankings).
- **Scoped Research Gap & Honest Contributions**: Every `gap` claim requires explicit `scope`; every `contribution` claim must cite `kind == "current"` evidence rather than unverified prior work.
