"""RQ3 comparators (prereg §5.1.7): conformal risk control, single-group Learn-then-Test, specialty groups."""
import json
import sys
from pathlib import Path

import numpy as np
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "analysis"))

from vnsoc.analysis import rq3_comparators as rc  # noqa: E402


def arrays(seed=0, n=900, risk=0.2):
    g = np.random.default_rng(seed)
    s = g.random(n)
    docs = np.array([f"g{i % 10}" for i in range(n)])
    return {"s": s, "e": (g.random(n) < 2 * risk * (1 - s)).astype(int),
            "g": np.where(g.random(n) < 0.3, "agree", "disagree").astype(object),
            "atoms": np.array([f"a{i}" for i in range(n)], dtype=object), "guideline": docs,
            "sp": g.choice(["ref", "cal", "test"], n, p=[0.2, 0.4, 0.4]).astype(object), "n_self_abstain": 0}


GROUPS = {"x": [f"g{i}" for i in range(5)], "y": [f"g{i}" for i in range(5, 10)]}


def test_crc_threshold_is_the_smallest_admissible_one():
    s, e = np.array([0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0] * 4), np.array([1, 1, 0, 0, 0, 0, 0, 0, 0, 0] * 4)
    lam = rc.crc_threshold(s, e, 0.15)                      # 8 errors: (8+1)/41 > 0.15; dropping s=0.1 leaves 4
    assert lam == pytest.approx(0.2) and (4 + 1) / 41 <= 0.15
    assert rc.crc_threshold(s, np.zeros(40, int), 0.15) == -np.inf
    assert rc.crc_threshold(np.array([0.5]), np.array([0]), 0.1) == np.inf       # 1/(1+1) > 0.1: nothing is admissible


def test_crc_controls_the_joint_loss_on_average():
    loss = []
    for i in range(60):
        x = arrays(i)
        c, t = x["sp"] == "cal", x["sp"] == "test"
        ans = x["s"] >= rc.crc_threshold(x["s"][c], x["e"][c])
        loss.append((x["e"] * ans)[t].mean())
    assert np.mean(loss) <= rc.CRC_LEVEL + 0.01


def test_policies_and_outcomes():
    x = arrays()
    r = rc.comparators(x, GROUPS)
    test = x["sp"] == "test"
    assert r["1_no_abstention"]["coverage"] == 1 and r["1_no_abstention"]["risk"] == pytest.approx(x["e"][test].mean())
    two = r["2_agreement_only"]
    assert two["coverage"] == pytest.approx((x["g"][test] == "agree").mean())
    assert two["coverage_disagree"] == 0 and np.isnan(two["risk_disagree"])
    for p in r.values():
        if p["answered"]:
            assert p["joint_loss"] == pytest.approx(p["risk"] * p["coverage"])
    assert r["5_specialty_groups"]["G"] == 2 and set(r["5_specialty_groups"]["groups"]) == {"x", "y"}


def test_rerandomisation_counts_are_rates():
    r = rc.rerandomised(arrays(), GROUPS, n=20)
    assert r["n"] == 20
    assert all(0 <= r[k] <= 1 for k in r if k != "n")
    assert r["ltt1_violation_rate"] <= r["ltt1_certified_rate"]


def test_specialty_map_is_a_partition_of_the_corpus_and_marked_post_hoc():
    cfg = yaml.safe_load((ROOT / "configs/rq3_specialty.yaml").read_text(encoding="utf-8"))
    assert cfg["assigned_before_outputs"] is False and set(cfg["labels"]) == set(cfg["groups"])
    docs = [d for v in cfg["groups"].values() for d in v]
    man = [json.loads(x) for x in (ROOT / "data/frozen/manifest_v1.jsonl").read_text(encoding="utf-8").splitlines()]
    assert len(docs) == len(set(docs)) and set(docs) == {m["doc_key"] for m in man if m["in_corpus"]}
    with pytest.raises(ValueError, match="without a specialty"):
        rc.specialty_of(["none"], cfg["groups"])
    with pytest.raises(ValueError, match="two specialty"):
        rc.specialty_of(["a"], {"p": ["a"], "q": ["a"]})


def test_table_has_one_row_per_policy():
    import rq3_comparators as script

    x = {"policies": rc.comparators(arrays(), GROUPS)}
    t = script.table({m: {lg: x for lg in script.LANG} for m in script.NAMES}).splitlines()
    assert len(t) == 2 + 3 * 2 * 5 and "nan" not in "\n".join(t)
