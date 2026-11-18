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


def test_forecast_raw_point_bootstrap_and_sample_factor(tmp_path):
    import json

    from vnsoc.run.forecast import forecast_raw, raw_seconds

    f = tmp_path / "m.jsonl"
    rows = [{"request_id": "A-1|short|vi|A1|m|0", "seconds": 100.0},           # model load: dropped
            {"request_id": "A-1|short|vi|A1|m|0", "seconds": 2.0},
            {"request_id": "A-2|short|vi|A2|m|0", "seconds": 4.0},
            {"request_id": "A-2|short|vi|A2|m|1", "seconds": 6.0},
            {"request_id": "A-3|short|vi|A3|m|0", "seconds": 1.0},
            {"request_id": "A-4|mcq|vi|o0|A1|m|0", "seconds": 3.0, "error": "x"}]   # errors dropped
    f.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    secs = raw_seconds(f)
    assert secs == {"A1|short|0": [2.0], "A2|short|0": [4.0], "A2|short|1": [6.0], "A3|short|0": [1.0]}
    secs["A1|mcq|0"] = [3.0]
    pl = {"m|A0|vi|short": 360, "m|A1|vi|short": 360, "m|A2|vi|short": 360, "m|A2|vi|short_sampled": 1800,
          "m|A3|vi|short": 360, "m|A1|vi|mcq": 360}
    fc = forecast_raw({k: v for k, v in pl.items()}, {"m": secs}, usd_per_gpu_hour=1.0, overhead=1.0, n_boot=50)
    # hours = (360*2 + 360*2 + 360*4 + 1800*6 + 360*1 + 360*3) / 3600 = 4.2
    assert fc["gpu_h_mean"] == 4.2 and fc["usd_mean"] == 4.2 and fc["gpu_h_p90"] == 4.2   # one value per cell
    half = forecast_raw(pl, {"m": secs}, 1.0, 1.0, sample_factor=0.5, n_boot=10)
    assert half["gpu_h_mean"] == round(4.2 - 1800 * 3 / 3600, 1)


def test_forecast_raw_resamples_once_per_cell_and_per_model_factor():
    from vnsoc.run.forecast import forecast_raw

    # A0 and A1 short answers are both served by the A1 cell: one bootstrap draw per cell and replicate, so the total
    # can only take the values (n_A0 + n_A1) * mean(draw) — three possible means for two observations [1, 3].
    secs = {"m": {"A1|short|0": [1.0, 3.0]}}
    pl = {"m|A0|vi|short": 1800, "m|A1|vi|short": 1800}
    fc = forecast_raw(pl, secs, usd_per_gpu_hour=1.0, overhead=1.0, n_boot=200)
    assert fc["gpu_h_mean"] == 2.0 and fc["gpu_h_p90"] in (2.0, 3.0)
    secs2 = {"a": {"A2|short|1": [2.0]}, "b": {"A2|short|1": [2.0]}}
    pl2 = {"a|A2|vi|short_sampled": 3600, "b|A2|vi|short_sampled": 3600}
    fc2 = forecast_raw(pl2, secs2, 1.0, 1.0, sample_factor={"a": 0.5, "b": 1.0}, n_boot=5)
    assert fc2["gpu_h_by_model"] == {"a": 1.0, "b": 2.0}
