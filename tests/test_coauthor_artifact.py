"""Online delivery of the registered co-author check (scripts/coauthor_artifact.py): same items in the same order as the
registered forms, nothing hidden by the registered blinding rules, the registered wording, and returned CSVs that the
registered importers (coauthor_check.parse_returned / parse_returned_d) accept. Needs the real sample, the frozen atoms,
the grader lots and the official PDFs (span boxes); skipped where they are absent."""
import csv
import json
import re
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import coauthor_artifact as art  # noqa: E402
import coauthor_check as cc  # noqa: E402

pytestmark = pytest.mark.raw_data
OD = cc.out_dir(ROOT)
# the forbidden content of tests/test_coauthor_check.py (A-C forms, then Part D forms)
FORBID_ABC = ["decoy_plausible", "decoy_rule", "certainty", "ai_plausible", "ai_implausible", "referee", '"label"',
              "gr_label", "ref_label", "stratum"]
FORBID_D = ["population_match", "verified_by", "page_sha256", "fetched_at", "first_version_date", "conflict",
            "stratum", "record_id", "decoy_plausible", '"label"', "referee", "pool_n", "sample_n", "confirmatory",
            "partial"]
ALLOWED = {"A": set(art.SHOW["A"]), "B": set(art.SHOW["B"]), "C": set(art.SHOW["C"]), "D": set(art.SHOW["D"])}


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    need = [OD / "assignment.csv", OD / "assignment_D.csv", ROOT / "data" / "frozen" / "atoms_v1.jsonl",
            *(OD / rv / "phieu.html" for rv in cc.REVIEWERS), *(OD / f"{rv}_D" / "phieu_D.html" for rv in cc.REVIEWERS)]
    if not all(p.exists() for p in need):
        pytest.skip("chưa có mẫu, phiếu đã dựng hoặc dữ liệu đóng băng")
    out = tmp_path_factory.mktemp("artifact")
    try:
        return {rv: art.build(rv, out) for rv in cc.REVIEWERS}
    except (FileNotFoundError, RuntimeError) as e:          # official PDFs or grader lots absent (fresh clone)
        pytest.skip(str(e))


def _load(d: Path):
    return json.loads((d / "items.json").read_text(encoding="utf-8")), (d / "index.html").read_text(encoding="utf-8")


def _script(page: str, sid: str) -> str:
    m = re.search(rf'<script(?: type="application/json")? id="{sid}">(.*?)</script>', page, flags=re.S)
    assert m, sid
    return m.group(1)


def test_counts_order_and_pages(built):
    asg, asg_d = cc.read_csv(OD / "assignment.csv"), cc.read_csv(OD / "assignment_D.csv")
    want = {"thong": {"A": 80, "B": 60, "C": 40, "D": 20}, "huong": {"A": 40, "B": 180, "C": 10, "D": 20}}
    for rv, d in built.items():
        items, page = _load(d)
        n = Counter(p["part"] for p in items)
        exp = Counter(r["part"] for r in asg + asg_d if r["reviewer"] == rv)
        assert n == exp and dict(n) == want[rv], rv
        with open(OD / rv / "phieu.csv", encoding="utf-8-sig", newline="") as f:
            ids = [r["item_id"] for r in csv.DictReader(f)]
        with open(OD / f"{rv}_D" / "phieu_D.csv", encoding="utf-8-sig", newline="") as f:
            ids += [r["item_id"] for r in csv.DictReader(f)]
        assert [p["item_id"] for p in items] == ids                       # same items, same order as the registered forms
        assert [p["order"] for p in items] == list(range(1, len(items) + 1))
        imgs = {p["image"] for p in items if p["part"] in "AC"}
        assert all(p.get("image") for p in items if p["part"] == "A")
        assert all((d / i).is_file() for i in imgs)
        assert {f"pages/{f.name}" for f in (d / "pages").iterdir()} == imgs
        assert page.startswith("<!DOCTYPE html>")
        assert re.search(r"</title>\s*<meta name=\"claude:search\" content=\"[^\"]{40,600}\">", page)
        assert cc.REVIEWERS[rv] not in re.search(r'name="claude:search" content="([^"]*)"', page).group(1)
        assert cc.REVIEWERS[rv] in page and "10/12/2026" in page


def test_items_cut_to_displayed_fields_and_match_registered_cards(built):
    for rv, d in built.items():
        items, _ = _load(d)
        for p in items:
            assert set(p) - {"item_id", "part", "order"} <= ALLOWED[p["part"]], (p["item_id"], set(p) - ALLOWED[p["part"]])
            if p["part"] == "D":
                assert set(p["foreign"]) <= cc.D_FOREIGN_KEYS
                assert all(set(v) <= cc.D_VALUE_KEYS for v in p["foreign"]["values"])
        art.verify_registered(rv, items)                              # cards from items.json == the registered cards


def test_blinding(built):
    secrets = set()
    for sfx in ("", "_2"):
        secrets |= {r["note"] for r in cc._jsonl(ROOT / "review" / f"grader_validation{sfx}" / "final.jsonl")
                    if len(r.get("note") or "") >= 30}
    secrets |= {r["reason"] for r in cc._jsonl(ROOT / "review" / "adjudication" / "decoy_ratings.jsonl")
                if len(r.get("reason") or "") >= 30}
    sample = {**{r["item_id"]: r for r in cc.read_csv(OD / "sample_A.csv")},
              **{r["item_id"]: r for r in cc.read_csv(OD / "sample_B.csv")},
              **{r["item_id"]: r for r in cc.read_csv(OD / "sample_C.csv")},
              **{r["item_id"]: r for r in cc.read_csv(OD / "sample_D.csv")}}
    for rv, d in built.items():
        items, page = _load(d)
        raw = (d / "items.json").read_text(encoding="utf-8")
        for text in (raw, page):
            assert not [s for s in secrets if s in text], rv
            for s in FORBID_ABC + FORBID_D + ['"weight"', "atom_id", "gv_sample", '"overlap"', '"primary"', "has_unit"]:
                assert s not in text, (rv, s)
        d_text = json.dumps([p for p in items if p["part"] == "D"], ensure_ascii=False)
        assert "MỒI" not in d_text and "decoy" not in d_text                 # Part D shows no decoy
        for p in items:                                                      # no sampling metadata of any item
            s = sample[p["item_id"]]
            for k in ("atom_id", "row", "record_id"):           # identifiers of the draw (strata and weights: keys above)
                if s.get(k):
                    assert s[k] not in json.dumps(p, ensure_ascii=False), (p["item_id"], k)


def test_registered_wording_verbatim(built):
    for rv, d in built.items():
        _, page = _load(d)
        for _, t in cc.A_FIELDS + cc.C_FIELDS + cc.D_FIELDS + cc.CHOICE_A + cc.CHOICE_C + cc.CHOICE_YN + cc.CHOICE_POP:
            assert t in page, t
        for _, t in cc.B_LABELS:
            assert t in page, t
        for w in ("Giá trị trả lời TRÙNG MỒI (chỉ dùng khi chọn nhãn 5)", "Nhãn của câu trả lời (chọn một)",
                  "Kết luận tự động: ", "(chưa đủ 3 tiêu chí)", "MỒI (giá trị giả, không thuộc nguồn nào)",
                  "Giá trị đúng theo tài liệu (ghi khi D2 = Không; không bắt buộc)",
                  "Ghi chú ghi nhận (tóm tắt, không phải nguyên văn)", "Bản ghi nước ngoài cần kiểm (mở đường dẫn để đối chiếu)",
                  "Vùng tô vàng chỉ là chỗ máy đoán có đoạn trích — bạn vẫn tự đọc và so."):
            assert w in page, w
        consts = json.loads(_script(page, "consts"))
        assert consts["result_cols"] == cc.RESULT_COLS and consts["result_cols_d"] == cc.RESULT_COLS_D
        assert consts["word"] == cc.WORD and consts["word_d"] == cc.WORD_D
        for bad in ("thẩm định chuyên gia", "bác sĩ đã duyệt", "expert review", "clinical review", "physician validation"):
            assert bad not in page
        assert "không phải bác sĩ" in page and "ChatGPT" in page and "Claude" in page and "Gemini" in page
        assert "alert(" not in page
        assert "window.claude.db" not in page and "confirm(" not in page and "window.print" not in page


# ------------------------------------------------------------------ round trip through the page's CSV code (node)
def _synthetic(items: list[dict], skip: set[str] = frozenset()) -> dict:
    """Deterministic complete answers (every option used), notes that need CSV quoting."""
    out = {}
    for k, p in enumerate(items):
        if p["item_id"] in skip:
            continue
        a = {"ghi_chu": f'ghi chú {k}, "trích"; dòng 1\ndòng 2' if k % 4 == 0 else "", "luu_luc": f"2026-12-08T10:{k % 60:02d}:00.000Z"}
        if p["part"] == "A":
            a.update({f: cc.CHOICE_A[(k + j) % 3][0] for j, (f, _) in enumerate(cc.A_FIELDS)})
        elif p["part"] == "B":
            a["b_nhan"] = str(k % 6 + 1)
            if a["b_nhan"] == "5":
                a["b_trung_moi"] = "co" if k % 12 == 4 else "khong"
        elif p["part"] == "C":
            a.update({f: cc.CHOICE_C[(k // (j + 1)) % 3][0] for j, (f, _) in enumerate(cc.C_FIELDS)})
        else:
            a.update({f: cc.D_CHOICES[f][(k + j) % len(cc.D_CHOICES[f])][0] for j, (f, _) in enumerate(cc.D_FIELDS)})
            a["d2_gia_tri_dung"] = "500 mg × 2 lần/ngày; ghi \"x\"" if k % 3 == 0 else ""
        out[p["item_id"]] = {x: v for x, v in a.items() if v}
    return out


def _node(tmp: Path, page: str, items: list[dict], state: dict) -> dict:
    (tmp / "consts.json").write_text(_script(page, "consts"), encoding="utf-8")
    (tmp / "lib.js").write_text(_script(page, "csvlib") + "\n" + _script(page, "viewlib"), encoding="utf-8")
    (tmp / "items.json").write_text(json.dumps(items, ensure_ascii=False), encoding="utf-8")
    (tmp / "state.json").write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
    (tmp / "run.js").write_text(r"""
const fs = require('fs'), vm = require('vm'), path = require('path'), d = process.argv[2];
const rd = f => fs.readFileSync(path.join(d, f), 'utf8');
vm.runInThisContext(rd('lib.js'));
const C = JSON.parse(rd('consts.json')), items = JSON.parse(rd('items.json')), state = JSON.parse(rd('state.json'));
const L = CSVLIB.make(C);
const abc = L.toCsvABC(state, items), dd = L.toCsvD(state, items);
const missing = {}, cards = {};
const parts = {};
items.forEach(p => { (parts[p.part] = parts[p.part] || []).push(p); });
items.forEach(p => { missing[p.item_id] = L.missing(p, state[p.item_id]);
  cards[p.item_id] = VIEWLIB.card(p, parts[p.part].indexOf(p) + 1, parts[p.part].length, C); });
const back = L.fromCsv(abc, items), backD = L.fromCsv(dd, items);
const docs = {}; items.forEach(p => { docs[p.item_id] = L.docBody(p, state[p.item_id], C.reviewer); });
fs.writeFileSync(path.join(d, 'out.json'), JSON.stringify({abc, d: dd, missing, cards, back: Object.assign(back, backD), docs}));
""", encoding="utf-8")
    subprocess.run([shutil.which("node"), str(tmp / "run.js"), str(tmp)], check=True, timeout=120)
    return json.loads((tmp / "out.json").read_text(encoding="utf-8"))


def _leaves(x):
    if isinstance(x, dict):
        for k, v in x.items():
            if k not in ("image", "boxes", "order", "part", "language", "condition"):
                yield from _leaves(v)
    elif isinstance(x, list):
        for v in x:
            yield from _leaves(v)
    elif x not in (None, ""):
        yield str(x)


@pytest.mark.skipif(shutil.which("node") is None, reason="cần node")
def test_csv_round_trip_through_registered_importers(built, tmp_path):
    asg, asg_d = cc.read_csv(OD / "assignment.csv"), cc.read_csv(OD / "assignment_D.csv")
    for rv, d in built.items():
        items, page = _load(d)
        state = _synthetic(items)
        out = _node(tmp_path, page, items, state)
        assert out["abc"].startswith("﻿") and out["abc"].splitlines()[0].lstrip("﻿") == ",".join(cc.RESULT_COLS)
        assert out["d"].splitlines()[0].lstrip("﻿") == ",".join(cc.RESULT_COLS_D)
        got, rows, errs = cc.parse_returned(cc._decode(out["abc"].encode("utf-8")), asg)
        assert (got, errs) == (rv, []) and len(rows) == sum(p["part"] != "D" for p in items)
        gotd, rows_d, errs_d = cc.parse_returned_d(cc._decode(out["d"].encode("utf-8")), asg_d)
        assert (gotd, errs_d) == (rv, []) and len(rows_d) == sum(p["part"] == "D" for p in items)
        for r in rows + rows_d:                                       # the importer reads back exactly what was answered
            a = state[r["item_id"]]
            fields = {"A": [f for f, _ in cc.A_FIELDS], "B": ["b_nhan"], "C": [f for f, _ in cc.C_FIELDS],
                      "D": [f for f, _ in cc.D_FIELDS] + ["d2_gia_tri_dung"]}[r["part"]]
            assert all(r[f] == a.get(f, "") for f in fields), r["item_id"]
            assert r["ghi_chu"] == a.get("ghi_chu", "").strip() and r["saved_at"] == a["luu_luc"]
            if r["part"] == "B":
                assert r["b_trung_moi"] == (a.get("b_trung_moi", "") if a["b_nhan"] == "5" else "")
            if r["part"] == "C":
                assert r["c_ket_luan"] == cc.c_verdict(a["c_tc1"], a["c_tc2"], a["c_tc3"])
        assert not any(out["missing"].values())
        assert {k: v for k, v in out["back"].items()} == {k: {**v} for k, v in state.items()}      # restore = same answers
        for p in items:                                               # database document: same codes the importer yields
            doc = out["docs"][p["item_id"]]
            assert doc["reviewer"] == rv and doc["item_id"] == p["item_id"] and doc["part"] == p["part"]
            assert doc["luu_luc"] == state[p["item_id"]]["luu_luc"]
        for p in items:                                               # every displayed value reaches the rendered card
            card = out["cards"][p["item_id"]]
            for s in _leaves({k: v for k, v in p.items() if k not in ("item_id",)}):
                assert cc._e(s) in card, (p["item_id"], s)


@pytest.mark.skipif(shutil.which("node") is None, reason="cần node")
def test_incomplete_answers_rejected_like_the_importers(built, tmp_path):
    asg, asg_d = cc.read_csv(OD / "assignment.csv"), cc.read_csv(OD / "assignment_D.csv")
    rv, d = "huong", built["huong"]
    items, page = _load(d)
    by_part = {k: [p["item_id"] for p in items if p["part"] == k] for k in "ABCD"}
    skip = {by_part["A"][0], by_part["B"][3], by_part["D"][5]}
    state = _synthetic(items, skip)
    a1 = by_part["A"][1]
    state[a1] = {k: v for k, v in state[a1].items() if k != "a_trang"}
    c1 = by_part["C"][0]
    state[c1] = {k: v for k, v in state[c1].items() if k != "c_tc2"}
    out = _node(tmp_path, page, items, state)
    _, _, errs = cc.parse_returned(out["abc"], asg)
    _, _, errs_d = cc.parse_returned_d(out["d"], asg_d)
    flagged = {e.split()[2] for e in errs + errs_d if "chưa trả lời" in e}
    page_missing = {i for i, m in out["missing"].items() if m}
    assert flagged == page_missing == skip | {a1, c1}
    assert any("a_trang" in e for e in errs) and any("c_tc2" in e for e in errs)
    assert out["missing"][a1] == ["a_trang"] and out["missing"][c1] == ["c_tc2"]
    # a returned file missing rows gets the importer's "thiếu" error (the page always writes every row)
    short = "\n".join(out["abc"].splitlines()[:-3])
    assert any(e.startswith("thiếu") for e in cc.parse_returned(short, asg)[2])
    # label 5 without the Có / Không of "trùng mồi": the importer reads it as Không, the page asks for it
    b5 = next(p for p in items if p["part"] == "B")
    st = {b5["item_id"]: {"b_nhan": "5", "luu_luc": "2026-12-08T10:00:00.000Z"}}
    o2 = _node(tmp_path, page, [b5], st)
    assert o2["missing"][b5["item_id"]] == ["b_trung_moi"]
