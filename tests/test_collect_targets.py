"""T2.6b targeted collection: which MoH atoms become questions for the collector (scripts/workflows/collect_targets.py)."""
import importlib.util
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("collect_targets", ROOT / "scripts" / "workflows" / "collect_targets.py")
ct = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ct)


def _a(aid, **kw):
    return dict({"atom_id": aid, "value_kind": "num", "slot_type": "dose", "condition": "", "disease": ""}, **kw)


def test_target_rule():
    have = {"A-2", "A-3", "A-4", "A-5"}
    dec = {"A-2": ["no", "no"], "A-3": ["no", "partial"], "A-5": ["no"]}
    busy = {"A-5"}
    args = dict(have=have, dec=dec, busy=busy, skip=set(), cond=None)
    assert ct.is_target(_a("A-1"), unmatched=False, **args)                 # no candidate at all
    assert not ct.is_target(_a("A-2"), unmatched=False, **args)             # first round: candidates exist
    assert ct.is_target(_a("A-2"), unmatched=True, **args)                  # every reviewed pair rejected
    assert not ct.is_target(_a("A-3"), unmatched=True, **args)              # one pair accepted
    assert not ct.is_target(_a("A-4"), unmatched=True, **args)              # candidates not reviewed yet
    assert not ct.is_target(_a("A-5"), unmatched=True, **args)              # a pair still pending
    assert not ct.is_target(_a("A-1", slot_type="procedure"), unmatched=True, **args)
    assert not ct.is_target(_a("A-1", extraction={"restates": {"atom_id": "A-0"}}), unmatched=True, **args)   # D40
    assert not ct.is_target(_a("A-1"), unmatched=True, **dict(args, skip={"A-1"}))
    sti = re.compile("giang mai|lậu", re.I)
    assert ct.is_target(_a("A-1", condition="Lậu không biến chứng"), unmatched=True, **dict(args, cond=sti))
    assert not ct.is_target(_a("A-1", condition="HIV"), unmatched=True, **dict(args, cond=sti))


def test_listed_reads_earlier_target_files(tmp_path):
    d = tmp_path / "logs" / "wf" / "collect"
    d.mkdir(parents=True)
    (d / "hiv_targets.md").write_text("# t\n\n- A-1 · dose/num · x\n- A-2 · dose/num\ntext\n", encoding="utf-8")
    (d / "ckd_targets_u.md").write_text("- A-3 · threshold/num\n", encoding="utf-8")
    assert ct.listed(tmp_path) == {"A-1", "A-2", "A-3"}
