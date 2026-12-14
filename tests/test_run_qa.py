import csv

from vnsoc.run.qa import api_costs, modal_costs, qa_rows, versions

BASE = dict(model="m1", condition="A1", language="vi", format="short", sample_idx=0, model_version="w1",
            engine="ollama x", backend="ollama", date="2026-12-08", error=None, finish_reason="stop",
            raw_output="ĐÁP ÁN: 15 ml/kg")


def test_qa_rows_counts_and_flags():
    recs = [
        dict(BASE),
        dict(BASE, raw_output="Theo hướng dẫn thì 15 ml/kg", finish_reason="length"),   # no answer line, cut
        dict(BASE, error="timeout", raw_output=""),                                     # error row: not flagged
        dict(BASE, condition="A2", sample_idx=2),                                       # sampled replica
        dict(BASE, format="mcq", raw_output="B"),                                       # mcq: no answer-line test
    ]
    plan = {"m1|A1|vi|short": 4, "m1|A2|vi|short_sampled": 1, "m1|A1|vi|mcq": 1, "m1|A1|en|short": 2}
    rows = {(r["condition"], r["language"], r["format"]): r for r in qa_rows(recs, plan)}
    a1 = rows[("A1", "vi", "short")]
    assert (a1["planned"], a1["received"], a1["errors"], a1["no_answer_line"], a1["truncated"]) == (4, 3, 1, 1, 1)
    assert a1["received_pct"] == 75.0 and a1["no_answer_line_pct"] == 50.0
    assert rows[("A2", "vi", "short_sampled")]["received"] == 1
    assert rows[("A1", "vi", "mcq")]["no_answer_line"] == 0
    missing = rows[("A1", "en", "short")]
    assert missing["received"] == 0 and missing["error_pct"] is None


def test_versions_merges_config():
    recs = [dict(BASE), dict(BASE, date="2026-12-09", model_version="w2")]
    v = versions(recs, {"m1": dict(quantization="Q4", cutoff_used="2025-01-01", unrelated="x")})["m1"]
    assert v["model_version"] == ["w1", "w2"] and (v["first_run"], v["last_run"]) == ("2026-12-08", "2026-12-09")
    assert v["quantization"] == "Q4" and "unrelated" not in v


def test_ledgers(tmp_path):
    m = tmp_path / "modal.csv"
    with m.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["time", "job", "model_key", "chunk", "n_requests", "wall_s", "est_usd", "cum_usd", "note"])
        w.writerow(["t", "T5.2-m1", "m1", "0", "10", "3600", "1.5", "1.5", ""])
        w.writerow(["t", "T5.2-PC-m1", "m1", "0", "10", "1800", "0.5", "2.0", ""])
        w.writerow(["t", "R2.2-modal", "m1", "0", "10", "999", "9", "11", ""])          # not a main job
    assert modal_costs(m) == {"m1": dict(gpu_wall_hours=1.5, modal_usd=2.0, chunks=2)}
    b = tmp_path / "budget.csv"
    b.write_text("timestamp,provider,model,job_id,task,kind,est_usd,actual_usd,note\n"
                 "t,a,x,claude_haiku_5_5-ab,T,reserve,0.1,,\n"
                 "t,,,claude_haiku_5_5-ab,,settle,,0.02,\n"
                 "t,,,claude_haiku_5_5-cd,,settle,,0.03,\n", encoding="utf-8")
    assert api_costs(b) == {"claude_haiku_5_5": 0.05}
