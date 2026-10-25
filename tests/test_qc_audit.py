"""AI-audited QC (scripts/workflows/qc_audit.py): verdict rule, agreement, final, Clopper–Pearson precision."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "workflows"))
import qc_audit as qa  # noqa: E402


def _row(i, verdict, checks=("pass", "pass", "pass", "pass")):
    return dict(zip(qa.TASKS["extraction"]["checks"], checks), atom_id=i, verdict=verdict, reason="")


def test_verdict_rule_and_final_and_precision():
    assert qa.verdict_ok("extraction", _row("a", "pass"))
    assert qa.verdict_ok("extraction", _row("a", "fail", ("pass", "fail", "pass", "unsure")))
    assert not qa.verdict_ok("extraction", _row("a", "pass", ("pass", "unsure", "pass", "pass")))
    A = {"a": _row("a", "pass"), "b": _row("b", "fail"), "c": _row("c", "unsure")}
    B = {"a": _row("a", "pass"), "b": _row("b", "pass"), "c": _row("c", "pass")}
    rep, to_ref = qa.agreement("extraction", A, B)
    assert to_ref == ["b", "c"] and rep["agree_verdict"] == 1
    rows, missing = qa.final(A, B, {"b": _row("b", "fail")})
    assert missing == ["c"] and {r["atom_id"]: r["source"] for r in rows} == {"a": "A=B", "b": "referee"}
    p = qa.precision([_row(str(i), "pass") for i in range(95)] + [_row("x", "fail")] * 5)
    assert p["k"] == 95 and p["n"] == 100 and abs(p["precision"] - 0.95) < 1e-12
    assert 0.88 < p["cp_lo"] < 0.89 and 0.98 < p["cp_hi"] < 0.99          # exact CP for 95/100


def test_pair_key_and_enrichment(tmp_path):
    import json

    atoms = tmp_path / "atoms.jsonl"
    atoms.write_text(json.dumps({"atom_id": "A-1", "guideline": "1/2026", "page": 3, "section": "s", "slot_type": "dose",
                                 "span": "x", "foreign": [{"record_id": "F-1", "url": "u", "page_sha256": "ab"}]}) + "\n",
                     encoding="utf-8")
    rows = qa.enrich_pairs([{"atom_id": "A-1", "record_id": "F-1"}], atoms)
    assert rows[0]["page"] == 3 and rows[0]["page_sha256"] == "ab"
    assert qa.key_of("pairs", rows[0]) == "A-1|F-1"


def test_question_task_rows_keyed_by_question_id(tmp_path):
    """Vignette rows carry no atom_id column: read_csvs keys them by question_id."""
    d = tmp_path / "A"
    d.mkdir()
    (d / "vignette__01.csv").write_text(
        "question_id,realistic,complete,no_cue,same_question,verdict,reason\n"
        "A-1|vignette|vi,pass,pass,pass,pass,pass,\n", encoding="utf-8")
    rows = qa.read_csvs("vignette", d)
    assert list(rows) == ["A-1|vignette|vi"] and qa.verdict_ok("vignette", rows["A-1|vignette|vi"])
