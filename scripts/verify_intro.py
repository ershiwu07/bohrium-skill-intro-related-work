#!/usr/bin/env python3
"""Contract & preflight verifier for Intro & Related Work Skill (Track 04)."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

_SECRET_RE = re.compile(r"\bsk-[A-Za-z0-9]{20,}\b|\b(?:PLAYGROUND_TOKEN|DEEPSEEK_API_KEY)\s*=\s*['\"]?[A-Za-z0-9._\-]{12,}")


def verify_result(res: dict[str, Any], *, case_d: dict[str, Any] | None = None) -> tuple[bool, list[str]]:
    errs: list[str] = []
    if case_d:
        cid = str(case_d.get("case_id", ""))
        if cid and str(res.get("case_id", "")) != cid:
            errs.append("case_id_mismatch")
        for k in (case_d.get("output_contract") or {}):
            if k not in res:
                errs.append(f"missing_output_contract_key:{k}")
    if not res.get("sources"):
        errs.append("missing_sources")
    if not str(res.get("section_markdown") or res.get("markdown") or "").strip():
        errs.append("empty_section_markdown")
    if not res.get("claim_evidence_map"):
        errs.append("missing_claim_evidence_map")
    return len(errs) == 0, errs


def run_preflight(root: Path) -> dict[str, Any]:
    errs: list[str] = []
    checked: list[str] = []
    total = 0
    for req in ("SKILL.md", "SUBMISSION.md"):
        if not (root / req).exists():
            errs.append(f"missing:{req}")
    ignored = {".git", ".pytest_cache", "__pycache__", ".venv", "work", "output"}
    for p in sorted(root.rglob("*")):
        rel = p.relative_to(root)
        if any(x in ignored for x in rel.parts) or p.is_dir():
            continue
        if p.is_symlink() or p.suffix.lower() in {".pdf", ".docx", ".png", ".zip", ".pyc"}:
            errs.append(f"forbidden_file:{rel}")
            continue
        raw = p.read_bytes()
        if b"\x00" in raw:
            errs.append(f"binary_file:{rel}")
            continue
        txt = raw.decode("utf-8")
        if _SECRET_RE.search(txt):
            errs.append(f"secret_leak:{rel}")
        checked.append(str(rel).replace("\\", "/"))
        total += len(raw)
    if len(checked) > 50 or total > 2 * 1024 * 1024:
        errs.append("size_or_count_limit_exceeded")
    return {"preflight": {"ok": len(errs) == 0, "file_count": len(checked), "total_bytes": total, "errors": errs, "checked_files": checked}}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--result", type=Path)
    ap.add_argument("--case", type=Path)
    ap.add_argument("--preflight", type=Path)
    a = ap.parse_args()
    if a.preflight:
        r = run_preflight(a.preflight)
        print(json.dumps(r, indent=2))
        return 0 if r["preflight"]["ok"] else 1
    res = json.loads(a.result.read_text(encoding="utf-8"))
    cd = json.loads(a.case.read_text(encoding="utf-8")) if a.case and a.case.exists() else None
    ok, errs = verify_result(res, case_d=cd)
    print(json.dumps({"ok": ok, "errors": errs}, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
