from vnsoc.run.forecast import a4_subset, hours, plan


def _qs():
    out = []
    for i in range(4):
        a = f"A-{i}"
        for lg in ("vi", "en"):
            out.append({"atom_id": a, "language": lg, "format": "short", "oracle_passage_id": None if i == 0 else "p"})
            out.append({"atom_id": a, "language": lg, "format": "mcq"})
            out.append({"atom_id": a, "language": lg, "format": "vignette"})
    return out


def test_plan_counts_conditions_samples_a4_and_vignettes():
    p = plan(_qs(), {"A-1"}, models=("qwen3_8b", "sailor2_8b"))
    assert p["qwen3_8b|A3|vi|short"] == 3 and p["qwen3_8b|A0|vi|short"] == 4
    assert p["qwen3_8b|A2|vi|short_sampled"] == 20 and p["qwen3_8b|A1|en|mcq"] == 4
    assert p["qwen3_8b|A4|vi|short"] == 1 and "sailor2_8b|A4|vi|short" not in p
    assert "qwen3_8b|A6|vi|vignette" in p
    assert "qwen3_8b|A6|vi|vignette" not in plan(_qs(), set(), models=("qwen3_8b",), vignettes=False)


def test_hours_and_a4_subset():
    sec = {"qwen3_8b": {"A1": {"sec_mean": 3600.0}, "A2": {"sec_mean": 3600.0}, "A3": {"sec_mean": 3600.0}}}
    h = hours({"qwen3_8b|A1|vi|short": 2, "qwen3_8b|A4|vi|short": 1}, sec, 7200.0)
    assert h["total_h"] == 4.0 and h["without_A6_A4_h"] == 2.0
    atoms = {f"A-{i}": {"conflict_status": "conflict"} for i in range(4)}
    assert a4_subset(_qs(), atoms, {"A-0"}, n=2) == a4_subset(_qs(), atoms, {"A-0"}, n=2)
    assert "A-0" not in a4_subset(_qs(), atoms, {"A-0"}, n=3)
