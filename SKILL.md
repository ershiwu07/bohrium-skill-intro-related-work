---
name: evidence-linked-intro-and-related-work
description: Draft research introductions and related work from source materials, with bounded literature comparisons, research gaps, and traceable contribution claims.
---

> **EFFICIENCY RULE**: Treat `scripts/*.py` as **black-box CLIs**. Do NOT read `scripts/*.py`, `README.md`, `references/*`, or `SUBMISSION.md` unless a command fails. For multi-file corpora run `evidence.py /app/work/sources.json --prepare-dir /input` -> write `/app/work/ledger.json` + `/app/work/section.md` -> run `evidence.py /app/work/ledger.json /app/work/checked.json --case ... --section-md ... --emit-result ...` -> run `verify_intro.py` -> STOP immediately once `"ok": true`.

Read task.md and case.json together. Identify the requested section, target venue/language, supplied corpus, manuscript contribution and citation style. Distinguish the authors' current work from cited work and from desiderata. Use additional literature only if the task permits it, and cite verified records.

Work from a matrix before writing. Each prior work row should record the method, corpus/domain, assumptions, evaluation protocol, specific strength or limitation, citation ID and passage locator. Mark not reported per cell. Compare papers along the dimension that motivates this project. If protocols, units, populations or datasets differ, describe the design difference and avoid an unsupported performance ranking. Quote small passages for internal checks, then write the actual section in continuous prose with claims and citations near each other.

For introduction, connect problem stakes → current evidence → scoped research gap → approach/contribution. For related work, group by method or problem rather than chronology, give fair summaries, and give each group a specific comparison axis and boundary. State a gap relative to the reviewed works and documented settings. Reserve universal absence and novelty claims for independently sufficient search evidence. Tie each contribution to the supplied manuscript, code or results. Planned contributions remain plans.

Create `/app/work/ledger.json` with this schema and write the final prose section to `/app/work/section.md`:
```json
{
  "sources": {"p1": {"kind": "prior", "locator": "notes.json:p1", "work_id": "w1", "text": "..."}, "cur": {"kind": "current", "locator": "draft", "text": "..."}},
  "required_roles": ["prior_work", "comparison", "gap", "contribution"],
  "claims": [
    {"id": "c1", "role": "comparison", "comparison_axis": "accuracy vs speed", "text": "...", "evidence": [{"source": "p1", "quote": "exact substring"}, {"source": "p2", "quote": "exact substring"}]},
    {"id": "c2", "role": "gap", "scope": "explicit benchmark/setting bound (REQUIRED for any 'first'/'never' claim)", "text": "...", "evidence": [{"source": "p1", "quote": "exact substring"}]}
  ]
}
```
Run `python3 -B /skills/weekly-skill/scripts/evidence.py /app/work/ledger.json /app/work/checked.json --case /input/case.json --section-md /app/work/section.md --emit-result /app/output/result.json`. It validates locators, verbatim quotes, distinct works for comparisons, gap/superlative scope, and emits `/app/output/result.json` preserving `case_id` and all `output_contract` fields automatically. Repair only identified claims if `"status": "partial"`.

Run `python3 -B /skills/weekly-skill/scripts/verify_intro.py --result /app/output/result.json --case /input/case.json`.
**HARD STOP**: When `verify_intro.py` outputs `"ok": true`, do NOT inspect `result.json` with another Python call; immediately return your concise text summary with zero tool calls.
