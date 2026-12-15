---
name: evidence-linked-intro-and-related-work
description: Draft research introductions and related work from source materials, with bounded literature comparisons, research gaps, and traceable contribution claims.
---

> **EFFICIENCY RULE**: Do NOT read `scripts/evidence.py` or `SUBMISSION.md` source code. Build `/app/work/ledger.json` -> run `evidence.py` -> immediately write `/app/output/result.json` (do NOT re-read/print `checked.json` separately) -> run `verify_intro.py` -> STOP immediately once `"ok": true`.

Read task.md and case.json together. Identify the requested section, target venue/language, supplied corpus, manuscript contribution and citation style. Distinguish the authors' current work from cited work and from desiderata. Use additional literature only if the task permits it, and cite verified records.

Work from a matrix before writing. Each prior work row should record the method, corpus/domain, assumptions, evaluation protocol, specific strength or limitation, citation ID and passage locator. Mark not reported per cell. Compare papers along the dimension that motivates this project. If protocols, units, populations or datasets differ, describe the design difference and avoid an unsupported performance ranking. Quote small passages for internal checks, then write the actual section in continuous prose with claims and citations near each other.

For introduction, connect problem stakes → current evidence → scoped research gap → approach/contribution. For related work, group by method or problem rather than chronology, give fair summaries, and give each group a specific comparison axis and boundary. State a gap relative to the reviewed works and documented settings. Reserve universal absence and novelty claims for independently sufficient search evidence. Tie each contribution to the supplied manuscript, code or results. Planned contributions remain plans.

Create /app/work/ledger.json with sources keyed by ID (kind prior/current, text, locator, optional material and work_id). Include claims with id, role (context, prior_work, comparison, gap, contribution), text, and evidence containing source and an exact quote. Add comparison_axis for comparisons and scope for gaps. List task-required roles in required_roles. Run `python3 -B /skills/weekly-skill/scripts/evidence.py /app/work/ledger.json /app/work/checked.json`. It checks locators, exact quotes, separate works for comparisons and scoped gap coverage. Check entailment and citations yourself. Repair only identified claims and retain unresolved limits.

Write the requested final section in the requested editable format plus /app/output/result.json with case_id and all requested output_contract fields. Preserve the link from each material claim to its evidence and keep missing items and usage limits reproducible. Run `python3 -B /skills/weekly-skill/scripts/verify_intro.py --result /app/output/result.json --case /input/case.json`; once `"ok": true`, STOP immediately.
