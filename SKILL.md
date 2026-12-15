---
name: evidence-linked-intro-and-related-work
description: Draft research introductions and related work from source materials, with bounded literature comparisons, research gaps, and traceable contribution claims.
---

> **EFFICIENCY RULE (CRITICAL)**: Treat `scripts/*.py` as **black-box CLIs**. **DO NOT** inspect `scripts/*.py`, `references/*`, `README.md`, `SUBMISSION.md`, or `SKILL.md`, and **DO NOT** run `--help` — every CLI flag and JSON schema is below. Follow Steps 1–3 directly and **STOP immediately once `verify_intro.py` returns `"ok": true`**.

Read `/input/case.json` and `task.md`. Distinguish prior works (`kind: "prior"`, each distinct paper having a unique `work_id`) from the authors' current work (`kind: "current"`). Never rank benchmarks across differing protocols/datasets, never write unscoped universal novelty claims (`"first"`, `"never"`, `"首次"`, `"从未"` MUST carry explicit `scope`), and never present planned contributions as completed results.

### Step 1 — Index Input Corpus (JSON/Markdown/TXT/BibTeX)
```bash
python3 -B /skills/weekly-skill/scripts/evidence.py /app/work/sources.json --prepare-dir /input
```

### Step 2 — Write Claim Ledger + Prose Section, Then Audit & Emit Result
Write `/app/work/ledger.json` (referencing `source` IDs from `sources.json`, overriding/adding any `sources` entries only if needed) AND write `/app/work/section.md`:
```json
{
  "required_roles": ["prior_work", "comparison", "gap", "contribution"],
  "claims": [
    {"id": "c1", "role": "comparison", "comparison_axis": "accuracy vs speed", "text": "...", "evidence": [{"source": "P1", "quote": "exact substring"}, {"source": "P2", "quote": "exact substring"}]},
    {"id": "c2", "role": "gap", "scope": "explicit benchmark/setting bound (REQUIRED for any 'first'/'never' claim)", "text": "...", "evidence": [{"source": "current_gap_note", "quote": "exact substring"}]}
  ]
}
```
Then run:
```bash
python3 -B /skills/weekly-skill/scripts/evidence.py /app/work/ledger.json /app/work/checked.json \
  --sources-file /app/work/sources.json --case /input/case.json --section-md /app/work/section.md --emit-result /app/output/result.json
```
*(Note: `--sources-file` automatically merges `/app/work/sources.json` into `ledger.json`, and `--emit-result` writes `/app/output/result.json` preserving `case_id` and all `output_contract` fields. If `"status": "partial"`, repair only flagged `claims` and re-run.)*

### Step 3 — Verify Contract & HARD STOP
```bash
python3 -B /skills/weekly-skill/scripts/verify_intro.py --result /app/output/result.json --case /input/case.json
```
**HARD STOP**: When `verify_intro.py` outputs `"ok": true`, do NOT inspect `result.json` or `checked.json` with another Python call; immediately return your concise text summary with zero tool calls.
