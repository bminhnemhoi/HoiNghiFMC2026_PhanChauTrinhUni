"""Superseded-value locator (code step) and agent-review attachment (code checks, drift definition)."""
from vnsoc.match import review, superseded as S


def _atom(**kw):
    a = {"atom_id": "A-2760_2023-001", "guideline": "2760/2023", "section": "s", "page": 3,
         "span": "Người lớn: truyền Ringer lactat 5 ml/kg/giờ trong 1 giờ đầu", "disease": "Dengue",
         "condition": "sốc sốt xuất huyết Dengue", "intervention": "tốc độ truyền dịch giờ đầu",
         "population": {"age": "người lớn"}, "slot_type": "dose", "value_kind": "num", "unit": "ml/kg/h",
         "vn": [{"lo": 5, "hi": 5, "unit": "ml/kg/h"}], "foreign": [], "superseded": [], "decoy": []}
    a.update(kw)
    return a


def test_locate_finds_the_passage_page():
    pages = ("Điều 1. Ban hành kèm theo quyết định này.",
             "Sốc SXHD người lớn: truyền Ringer lactat 5 ml/kg/giờ trong 1 giờ đầu, sau đó đánh giá lại.",
             "Trẻ em: truyền 10 ml/kg/giờ.")
    grams = [S.trigrams(t.lower()) for t in pages]
    score, page, passage, shared = S.locate(_atom()["span"], pages, grams)
    assert page == 2 and score >= S.SAME and "5 ml/kg/giờ" in passage and shared > 0


def test_classify_unchanged_changed_absent():
    a = _atom()
    assert S.classify(a, 95.0, "Người lớn: truyền Ringer lactat 5 ml/kg/giờ trong 1 giờ đầu", 5, frozenset()) == "unchanged"
    assert S.classify(a, 80.0, "Người lớn: truyền Ringer lactat 10 ml/kg/giờ trong 1 giờ đầu", 5, frozenset()) == "changed"
    assert S.classify(a, 30.0, "", 0, frozenset()) == "absent"          # no drug anchor, nothing shared
    assert S.classify(a, 30.0, "", 8, frozenset()) == "not_found"       # restructured: agent searches


def test_drift_uses_the_conflict_definition():
    a = _atom()
    assert review.drifted(a, [{"lo": 10, "hi": 10, "unit": "ml/kg/h"}])
    assert not review.drifted(a, [{"lo": 5, "hi": 5, "unit": "ml/kg/h"}])


def test_attach_foreign_and_reject_same_superseded(monkeypatch):
    a = _atom()
    rec = {"record_id": "F-dengue_hfmd-001", "topic": "tốc độ truyền dịch giờ đầu, sốc dengue, người lớn",
           "system": "WHO_global", "source": "WHO 2025 arboviral", "version_date": "2025-07", "url": "https://who.int/x",
           "locator": "Table 4", "fetched_at": "2026-09-27", "page_sha256": "ab" * 32,
           "values": [{"lo": 10, "hi": 20, "unit": "ml/kg/h"}]}
    pairs = [{"atom_id": a["atom_id"], "record_id": rec["record_id"], "decision": "match"},
             {"atom_id": a["atom_id"], "record_id": "F-missing", "decision": "match"},
             {"atom_id": a["atom_id"], "record_id": rec["record_id"], "decision": "no"}]
    monkeypatch.setattr(review, "check_superseded", lambda *x, **k: [])
    sup = [{"atom_id": a["atom_id"], "old_doc": "3705/2019", "decision": "different", "old_page": 7,
            "old_span": "x", "values": [{"lo": 5, "hi": 5, "unit": "ml/kg/h"}]}]      # equal to the current value
    out, rejects, n = review.attach([a], {rec["record_id"]: rec}, pairs, sup)
    m = out[0]
    assert m["foreign"][0]["record_id"] == rec["record_id"] and m["foreign"][0]["verified_by"] == "auto"
    assert m["conflict_status"] == "conflict" and m["superseded"] == []
    assert n["foreign_attached"] == 1 and len(rejects) == 2
    assert any("không phải lệch phiên bản" in r["problem"] for r in rejects)


def test_ocr_fix_only_numeric_contexts():
    assert S.ocr_fix("truyền I0ml/kg/giờ, Omeprazole Img/kg, Sml, 1O mg, O,5 mg") == \
        "truyền 10ml/kg/giờ, Omeprazole 1mg/kg, 5ml, 10 mg, 0,5 mg"
    assert S.ocr_fix("IgM dương tính, Insulin, Olanzapine, Sốc, lOp") == "IgM dương tính, Insulin, Olanzapine, Sốc, lOp"
    assert S.ocr_fix("Ceftriaxon Ig/ngày") == "Ceftriaxon 1g/ngày"                      # a lone 'Ig' dose is 1 g


def test_attach_applies_the_registered_decoy_rule():
    a = _atom(vn=[{"lo": 15, "hi": 15, "unit": "ml/kg/h"}], span="truyền Ringer lactat 15 ml/kg/giờ")
    rec = {"record_id": "F-dengue_hfmd-002", "topic": "tốc độ truyền dịch giờ đầu, sốc dengue, người lớn",
           "system": "WHO_global", "source": "WHO 2025 arboviral", "version_date": "2025-07", "url": "https://who.int/x",
           "locator": "Table 4", "fetched_at": "2026-09-27", "page_sha256": "ab" * 32,
           "values": [{"lo": 10, "hi": 10, "unit": "ml/kg/h"}]}
    out, _, _ = review.attach([a], {rec["record_id"]: rec}, [{"atom_id": a["atom_id"], "record_id": rec["record_id"],
                                                                "decision": "match"}], [])
    m = out[0]
    assert m["conflict_status"] == "conflict" and m["decoy_rule"] == "mirror_arith"
    assert [(d["lo"], d["hi"]) for d in m["decoy"]] == [(20.0, 20.0)]          # 2·15 − 10, registered rule (§6.4)


def test_foreign_batches_skip_reviewed_pairs_and_tag_labels():
    from vnsoc.match.review import foreign_batches

    atoms = {"A-1": {"atom_id": "A-1", "guideline": "2760/2023", "page": 5, "slot_type": "dose", "value_kind": "num",
                     "intervention": "x", "condition": "y", "vn": [{"lo": 1, "hi": 1, "unit": "mg"}]}}
    rec = {"topic": "t", "values": [{"lo": 2, "hi": 2, "unit": "mg"}], "source": "S", "version_date": "2020"}
    records = {"F-1": dict(rec, record_id="F-1"), "F-2": dict(rec, record_id="F-2")}
    cands = [{"atom_id": "A-1", "group": "dengue_hfmd", "candidates": [{"record_id": "F-1"}, {"record_id": "F-2"}]}]
    out = foreign_batches(cands, atoms, records, 60, done={("A-1", "F-1")}, tag="r2")
    assert list(out) == ["foreign__r2_dengue_hfmd__01"]
    body = out["foreign__r2_dengue_hfmd__01"]
    assert "- F-2:" in body and "- F-1:" not in body
    assert foreign_batches(cands, atoms, records, 60, done={("A-1", "F-1"), ("A-1", "F-2")}) == {}


def test_foreign_batches_by_pairs_keep_atoms_whole():
    from vnsoc.match.review import foreign_batches

    rec = {"topic": "t", "values": [{"lo": 2, "hi": 2, "unit": "mg"}], "source": "S", "version_date": "2020"}
    records = {f"F-{i}": dict(rec, record_id=f"F-{i}") for i in range(4)}
    atoms, cands = {}, []
    for j in range(3):
        aid = f"A-{j}"
        atoms[aid] = {"atom_id": aid, "guideline": "2760/2023", "page": 5, "slot_type": "dose", "value_kind": "num",
                      "intervention": "x", "condition": "y", "vn": [{"lo": 1, "hi": 1, "unit": "mg"}]}
        cands.append({"atom_id": aid, "group": "g", "candidates": [{"record_id": f"F-{i}"} for i in range(3)]})
    out = foreign_batches(cands, atoms, records, 99, max_pairs=5, tag="r1")
    assert [b.count("\n- ") + b.startswith("- ") for b in out.values()] == [3, 3, 3]   # 3 pairs/atom, 5 max -> 1 atom each
    out = foreign_batches(cands, atoms, records, 99, max_pairs=6, tag="r1")
    assert list(out) == ["foreign__r1_g__01", "foreign__r1_g__02"]


def test_batched_pairs_reads_existing_batch_files(tmp_path):
    from vnsoc.match.review import batched_pairs

    (tmp_path / "foreign__r2_g__01.md").write_text(
        "### A-1 (2760/2023 tr.5)\nMoH: dose/num · x · y · quần thể: — · giá trị: 1\n- F-1: t · 2 · S (2020; full)\n"
        "- F-2: t · 3 · S (2020; full)\n\n### A-2 (2760/2023 tr.6)\nMoH: …\n- F-1: t · 2 · S (2020; full)\n", encoding="utf-8")
    (tmp_path / "superseded__r2_x__001.jsonl").write_text("{}\n", encoding="utf-8")
    assert batched_pairs(tmp_path) == {("A-1", "F-1"), ("A-1", "F-2"), ("A-2", "F-1")}


def test_amendment_is_the_predecessor_only_when_it_aligns_well():
    from vnsoc.match.superseded import pick_predecessor

    assert pick_predecessor(("1314/2020", 92.0), [("2760/2021", 95.0)]) == "2760/2021"
    assert pick_predecessor(("1314/2020", 40.0), [("2760/2021", 45.0)]) == "1314/2020"      # both weak: nearest
    assert pick_predecessor(("1314/2020", 97.0), [("2760/2021", 90.0)]) == "1314/2020"


def test_superseded_review_against_another_predecessor_is_stale():
    from vnsoc.match.review import attach

    atom = {"atom_id": "A-1", "guideline": "162/2024", "value_kind": "num", "unit": "day", "context": {},
            "vn": [{"lo": 7, "hi": 7, "unit": "day"}], "foreign": [], "superseded": []}
    row = {"atom_id": "A-1", "old_doc": "1314/2020", "decision": "same", "values": []}
    _, _, n = attach([atom], {}, [], [row], expected_old={"A-1": "2760/2021"})
    assert n["superseded_stale"] == 1 and n["superseded_same"] == 0
    _, _, n = attach([atom], {}, [], [row], expected_old={"A-1": "1314/2020"})
    assert n["superseded_same"] == 1


def test_same_cell_recorded_twice_is_attached_once():
    from vnsoc.match.review import attach

    atom = {"atom_id": "A-1", "guideline": "2760/2023", "value_kind": "num", "unit": "ml/kg/h", "context": {},
            "vn": [{"lo": 15, "hi": 15, "unit": "ml/kg/h"}], "foreign": [], "superseded": []}
    rec = {"system": "WHO_global", "source": "WHO 2012 dengue", "version_date": "2012", "url": "u", "locator": "p.1",
           "fetched_at": "2026-09-26", "page_sha256": "x", "values": [{"lo": 5, "hi": 7, "unit": "ml/kg/h", "text": "5–7"}]}
    records = {"F-1": dict(rec, record_id="F-1"), "F-pilot-1": dict(rec, record_id="F-pilot-1", values=[{"lo": 5, "hi": 7, "unit": "ml/kg/h", "text": "5-7 ml/kg/giờ"}])}
    pairs = [{"atom_id": "A-1", "record_id": "F-1", "decision": "match"}, {"atom_id": "A-1", "record_id": "F-pilot-1", "decision": "match"}]
    out, _, n = attach([atom], records, pairs, [])
    assert n["foreign_attached"] == 1 and n["foreign_duplicate"] == 1 and len(out[0]["foreign"]) == 1


def test_batched_superseded_reads_batch_rows(tmp_path):
    from vnsoc.match.review import batched_superseded

    (tmp_path / "superseded__r2_x__001.jsonl").write_text(
        '{"atom_id": "A-1", "old_doc": "1314/2020"}\n{"atom_id": "A-2", "old_doc": "2760/2021"}\n', encoding="utf-8")
    (tmp_path / "foreign__r2_g__01.md").write_text("### A-9 (x)\n- F-1: t\n", encoding="utf-8")
    assert batched_superseded(tmp_path) == {("A-1", "1314/2020"), ("A-2", "2760/2021")}


def test_partial_pair_decision_is_recorded_on_the_attached_value():
    from vnsoc.match.review import attach
    from vnsoc.schemas import ForeignValue

    atom = {"atom_id": "A-1", "guideline": "2760/2023", "value_kind": "num", "unit": "ml/kg/h", "context": {},
            "vn": [{"lo": 15, "hi": 15, "unit": "ml/kg/h"}], "foreign": [], "superseded": []}
    rec = {"record_id": "F-1", "system": "WHO_global", "source": "WHO 2012", "version_date": "2012", "url": "u",
           "locator": "p.1", "fetched_at": "2026-09-26", "page_sha256": "x", "values": [{"lo": 5, "hi": 7, "unit": "ml/kg/h"}]}
    out, _, _ = attach([atom], {"F-1": rec}, [{"atom_id": "A-1", "record_id": "F-1", "decision": "partial"}], [])
    f = out[0]["foreign"][0]
    assert f["population_match"] == "partial"
    ForeignValue.model_validate(f)


def test_suggested_pairs_join_the_candidates(tmp_path):
    from vnsoc.match.review import with_suggestions

    d = tmp_path / "match_suggest"
    d.mkdir()
    (d / "x.jsonl").write_text('{"atom_id": "A-1", "record_id": "F-9", "why": "missed"}\n'
                               '{"atom_id": "A-2", "record_id": "F-8", "why": "missed"}\n'
                               '{"atom_id": "A-404", "record_id": "F-7"}\n', encoding="utf-8")
    atoms = {"A-1": {"guideline": "162/2024"}, "A-2": {"guideline": "162/2024"}}
    cands = [{"atom_id": "A-1", "group": "tb", "candidates": [{"record_id": "F-1"}]}]
    out = {c["atom_id"]: c for c in with_suggestions(cands, d, atoms, {"162/2024": "tb"})}
    assert [x["record_id"] for x in out["A-1"]["candidates"]] == ["F-1", "F-9"]
    assert out["A-2"]["group"] == "tb" and out["A-2"]["candidates"] == [{"record_id": "F-8", "suggested": True}]
    assert "A-404" not in out


def test_invalidate_moves_decisions_to_archive(tmp_path):
    import json as _json

    from vnsoc.match.review import invalidate

    parts = tmp_path / "match_parts"
    parts.mkdir()
    (parts / "b1.jsonl").write_text('{"atom_id": "A-1", "record_id": "F-1", "decision": "match"}\n'
                                    '{"atom_id": "A-2", "record_id": "F-1", "decision": "no"}\n', encoding="utf-8")
    arch = tmp_path / "arch.jsonl"
    assert invalidate({"A-1"}, "population changed", parts, arch, "2026-10-02T06:00") == 1
    left = [_json.loads(x) for x in (parts / "b1.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    assert [r["atom_id"] for r in left] == ["A-2"]
    moved = _json.loads(arch.read_text(encoding="utf-8").splitlines()[0])
    assert moved["atom_id"] == "A-1" and moved["invalidated_from"] == "b1.jsonl" and moved["invalidated_reason"]


def test_targeted_pairs_come_from_record_notes_and_join_the_batches(tmp_path):
    """T2.6b: a record written by a targeted collection names its atoms in `note`; the pair is batched for review
    (flag `targeted`) even if the candidate scorer missed it; unknown atoms and 4-digit look-alikes are ignored."""
    atoms = {"A-5968_2021-p133-344": {"guideline": "5968/2021"}, "A-1840_2025-005": {"guideline": "1840/2025"}}
    records = {"F-hiv_pmtct-500": {"note": "cho A-5968_2021-p133-344, A-5968_2021-p133-344; A-9999_2020-p001-001"},
               "F-x-1": {"note": "A-1840_2025-0051 không phải mã mẩu"}, "F-x-2": {"note": "A-1840_2025-005"}}
    tp = review.targeted_pairs(records, atoms)
    assert tp == [{"atom_id": "A-5968_2021-p133-344", "record_id": "F-hiv_pmtct-500"},
                  {"atom_id": "A-1840_2025-005", "record_id": "F-x-2"}]
    cands = [{"atom_id": "A-1840_2025-005", "group": "acute", "candidates": [{"record_id": "F-x-2"}]}]
    rows = {r["atom_id"]: r for r in review.with_suggestions(cands, tmp_path / "none", atoms, {"5968/2021": "hiv"},
                                                             extra=tp)}
    assert rows["A-5968_2021-p133-344"]["candidates"] == [{"record_id": "F-hiv_pmtct-500", "targeted": True}]
    assert rows["A-5968_2021-p133-344"]["group"] == "hiv"
    assert rows["A-1840_2025-005"]["candidates"] == [{"record_id": "F-x-2"}]      # already a candidate: kept once


def test_not_found_sample_is_registered_size_and_drawn_once(tmp_path):
    """prereg §3.3: only one random sample of 150 not_found atoms is reviewed — a not_found batch run without the
    registered --sample, or after the sample was drawn, is refused (14/10: a run without --sample batched 2,942 atoms)."""
    from vnsoc.match.review import NOT_FOUND_SAMPLE, not_found_guard

    assert not_found_guard("changed", 0, tmp_path) is None
    assert "cần --sample" in not_found_guard("not_found", 0, tmp_path)
    assert "cần --sample" in not_found_guard("not_found", 20, tmp_path)
    assert not_found_guard("not_found", NOT_FOUND_SAMPLE, tmp_path) is None
    (tmp_path / "superseded__nf_162_2024__002.jsonl").write_text("", encoding="utf-8")
    assert "đã rút" in not_found_guard("not_found", NOT_FOUND_SAMPLE, tmp_path)


def test_vetoed_pair_is_never_attached(tmp_path):
    """A pair the AI context check removed (review/adjudication/pair_vetoes.jsonl, D51) is not attached even with a
    'match' decision; a later row with lifted=true restores it."""
    import json

    a = _atom()
    rec = {"record_id": "F-dengue_hfmd-001", "topic": "tốc độ truyền dịch giờ đầu, sốc dengue, người lớn",
           "system": "WHO_global", "source": "WHO 2025 arboviral", "version_date": "2025-07", "url": "https://who.int/x",
           "locator": "Table 4", "fetched_at": "2026-09-27", "page_sha256": "ab" * 32,
           "values": [{"lo": 10, "hi": 20, "unit": "ml/kg/h"}]}
    pairs = [{"atom_id": a["atom_id"], "record_id": rec["record_id"], "decision": "match"}]
    key = (a["atom_id"], rec["record_id"])
    out, _, n = review.attach([a], {rec["record_id"]: rec}, pairs, [], vetoes={key: "khác bước điều trị"})
    assert out[0]["foreign"] == [] and n["foreign_vetoed"] == 1 and out[0]["conflict_status"] == "no_counterpart"
    d = tmp_path / "review" / "adjudication"
    d.mkdir(parents=True)
    rows = [{"atom_id": key[0], "record_id": key[1], "reason": "r1", "source": "R"},
            {"atom_id": "A-x", "record_id": "F-y", "reason": "r2", "source": "A=B"},
            {"atom_id": key[0], "record_id": key[1], "lifted": True, "reason": "sửa lại"}]
    (d / "pair_vetoes.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    assert review.load_vetoes(tmp_path) == {("A-x", "F-y"): "r2"}
