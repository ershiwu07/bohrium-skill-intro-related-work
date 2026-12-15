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


def test_unscoped_superlative_overclaim_blocked_and_scoped_allowed() -> None:
    base_sources = {
        "p1": {"kind": "prior", "locator": "p1", "work_id": "w1", "text": "Prior models ignored noisy sensors."},
        "cur": {"kind": "current", "locator": "cur", "text": "Our pipeline models Gaussian sensor noise."},
    }
    bad = {
        "sources": base_sources,
        "claims": [{"id": "c1", "role": "contribution", "text": "We present the first noise-aware tracker.", "evidence": [{"source": "cur", "quote": "models Gaussian sensor noise"}]}],
    }
    res_bad = evidence.audit(bad)
    assert res_bad["status"] == "partial"
    assert "unscoped_superlative_overclaim" in res_bad["uncertainty"][0]["codes"]

    good = {
        "sources": base_sources,
        "claims": [{"id": "c1", "role": "contribution", "scope": "within the 2020-2024 indoor LiDAR benchmarks reviewed", "text": "To our knowledge, the first benchmarked tracker under calibrated Gaussian noise.", "evidence": [{"source": "cur", "quote": "models Gaussian sensor noise"}]}],
    }
    assert evidence.audit(good)["status"] == "ok"


def test_same_work_id_comparison_counterexample_and_build_result() -> None:
    ledger = {
        "sources": {
            "p1a": {"kind": "prior", "locator": "p1:s1", "work_id": "same_w", "text": "Table 1 shows 80%."},
            "p1b": {"kind": "prior", "locator": "p1:s2", "work_id": "same_w", "text": "Table 2 shows 82%."},
        },
        "claims": [{"id": "c1", "role": "comparison", "comparison_axis": "accuracy", "text": "Compares two tables from same paper.", "evidence": [{"source": "p1a", "quote": "80%"}, {"source": "p1b", "quote": "82%"}]}],
    }
    res = evidence.audit(ledger)
    assert res["status"] == "partial"
    assert "missing_comparison_axis_or_comparator" in res["uncertainty"][0]["codes"]

    cd = {"case_id": "int_99", "output_contract": {"case_id": "", "section_markdown": "", "claim_evidence_map": []}}
    built = evidence.build_result(res, cd, ledger["sources"], "## Related Work\nGrounded.")
    ok, errs = vi.verify_result(built, case_d=cd)
    assert ok is True, errs


def test_prepare_sources_from_dir_indexes_json_and_markdown(tmp_path: Path) -> None:
    (tmp_path / "case.json").write_text('{"case_id": "skip_me"}', encoding="utf-8")
    (tmp_path / "notes.json").write_text('{"papers": [{"id": "P1", "author": "Kim 2024", "claim": "Method X scales linearly."}], "our_gap": "No OOD eval."}', encoding="utf-8")
    (tmp_path / "extra.md").write_text("Background paragraph two.", encoding="utf-8")
    prep = evidence.prepare_sources_from_dir(tmp_path)
    assert "case.json" not in prep["files_scanned"]
    assert "P1" in prep["sources"] and "current_gap_note" in prep["sources"] and "extra_p1" in prep["sources"]


def test_prepare_bib_and_sources_file_cli_merge(monkeypatch, tmp_path: Path) -> None:
    import json
    (tmp_path / "refs.bib").write_text("@article{chen2023,\n  author={Chen, L.},\n  title={Sparse Attention Survey},\n  year={2023}\n}\n", encoding="utf-8")
    prep = evidence.prepare_sources_from_dir(tmp_path)
    assert "chen2023" in prep["sources"] and "Sparse Attention Survey" in prep["sources"]["chen2023"]["text"]
    src_p, led_p, chk_p, res_p = tmp_path / "sources.json", tmp_path / "ledger.json", tmp_path / "checked.json", tmp_path / "result.json"
    src_p.write_text(json.dumps(prep), encoding="utf-8")
    led_p.write_text(json.dumps({"claims": [{"id": "c1", "role": "prior_work", "text": "Chen surveyed sparse attention.", "evidence": [{"source": "chen2023", "quote": "Sparse Attention Survey"}]}]}), encoding="utf-8")
    case_p = tmp_path / "case.json"
    case_p.write_text(json.dumps({"case_id": "int_bib", "output_contract": {"case_id": "", "section_markdown": "", "claim_evidence_map": []}}), encoding="utf-8")
    monkeypatch.setattr(sys, "argv", ["evidence.py", str(led_p), str(chk_p), "--sources-file", str(src_p), "--case", str(case_p), "--emit-result", str(res_p)])
    evidence.main()
    chk = json.loads(chk_p.read_text(encoding="utf-8"))
    assert chk["status"] == "ok" and chk["coverage"]["prior_work"] == 1
    res = json.loads(res_p.read_text(encoding="utf-8"))
    assert res["case_id"] == "int_bib" and len(res["sources"]) == 1
