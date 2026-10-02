"""Candidate foreign counterparts: hard filters (kind, convertible unit) and topic scoring."""
from vnsoc.match import candidates as c


def _atom(**kw):
    a = {"atom_id": "A-2760_2023-001", "guideline": "2760/2023", "condition": "sốc sốt xuất huyết Dengue",
         "intervention": "tốc độ truyền dịch tinh thể giờ đầu", "population": {"age": "người lớn"},
         "value_kind": "num", "unit": "ml/kg/h", "vn": [{"lo": 15, "hi": 15, "unit": "ml/kg/h"}]}
    a.update(kw)
    return a


def _rec(rid, topic, values):
    return {"record_id": rid, "topic": topic, "values": values}


def test_filters_and_ranking():
    recs = {"dengue_hfmd": [
        _rec("F-1", "tốc độ truyền dịch tinh thể giờ đầu, sốc dengue, người lớn", [{"lo": 5, "hi": 7, "unit": "ml/kg/h"}]),
        _rec("F-2", "tốc độ truyền dịch, sốc dengue", [{"lo": 20, "hi": 20, "unit": "mg"}]),        # unit not convertible
        _rec("F-3", "liều paracetamol hạ sốt", [{"lo": 10, "hi": 15, "unit": "ml/kg/h"}])]}           # off topic
    out = c.candidates([_atom()], recs, {"2760/2023": "dengue_hfmd"})
    ids = [x["record_id"] for x in out[0]["candidates"]]
    assert ids[0] == "F-1" and "F-2" not in ids
    assert c.candidates([_atom(guideline="9999/2026")], recs, {"2760/2023": "dengue_hfmd"}) == []


def test_drug_records_do_not_need_a_shared_drug():
    a = _atom(value_kind="drugs", unit=None, intervention="thuốc đầu tay sốt rét", vn=[{"key_drugs": ["dihydroartemisinin-piperaquine"]}])
    r = _rec("F-9", "thuốc đầu tay sốt rét", [{"key_drugs": ["artemether-lumefantrine"]}])
    assert c.compatible(a, r) and c.score(a, r) > 0.5


def test_different_named_drugs_are_not_counterparts():
    a = _atom(intervention="liều N-acetylcystein duy trì", unit="mg/kg", vn=[{"lo": 50, "hi": 50, "unit": "mg/kg"}])
    assert not c.compatible(a, _rec("F-1", "Liều paracetamol mỗi lần – trẻ em", [{"lo": 10, "hi": 15, "unit": "mg/kg"}]))
    assert c.compatible(a, _rec("F-2", "Liều acetylcysteine duy trì – suy gan", [{"lo": 50, "hi": 50, "unit": "mg/kg"}]))
    assert c.compatible(a, _rec("F-3", "Liều duy trì – suy gan cấp", [{"lo": 50, "hi": 50, "unit": "mg/kg"}]))   # record names no drug


def test_floor_drops_only_pairs_weak_on_both_measures():
    recs = {"dengue_hfmd": [
        _rec("F-1", "tốc độ truyền dịch tinh thể giờ đầu, sốc dengue, người lớn", [{"lo": 5, "hi": 7, "unit": "ml/kg/h"}]),
        _rec("F-4", "bolus ban đầu, trẻ em tụt huyết áp nặng, theo dõi lâm sàng", [{"lo": 10, "hi": 10, "unit": "ml/kg/h"}]),
        _rec("F-5", "kháng sinh dự phòng, theo dõi chức năng thận, sốc", [{"lo": 20, "hi": 20, "unit": "ml/kg/h"}])]}
    cosines = {"F-1": 0.30, "F-4": 0.75, "F-5": 0.20}
    plain = c.candidates([_atom()], recs, {"2760/2023": "dengue_hfmd"}, min_score=0.0)
    floored = c.candidates([_atom()], recs, {"2760/2023": "dengue_hfmd"}, min_score=0.0,
                           cos=lambda a, r: cosines[r["record_id"]])
    sc = {x["record_id"]: x["score"] for x in plain[0]["candidates"]}
    assert sc["F-1"] >= c.FLOOR_SCORE and sc["F-4"] < c.FLOOR_SCORE and sc["F-5"] < c.FLOOR_SCORE
    kept = {x["record_id"]: x["cos"] for x in floored[0]["candidates"]}
    assert kept == {"F-1": 0.30, "F-4": 0.75}           # strong words OR strong meaning; F-5 weak on both
    assert {x["record_id"] for x in floored[0]["candidates"]} <= {x["record_id"] for x in plain[0]["candidates"]}


def test_union_adds_records_strong_in_meaning_but_low_in_word_rank():
    recs = {"dengue_hfmd": [_rec(f"F-{i}", "tốc độ truyền dịch tinh thể giờ đầu, sốc dengue, người lớn",
                                 [{"lo": 5, "hi": 7, "unit": "ml/kg/h"}]) for i in range(3)]
            + [_rec("F-9", "dịch truyền chống sốc ban đầu ở người lớn bị dengue", [{"lo": 10, "hi": 10, "unit": "ml/kg/h"}])]}
    cosines = {"F-0": 0.70, "F-1": 0.70, "F-2": 0.70, "F-9": 0.95}
    out = c.candidates([_atom()], recs, {"2760/2023": "dengue_hfmd"}, k=2, min_score=0.0, k_cos=1,
                       cos=lambda a, r: cosines[r["record_id"]])
    ids = [x["record_id"] for x in out[0]["candidates"]]
    assert ids[:2] != ["F-9"] and "F-9" in ids and len(ids) == 3      # 2 by words + the best by meaning


def test_atoms_of_another_disease_also_draw_from_that_group():
    kw = {"hepatitis": ["viêm gan"], "tb": ["lao"]}
    hbv = _atom(guideline="2388/2024", disease="Viêm gan virus B ở bệnh nhân bệnh thận mạn",
                intervention="liều tenofovir", condition="viêm gan B", unit="mg", vn=[{"lo": 300, "hi": 300, "unit": "mg"}])
    assert c.groups_for(hbv, {"2388/2024": "ckd"}, kw) == ["ckd", "hepatitis"]
    assert c.groups_for(dict(hbv, disease="Bệnh nhân cao tuổi (lão khoa)", condition="người cao tuổi"),
                        {"2388/2024": "ckd"}, kw) == ["ckd"]  # 'lão' is not 'lao'
    recs = {"ckd": [_rec("F-c1", "liều tenofovir ở bệnh thận mạn", [{"lo": 300, "hi": 300, "unit": "mg"}])],
            "hepatitis": [_rec("F-h1", "liều tenofovir viêm gan B", [{"lo": 300, "hi": 300, "unit": "mg"}])]}
    out = c.candidates([hbv], recs, {"2388/2024": "ckd"}, min_score=0.0, keywords=kw)
    assert out[0]["group"] == "ckd"
    assert [(x["record_id"], x.get("group")) for x in out[0]["candidates"]] == [("F-c1", None), ("F-h1", "hepatitis")]
    assert [x["record_id"] for x in c.candidates([hbv], recs, {"2388/2024": "ckd"}, min_score=0.0)[0]["candidates"]] == ["F-c1"]


def test_calendar_units_are_compatible():
    """D39: a duration in months pairs with a record in weeks or days (interval conversion); never with hours."""
    a = _atom(intervention="thời gian điều trị", unit="month", vn=[{"lo": 6, "hi": 6, "unit": "month"}])
    assert c.compatible(a, _rec("F-1", "thời gian điều trị", [{"lo": 24, "hi": 24, "unit": "week"}]))
    assert c.compatible(a, _rec("F-2", "thời gian điều trị", [{"lo": 180, "hi": 180, "unit": "day"}]))
    assert not c.compatible(a, _rec("F-3", "thời gian điều trị", [{"lo": 72, "hi": 72, "unit": "h"}]))


def test_condition_keywords_add_secondary_groups():
    """D35b: the condition names a pathogen or comorbidity the disease field does not (melioidosis pneumonia, TB in
    people with HIV); the disease's own keyword groups come first."""
    kw = {"malaria_whitmore": ["sốt rét", "melioidosis", "pseudomallei"], "hiv_pmtct": ["hiv"], "tb": ["lao"]}
    groups = {"2147/2026": "resp_infection", "162/2024": "tb", "5642/2015": "acute_infect_tox"}
    a = {"guideline": "2147/2026", "disease": "Viêm phổi mắc phải cộng đồng ở người lớn",
         "condition": "Điều trị viêm phổi do Burkholderia pseudomallei (melioidosis)"}
    assert c.groups_for(a, groups, kw) == ["resp_infection", "malaria_whitmore"]
    assert c.groups_for(a, groups, kw, fields=("disease",)) == ["resp_infection"]
    b = {"guideline": "162/2024", "disease": "Lao", "condition": "Lao kháng H nhạy R ở người nhiễm HIV"}
    assert c.groups_for(b, groups, kw) == ["tb", "hiv_pmtct"]
    s = {"guideline": "5642/2015", "disease": "Nhiễm khuẩn huyết", "condition": "Nhiễm khuẩn huyết do Burkholderia pseudomallei"}
    assert c.groups_for(s, groups, kw) == ["acute_infect_tox", "malaria_whitmore"]


def test_unconvertible_derived_items_do_not_block_a_record():
    a = _atom(intervention="liều", unit="mg/kg", vn=[{"lo": 10, "hi": 10, "unit": "mg/kg"}])
    rec = _rec("F-1", "liều", [{"lo": 10, "hi": 10, "unit": "mg/kg"}, {"lo": 350, "hi": 350, "unit": "mg/m2", "derived": True}])
    assert c.compatible(a, rec)
    assert not c.compatible(a, _rec("F-2", "liều", [{"lo": 350, "hi": 350, "unit": "mg/m2", "derived": True}]))
    assert not c.compatible(a, _rec("F-3", "liều", [{"lo": 350, "hi": 350, "unit": "mg/m2"}]))
