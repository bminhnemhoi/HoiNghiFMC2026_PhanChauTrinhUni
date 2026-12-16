"""T5.4: the sample of the 8-bit check and its paired comparison."""
import pandas as pd
import pytest

from vnsoc.analysis import quant_check as qc


def _index(n=40):
    return [{"request_id": f"a{i}|short|{g}|{c}|qwen3_8b|0", "model_key": "qwen3_8b", "format": "short",
             "sample_idx": 0, "atom_id": f"a{i}", "condition": c, "language": g}
            for i in range(n) for g in ("vi", "en") for c in ("A0", "A1", "A3")]


def test_sample_is_balanced_fixed_and_excludes():
    kw = dict(model_key="qwen3_8b", conditions=["A1", "A3"], per_condition=20, seed=1)
    ids = qc.sample(_index(), {"a0", "a1"}, **kw)
    assert ids == qc.sample(list(reversed(_index())), {"a0", "a1"}, **kw)
    assert len(set(ids)) == 40 and not any(x.startswith(("a0|", "a1|")) for x in ids)
    assert [x.split("|")[2] for x in ids[:4]] == ["vi", "en", "vi", "en"]
    assert [sum(f"|{c}|" in x for x in ids) for c in ("A0", "A1", "A3")] == [0, 20, 20]
    with pytest.raises(ValueError):
        qc.sample(_index(5), set(), **kw)


def test_compare_pairs_by_question_and_drops_missing():
    a = pd.DataFrame({"run_id": [f"q{i}" for i in range(60)], "label": [4.0] * 30 + [1.0] * 29 + [None],
                      "conflict": [True] * 50 + [False] * 10, "conflict_family": [f"f{i % 30}" if i < 50 else None for i in range(60)],
                      "guideline": [f"g{i % 4}" for i in range(60)]})
    b = a.assign(label=[1.0] * 10 + [4.0] * 20 + [1.0] * 30).sample(frac=1, random_state=0)
    r = qc.compare(a, b, n_boot=200)
    assert (r["n"], r["n_lost"], r["n_conflict"]) == (59, 1, 50)
    assert r["agree"]["estimate"] == pytest.approx(49 / 59)
    assert (r["agree"]["n"], r["n_same"]) == (59, 49)          # atoms without a conflict family are kept
    assert r["diff"]["estimate"] == pytest.approx(10 / 50)
    assert r["diff"]["lo"] <= 0.2 <= r["diff"]["hi"]
