"""Unit and adversarial counterexample tests for Intro & Related Work Skill (Track 04)."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import evidence  # noqa: E402
import verify_intro as vi  # noqa: E402


def test_clean_ledger_passes_all_rhetorical_roles() -> None:
    ledger = {
        "sources": {
            "p1": {"kind": "prior", "locator": "p1", "work_id": "w1", "text": "Zhang 2022 improved AUC by 4.1% using 3D structures."},
            "p2": {"kind": "prior", "locator": "p2", "work_id": "w2", "text": "Lee 2023 ran 12x faster without 3D coordinates."},
            "cur": {"kind": "current", "locator": "notes", "text": "Our Pareto benchmark evaluates noisy 3D pockets."},
        },
        "required_roles": ["prior_work", "comparison", "gap", "contribution"],
        "claims": [
            {"id": "c1", "role": "prior_work", "text": "3D GAT raises AUC.", "evidence": [{"source": "p1", "quote": "improved AUC by 4.1%"}]},
            {"id": "c2", "role": "comparison", "comparison_axis": "accuracy vs runtime", "text": "3D vs sequence tradeoff.", "evidence": [{"source": "p1", "quote": "4.1%"}, {"source": "p2", "quote": "12x faster"}]},
            {"id": "c3", "role": "gap", "scope": "noisy 3D pockets", "text": "Noisy tradeoff untested.", "evidence": [{"source": "p1", "quote": "using 3D structures"}]},
            {"id": "c4", "role": "contribution", "text": "Pareto benchmark.", "evidence": [{"source": "cur", "quote": "Pareto benchmark"}]},
        ],
    }
    res = evidence.audit(ledger)
    assert res["status"] == "ok"


def test_adversarial_ungrounded_quote_single_work_comparison_and_missing_gap_scope() -> None:
    ledger = {
        "sources": {"p1": {"kind": "prior", "locator": "p1", "work_id": "w1", "text": "Only one paper here."}},
        "claims": [
            {"id": "c1", "role": "comparison", "comparison_axis": "", "text": "A beats B.", "evidence": [{"source": "p1", "quote": "Only one paper"}]},
            {"id": "c2", "role": "gap", "scope": "", "text": "Gap.", "evidence": [{"source": "p1", "quote": "fabricated quote"}]},
        ],
    }
    res = evidence.audit(ledger)
    codes = {code for u in res["uncertainty"] for code in u["codes"]}
    assert res["status"] == "partial"
    assert "missing_comparison_axis_or_comparator" in codes
    assert "unlocated_evidence" in codes
    assert "missing_gap_scope" in codes


def test_preflight_passes_on_intro_skill() -> None:
    assert vi.run_preflight(Path(__file__).resolve().parent.parent)["preflight"]["ok"] is True
