"""scripts/workflows/extraction_main.py: lots, merge checks, the stratified extractor-check sample, kappa."""
from __future__ import annotations

import importlib.util
from collections import Counter
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("extraction_main", ROOT / "scripts" / "workflows" / "extraction_main.py")
em = importlib.util.module_from_spec(spec)          # type: ignore[arg-type]
spec.loader.exec_module(em)                         # type: ignore[union-attr]


def _rid(i, lang="vi", model="qwen3_8b", cond="A1"):
    return f"A-{i:04d}|short|{lang}|{cond}|{model}|0#0"


def test_parse_run_id():
    assert em.parse_run_id(_rid(7, "en", "sailor2_8b", "A2")) == {"atom_id": "A-0007", "language": "en",
                                                                 "condition": "A2", "model": "sailor2_8b"}


def test_lots_and_merge_require_every_row_once():
    wl = [{"run_id": _rid(i), "question": "q", "output": "o"} for i in range(85)]
    lots = em.make_lots(wl)
    assert [len(x) for x in lots] == [40, 40, 5] and "atom_id" not in lots[0][0]       # no reference in a lot
    named = {f"extract__{i:03d}": lot for i, lot in enumerate(lots, 1)}
    outs = {k: [{"row": r["row"], "extracted": "5 mg"} for r in v] for k, v in named.items()}
    merged, probs = em.merge_extractions(named, outs)
    assert not probs and len(merged) == 85 and merged[0] == {"run_id": _rid(0), "extracted": "5 mg"}
    outs["extract__002"] = outs["extract__002"][:-1]
    del outs["extract__003"]
    _, probs = em.merge_extractions(named, outs)
    assert len(probs) == 2
    with pytest.raises(SystemExit):
        em.make_lots(wl + wl[:1])


def test_check_sample_stratified_and_deterministic():
    ids = []
    for lang in ("vi", "en"):
        for m, n in (("qwen3_8b", 400), ("sailor2_8b", 150), ("vistral_7b", 3)):
            for c in ("A0", "A1", "A2", "A3"):
                ids += [_rid(i, lang, m, c) for i in range(n // 4 + 1)]
    s = em.check_sample(ids)
    assert len(s) == 500 and len(set(s)) == 500 and set(s) <= set(ids)
    strata = Counter((em.parse_run_id(r)["language"], em.parse_run_id(r)["model"], em.parse_run_id(r)["condition"])
                     for r in s)
    assert len(strata) == 24                                         # every non-empty stratum is represented
    assert em.check_sample(ids) == s and em.check_sample(ids, seed=1) != s
    assert em.check_sample(ids[:120]) == sorted(ids[:120])            # fewer than 500: all of them


def test_kappa():
    assert em.kappa([True, False, True, True], [True, False, True, True]) == 1.0
    assert abs(em.kappa([True, True, False, False], [True, False, True, False])) < 1e-12


def test_dr9_population_filter():
    wl = {_rid(1): {"dr9_population": True}, _rid(2, model="claude_haiku_5_5"): {"dr9_population": False},
          _rid(3): {"dr9_population": False}, _rid(4): {}}
    ext = {k: "x" for k in wl}
    assert em.dr9_ids(ext, wl) == [_rid(1)]                 # missing flag is not in the population
    with pytest.raises(SystemExit):
        em.dr9_ids({**ext, _rid(9): "y"}, wl)
