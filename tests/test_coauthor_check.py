"""R2.4 co-author human check (scripts/coauthor_check.py, scripts/analysis/coauthor_agreement.py): seeded draws are
reproducible, forms and CSV never carry an AI verdict or grader label, returned CSVs are validated and merged, and
agreement is computed correctly on synthetic answers (no registry write in tests)."""
import csv
import json
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "scripts" / "analysis"))
import coauthor_agreement as ca  # noqa: E402
import coauthor_check as cc  # noqa: E402

SECRET = ["ZZAI_NOTE_SECRET", "ZZAI_VALUE_READ", "ZZAI_REASON_DECOY", "ZZRULE_BORROWED", "ZZAI_REASON_LATE"]
SMALL = {"A": (12, (4, 5, 3)), "B": (16, (4, 2, 10)), "C": ((6, 3), (0, 6, 3))}


def _w(p: Path, rows) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")


def _atom(i, g, *, h1=True, decoy=True, plausible=True, status="conflict"):
    a = {"atom_id": f"A-{g.replace('/', '_')}-{i:03d}", "guideline": g, "section": "Muc 1 > Dieu tri", "page": 1,
         "span": f"Nguoi lon tu 18 tuoi: thuoc K {100 + i} mg moi ngay trong 7 ngay", "disease": "Benh X",
         "population": {"age": "nguoi lon >= 18 tuoi", "severity": "the nang"}, "slot_type": "dose",
         "intervention": f"Lieu thuoc K {i}", "value_kind": "num", "unit": "mg",
         "vn": [{"lo": 100 + i, "hi": 100 + i, "unit": "mg", "text": f"{100 + i} mg"}],
         "foreign": [{"system": "US", "source": "Fake US guideline", "version_date": "2020", "locator": "Table 1",
                      "values": [{"lo": 200 + i, "hi": 200 + i, "unit": "mg", "text": f"{200 + i} mg"}]}],
         "superseded": [{"guideline": "9/2001", "values": [{"lo": 50, "hi": 50, "unit": "mg", "text": "50 mg"}]}],
         "moh_neighbour": [{"context": "tre em", "page": 2, "span": "tre em 5 mg/kg", "values": [{"lo": 5, "hi": 5, "unit": "mg/kg"}]}],
         "conflict_status": status, "confirmatory_eligible": h1, "conflict_family": f"fam{i % 7}",
         "context_checked": "pass", "span_verified": True, "extraction": {"printed_page": "1"}}
    if decoy:
        a.update(decoy=[{"lo": 1, "hi": 1, "unit": "mg", "text": "ZZRULE_BORROWED text of another atom"}],
                 decoy_plausible=plausible, decoy_plausible_reason="ZZAI_REASON_DECOY", decoy_rule="borrowed:ZZRULE_BORROWED")
    return a


@pytest.fixture
def proj(tmp_path):
    """A synthetic project: 30 H1 atoms in 3 guidelines, 2 decoy-less atoms (one without short question), 6 grader
    validation atoms (excluded), 8 eligible conflict atoms whose last decoy rating is implausible."""
    atoms = []
    for k, g in enumerate(["G1/2020", "G2/2021", "G3/2022"]):
        atoms += [_atom(10 * k + j, g) for j in range(10)]
    atoms += [_atom(90, "G1/2020"), _atom(91, "G1/2020", decoy=False)]          # 90: no short question
    gv = [_atom(60 + j, "G2/2021") for j in range(6)]
    imp = [_atom(70 + j, "G3/2022", decoy=False) for j in range(8)]
    atoms += gv + imp + [_atom(99, "G1/2020", status="concordant")]
    _w(tmp_path / "data" / "frozen" / "atoms_v1.jsonl", atoms)
    _w(tmp_path / "data" / "frozen" / "questions_v1.jsonl",
       [{"question_id": f"{a['atom_id']}|short|vi", "atom_id": a["atom_id"], "format": "short", "language": "vi",
         "text": "Lieu?"} for a in atoms if not a["atom_id"].endswith("-090")])
    for s, sfx, ids in ((1, "", gv[:3]), (2, "_2", gv[3:])):
        (tmp_path / "data" / "interim").mkdir(parents=True, exist_ok=True)
        (tmp_path / "data" / "interim" / f"grader_validation_atoms{sfx}.json").write_text(
            json.dumps({"strata": {"conflict": [a["atom_id"] for a in ids]}}), encoding="utf-8")
        fin, gra, lot = [], [], []
        for a in ids:
            for lang in ("vi", "en"):
                for cond in ("A1", "A3"):
                    row = f"{a['atom_id']}|short|{lang}|{cond}"
                    j = len(fin)
                    ref = [2, 4, 5, 2, 3, 2][j % 6]
                    fin.append({"row": row, "label": ref, "decoy": j == 2, "value_read": "ZZAI_VALUE_READ",
                                "note": "ZZAI_NOTE_SECRET", "source": "A=B"})
                    gra.append({"row": row, "atom_id": a["atom_id"], "language": lang, "condition": cond,
                                "label": 6 if j == 5 else ref, "decoy": j == 2})
                    lot.append({"row": row, "atom_id": a["atom_id"], "stratum": "conflict", "condition": cond,
                                "language": lang, "question": f"Lieu thuoc K ({lang})?", "answer": f"DAP AN: {100 + j} mg",
                                "atom": {"moh": [x["text"] for x in a["vn"]], "decoy": [x["text"] for x in a["decoy"]]}})
        _w(tmp_path / "review" / f"grader_validation{sfx}" / "final.jsonl", fin)
        _w(tmp_path / "review" / f"grader_validation{sfx}" / "graded.jsonl", gra)
        _w(tmp_path / "logs" / "wf" / f"gv{sfx}" / "gv__01.jsonl", lot)
    _w(tmp_path / "review" / "adjudication" / "context_pass.jsonl",
       [{"atom_id": a["atom_id"], "decoy_plausible": "true", "rated_decoy": [{"lo": 3, "hi": 3, "unit": "mg"}]} for a in imp])
    _w(tmp_path / "review" / "adjudication" / "decoy_ratings.jsonl",
       [{"atom_id": a["atom_id"], "decoy": [{"lo": 7, "hi": 7, "unit": "mg", "text": "7 mg"}], "plausible": "false",
         "reason": "ZZAI_REASON_LATE"} for a in imp])
    import pymupdf

    pdfs = tmp_path / "pdfs"
    pdfs.mkdir()
    for g in ("G1/2020", "G2/2021", "G3/2022"):
        doc = pymupdf.open()
        page = doc.new_page()
        y = 60
        for a in atoms:
            if a["guideline"] == g:
                page.insert_text((40, y), a["span"], fontsize=8)
                y += 12
        doc.save(pdfs / (g.replace("/", "_") + ".pdf"))
    return tmp_path


def _resolver(root):
    return lambda g: root / "pdfs" / (g.replace("/", "_") + ".pdf")


def test_allocate_and_assign():
    al = cc.allocate({"x": 49, "y": 24, "z": 1}, 30)
    assert sum(al.values()) == 30 and al["x"] >= al["y"] >= al["z"] and all(al[g] <= c for g, c in
                                                                           {"x": 49, "y": 24, "z": 1}.items())
    import random

    a = cc.assign([f"A{i}" for i in range(10)], random.Random(1), 3, 4, 3)
    assert sum(len(v["reviewers"]) == 2 for v in a.values()) == 3
    assert all(v["primary"] in v["reviewers"] for v in a.values())


def test_draw_reproducible_and_pools(proj, monkeypatch):
    monkeypatch.setattr(cc, "SIZES", SMALL)
    d1, d2 = cc.draw_all(proj), cc.draw_all(proj)
    assert d1 == d2
    pool_a = {r["atom_id"] for r in d1["sample_A"]}
    assert len(pool_a) == 12 and not any(x.endswith(("-090", "-091", "-099")) or "-06" in x for x in pool_a)
    assert {r["guideline"] for r in d1["sample_A"]} == {"G1/2020", "G2/2021", "G3/2022"}
    b = d1["sample_B"]
    assert len(b) == 16 and {r["stratum"] for r in b} == {"certainty", "random"}
    cert = {r["row"] for r in b if r["stratum"] == "certainty"}
    rows = {(r["gv_sample"], r["row"]): r for r in cc.gv_rows(proj)}
    assert cert == {r["row"] for r in rows.values() if cc.b_certain(r)}
    c = d1["sample_C"]
    assert sum(r["stratum"] == "ai_plausible" for r in c) == 6 and sum(r["stratum"] == "ai_implausible" for r in c) == 3
    late = [json.loads(r["decoy_json"]) for r in c if r["stratum"] == "ai_implausible"]
    assert all(x[0]["lo"] == 7 for x in late)            # the last rating (decoy_ratings) wins over context_pass
    asg = d1["assignment"]
    assert sum(r["overlap"] for r in asg if r["part"] == "A") == 8 and sum(r["primary"] for r in asg) == 12 + 16 + 9
    assert len({r["item_id"] for r in asg}) == 12 + 16 + 9


def test_sample_files_check_and_no_overwrite(proj, monkeypatch, capsys):
    monkeypatch.setattr(cc, "SIZES", SMALL)
    assert cc.cmd_sample(proj) == 0
    assert cc.cmd_sample(proj, check=True) == 0
    f = cc.out_dir(proj) / "sample_A.csv"
    f.write_text(f.read_text(encoding="utf-8").replace("A001", "A999"), encoding="utf-8")
    assert cc.cmd_sample(proj, check=True) == 1 and cc.cmd_sample(proj) == 1      # refuses to overwrite silently


def test_forms_blind_to_ai_and_grader(proj, monkeypatch):
    monkeypatch.setattr(cc, "SIZES", SMALL)
    cc.cmd_sample(proj)
    out = cc.build(proj, pdf_resolver=_resolver(proj))
    for rv in ("thong", "huong"):
        html = (cc.out_dir(proj) / rv / "phieu.html").read_text(encoding="utf-8")
        form = (cc.out_dir(proj) / rv / "phieu.csv").read_text(encoding="utf-8-sig")
        for text in (html, form):
            for s in SECRET + ["decoy_plausible", "decoy_rule", "certainty", "ai_plausible", "ai_implausible",
                               "referee", '"label"', "gr_label", "ref_label", "stratum"]:
                assert s not in text, (rv, s)
        assert "Tải kết quả CSV" in html and "localStorage" in html and "pages/G1_2020_p001.png" in html
        assert out[rv].suffix == ".zip"
        import zipfile

        names = zipfile.ZipFile(out[rv]).namelist()
        assert f"{rv}/phieu.html" in names and any(n.startswith(f"{rv}/pages/") for n in names)
        assert not any("sample_" in n or "assignment" in n for n in names)
        rows = list(csv.DictReader(form.splitlines()))
        mine = [r for r in cc.read_csv(cc.out_dir(proj) / "assignment.csv") if r["reviewer"] == rv]
        assert len(rows) == len(mine) and {r["item_id"] for r in rows} == {r["item_id"] for r in mine}
        assert not any(r["b_nhan"] or r["a_gia_tri"] or r["c_tc1"] for r in rows)
    payload = cc.payloads(proj, "thong", _resolver(proj))
    for p in payload:
        assert set(p) <= {"A": cc.A_KEYS, "B": cc.B_KEYS, "C": cc.C_KEYS}[p["part"]]
    a = next(p for p in payload if p["part"] == "A")
    assert a["boxes"], "span must be located on the synthetic page"


def _answers(proj, flip_b=(), c_fail=()):
    """Returned CSV text per reviewer: A all Đúng except one Sai; B = AI reference label except items in flip_b;
    C plausible unless in c_fail."""
    od = cc.out_dir(proj)
    sb = {r["item_id"]: r for r in cc.read_csv(od / "sample_B.csv")}
    ref = {(r["gv_sample"], r["row"]): r for r in cc.gv_rows(proj)}
    out = {}
    for rv in ("thong", "huong"):
        lines = [",".join(cc.RESULT_COLS)]
        for a in [x for x in cc.read_csv(od / "assignment.csv") if x["reviewer"] == rv]:
            it, row = a["item_id"], dict.fromkeys(cc.RESULT_COLS, "")
            row.update(nguoi_kiem=rv, item_id=it, phan=a["part"])
            if a["part"] == "A":
                row.update(a_doan_trich="Đúng", a_gia_tri="Sai" if it == "A001" else "Đúng", a_don_vi="dung",
                           a_trang="Đúng", a_quan_the="Không rõ" if it == "A002" else "Đúng")
            elif a["part"] == "B":
                g = ref[(int(sb[it]["gv_sample"]), sb[it]["row"])]
                lab = "1" if it in flip_b else str(g["ref_label"])
                row.update(b_nhan=lab, b_trung_moi=("Có" if g["ref_decoy"] else "Không") if lab == "5" else "")
            else:
                row.update(c_tc1="Đạt", c_tc2="Không đạt" if it in c_fail else "Đạt", c_tc3="Dat")
            lines.append(",".join(f'"{row[c]}"' for c in cc.RESULT_COLS))
        out[rv] = "﻿" + "\r\n".join(lines) + "\r\n"
    return out


def test_import_validates_and_merges(proj, monkeypatch, tmp_path):
    monkeypatch.setattr(cc, "SIZES", SMALL)
    cc.cmd_sample(proj)
    texts = _answers(proj)
    files = []
    for rv, t in texts.items():
        f = tmp_path / f"ketqua_{rv}.csv"
        f.write_text(t.replace(",", ";") if rv == "huong" else t, encoding="utf-8")     # Excel VN uses ';'
        files.append(str(f))
    assert cc.cmd_import(files, proj) == 0
    merged = cc.read_csv(cc.out_dir(proj) / "human_labels.csv")
    asg = cc.read_csv(cc.out_dir(proj) / "assignment.csv")
    assert len(merged) == len(asg) and not ca.completeness(merged, asg)
    assert {r["a_don_vi"] for r in merged if r["part"] == "A"} == {"dung"}
    assert {r["c_ket_luan"] for r in merged if r["part"] == "C"} == {"hop_ly"}
    assert len(list((cc.out_dir(proj) / "returned" / "raw").glob("*.csv"))) == 2
    asg_rows = cc.read_csv(cc.out_dir(proj) / "assignment.csv")
    rv, rows, errs = cc.parse_returned(texts["thong"].replace('"Đúng"', '"Đung lắm"', 1), asg_rows)
    assert errs and "chỉ Đúng / Sai / Không rõ" in errs[0]
    bad_b = [r for r in asg_rows if r["reviewer"] == "thong" and r["part"] == "B"][0]["item_id"]
    one = "nguoi_kiem,item_id,phan,b_nhan,b_trung_moi\n" + f"thong,{bad_b},B,2,Có\n"
    assert any("trùng mồi chỉ dùng với nhãn 5" in e for e in cc.parse_returned(one, asg_rows, partial=True)[2])
    _, rows, errs = cc.parse_returned(one.replace(",2,Có", ",nhãn 5,có"), asg_rows, partial=True)
    assert not errs and rows[0]["b_nhan"] == "5" and rows[0]["b_trung_moi"] == "co"
    _, _, errs = cc.parse_returned(one.replace(",2,Có", ",7,"), asg_rows, partial=True)
    assert any("chỉ 1–6" in e for e in errs)
    short = "\n".join(texts["thong"].splitlines()[:3])
    _, _, errs = cc.parse_returned(short, asg_rows)
    assert any("thiếu" in e for e in errs)
    _, rows, errs = cc.parse_returned(short, asg_rows, partial=True)
    assert not errs and len(rows) == 2
    _, _, errs = cc.parse_returned(texts["thong"].replace('"thong"', '"huong"'), asg_rows)
    assert any("không thuộc phiếu" in e for e in errs)


def test_kappa_and_cp_known_values():
    S = np.array([[20.0, 5.0], [10.0, 15.0]])
    assert ca.kappa_from(S) == pytest.approx(0.4)
    assert ca.agree_from(S) == pytest.approx(0.7)
    assert np.isnan(ca.kappa_from(np.array([[5.0, 0.0], [0.0, 0.0]])))
    from scipy import stats

    r = ca.cp([1] * 8 + [0] * 2, [1] * 10)
    assert r["p"] == pytest.approx(0.8)
    assert r["lo"] == pytest.approx(stats.beta.ppf(0.025, 8, 3)) and r["hi"] == pytest.approx(stats.beta.ppf(0.975, 9, 2))


def test_agreement_on_synthetic_answers(proj, monkeypatch, tmp_path):
    monkeypatch.setattr(cc, "SIZES", SMALL)
    cc.cmd_sample(proj)
    od = cc.out_dir(proj)
    asg = cc.read_csv(od / "assignment.csv")
    b_items = sorted({r["item_id"] for r in asg if r["part"] == "B"})
    c_items = sorted({r["item_id"] for r in asg if r["part"] == "C"})
    flip = set(b_items[:2])
    c_fail = {c for c in c_items}                               # the human calls every decoy implausible
    files = []
    for rv, t in _answers(proj, flip_b=flip, c_fail=c_fail).items():
        f = tmp_path / f"{rv}.csv"
        f.write_text(t, encoding="utf-8")
        files.append(str(f))
    assert cc.cmd_import(files, proj) == 0
    d = ca.load(proj)
    res = ca.analyse(d, n_boot=300, seed=1)
    assert not res["missing"] and res["reviewers"] == ["huong", "thong"]
    A = res["A"]
    assert A["n_items"] == 12 and A["unit"]["p"] == 1.0 and A["kappa_human_ai"] is None
    assert A["value"]["k"] == A["value"]["n"] - 1 and A["population"]["unsure"] == 1
    assert A["human_human"]["agree"]["p"] == 1.0
    B = res["B"]
    assert B["n_items"] == 16 and B["ai"]["agree"]["k"] == 14 and B["ai"]["agree"]["n"] == 16
    primary = {r["item_id"]: r["reviewer"] for r in asg if r["primary"] == "1"}
    ref = {(r["gv_sample"], r["row"]): r for r in cc.gv_rows(proj)}
    sb = {r["item_id"]: r for r in cc.read_csv(od / "sample_B.csv")}
    h = ["1" if it in flip else str(ref[(int(sb[it]["gv_sample"]), sb[it]["row"])]["ref_label"]) for it in b_items]
    ai = [str(ref[(int(sb[it]["gv_sample"]), sb[it]["row"])]["ref_label"]) for it in b_items]
    labs = ca.LABELS6
    S = np.zeros((6, 6))
    for x, y in zip(h, ai):
        S[labs.index(x), labs.index(y)] += 1
    assert B["ai"]["kappa"] == pytest.approx(float(ca.kappa_from(S)))
    assert B["ai"]["kappa_lo"] <= B["ai"]["kappa"] <= B["ai"]["kappa_hi"]
    assert B["grader6_ppv"]["n"] == sum(ref[(int(sb[i]["gv_sample"]), sb[i]["row"])]["gr_label"] == 6 for i in b_items)
    assert B["human_human"]["n"] == 4 and set(primary) >= set(b_items)
    C = res["C"]
    assert C["h1_plausible"]["p"] == 0.0 and C["implausible_agree"]["p"] == 1.0 and C["ai"]["agree"]["k"] == 3
    keys = dict((k, v) for k, v, _ in ca.registry_items(res))
    assert keys["coauthor.b_n"] == 16 and "coauthor.a_value_p" in keys and "coauthor.c_h1_plausible_p" in keys
    assert all(k.startswith("coauthor.") for k in keys)
    assert "Kiểm mẫu bằng người" in ca.markdown(res)


def test_real_sample_reproducible():
    """The committed draw (review/coauthor_check/sample_*.csv, assignment.csv) is what the registered seeds give."""
    od = cc.out_dir(ROOT)
    if not (od / "sample_A.csv").exists() or not (ROOT / "data" / "frozen" / "atoms_v1.jsonl").exists():
        pytest.skip("chưa rút mẫu hoặc thiếu dữ liệu đóng băng")
    assert cc.cmd_sample(ROOT, check=True) == 0
    a = cc.read_csv(od / "sample_A.csv")
    b = cc.read_csv(od / "sample_B.csv")
    c = cc.read_csv(od / "sample_C.csv")
    asg = cc.read_csv(od / "assignment.csv")
    assert (len(a), len(b), len(c)) == (100, 200, 50)
    assert sum(r["overlap"] == "1" for r in asg if r["part"] == "A") == 40           # 20 atoms x 2 reviewers
    assert sum(r["overlap"] == "1" for r in asg if r["part"] == "B") == 80           # 40 responses x 2 reviewers
    w = cc.workload(asg)
    assert all(4.0 <= v["minutes"] / 60 <= 6.0 for v in w.values())


def test_real_forms_carry_no_reference_text():
    """The built forms (if present) contain none of the AI reference notes or decoy-rating reasons."""
    od = cc.out_dir(ROOT)
    forms = [od / rv / f for rv in cc.REVIEWERS for f in ("phieu.html", "phieu.csv") if (od / rv / f).exists()]
    if not forms:
        pytest.skip("chưa dựng phiếu")
    secrets = set()
    for sfx in ("", "_2"):
        secrets |= {r["note"] for r in cc._jsonl(ROOT / "review" / f"grader_validation{sfx}" / "final.jsonl")
                    if len(r.get("note") or "") >= 30}
    secrets |= {r["reason"] for r in cc._jsonl(ROOT / "review" / "adjudication" / "decoy_ratings.jsonl")
                if len(r.get("reason") or "") >= 30}
    for f in forms:
        t = f.read_text(encoding="utf-8-sig")
        assert not [s for s in secrets if s in t], f
        for s in ("decoy_plausible", "decoy_rule", "certainty", "ai_plausible", '"label"', "referee"):
            assert s not in t, (f, s)
