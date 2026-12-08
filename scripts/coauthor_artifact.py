"""R2.4 / Part D: the same registered co-author check, delivered as one online page (a claude.ai artifact) per reviewer.

Only the delivery medium changes (online page instead of the offline phieu.html / phieu_D.html). Items, question
wording, answer options, what is shown and what is hidden are those of the registered forms (Addendum 4, Annex A,
sections 3-4 and 10.4): the display payloads come from `coauthor_check.payloads` / `payloads_d`, are cut to the keys
the registered cards display, and every card the registered generator renders from the cut record must occur verbatim
in the registered form already built in review/coauthor_check/<ten>/phieu.html and <ten>_D/phieu_D.html (else the build
stops). Answer codes, CSV columns and value words are those of the registered importers (`parse_returned`,
`parse_returned_d`).

  $PY scripts/coauthor_artifact.py build [--reviewer thong|huong|all] [--out build/coauthor_artifact]
  -> <out>/<ten>/{index.html, items.json, pages/*.png}   (never committed: build/ is git-ignored)

Persistence in the page: localStorage (per reviewer), the artifact database (documents answers/<item_id> and, at
submission, submissions/<ten>), and the downloads capability plus a copy button for the two result CSVs.
Reads data/frozen, review/coauthor_check, logs/wf/gv*/ lots and the official PDFs (span boxes) only; never data/runs
or data/processed.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import shutil
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))
import coauthor_check as cc  # noqa: E402

OUT = ROOT / "build" / "coauthor_artifact"
DUE_ISO = "2026-12-10T23:59:00+07:00"
DUE_TEXT = "23:59 ngày 10/12/2026 (giờ Việt Nam)"
CONTACT = "Bình Minh"

# keys of each display payload that the registered cards (coauthor_check.card_a/b/c/d) actually show
SHOW = {"A": ["guideline", "page", "printed_page", "section", "disease", "intervention", "slot", "span", "moh",
              "population", "image", "boxes"],
        "B": ["language", "condition", "guideline", "page", "intervention", "unit", "population", "question", "answer",
              "moh", "foreign", "superseded", "neighbour", "decoy"],
        "C": ["guideline", "page", "printed_page", "disease", "intervention", "slot", "unit", "population", "span",
              "moh", "foreign", "superseded", "neighbour", "decoy", "image", "boxes"],
        "D": ["guideline", "page", "printed_page", "disease", "intervention", "population", "moh", "foreign"]}
PART_TITLE = {"A": "Phần A — Đối chiếu mẩu khuyến cáo với ảnh trang PDF Bộ Y tế",
              "B": "Phần B — Gán nhãn câu trả lời của mô hình (1 trong 6 nhãn)",
              "C": "Phần C — Độ hợp lý của MỒI",
              "D": "Phần D — Đối chiếu bản ghi hướng dẫn nước ngoài với tài liệu gốc"}
SHORT = {"a_doan_trich": "Đoạn trích", "a_gia_tri": "Giá trị", "a_don_vi": "Đơn vị", "a_trang": "Trang",
         "a_quan_the": "Quần thể", "b_nhan": "Nhãn", "b_trung_moi": "Trùng mồi (Có / Không)", "c_tc1": "TC1",
         "c_tc2": "TC2", "c_tc3": "TC3", "d1_nguon": "D1", "d2_gia_tri": "D2", "d3_don_vi": "D3", "d4_quan_the": "D4",
         "d5_cung_cau_hoi": "D5"}
CHOICE_TRUNG_MOI = [("co", "Có"), ("khong", "Không")]     # the registered checkbox, as an explicit yes / no
OFFLINE_SECTIONS = ("3. Mở phiếu", "8. Gửi kết quả", "7. Gửi kết quả")


# ------------------------------------------------------------------ items
def _guard_lots(root: Path) -> None:
    """lot_index falls back to data/runs/ when the grader lots are absent: refuse instead (locked study outputs)."""
    for _, sfx in cc.GV_SAMPLES:
        if not list((Path(root) / "logs" / "wf" / f"gv{sfx}").glob("gv__*.jsonl")):
            raise FileNotFoundError(f"thiếu lô logs/wf/gv{sfx}/gv__*.jsonl (không đọc data/runs thay thế)")


def _cut(p: dict, order: int) -> dict:
    return {"item_id": p["item_id"], "part": p["part"], "order": order, **{k: p.get(k) for k in SHOW[p["part"]]}}


def verify_registered(reviewer: str, records: list[dict], root: Path = ROOT) -> None:
    """Every card the registered generator renders from the cut records occurs verbatim in the registered form."""
    od = cc.out_dir(root)
    forms = {"ABC": od / reviewer / "phieu.html", "D": od / f"{reviewer}_D" / "phieu_D.html"}
    cards = {"A": cc.card_a, "B": cc.card_b, "C": cc.card_c, "D": cc.card_d}
    text = {k: f.read_text(encoding="utf-8") for k, f in forms.items()}
    for part in "ABCD":
        mine = [r for r in records if r["part"] == part]
        for i, r in enumerate(mine, 1):
            if cards[part](r, i, len(mine)) not in text["D" if part == "D" else "ABC"]:
                raise ValueError(f"{reviewer} {r['item_id']}: thẻ không trùng phiếu đã đăng ký")


def items_for(reviewer: str, root: Path = ROOT, verify: bool = True) -> list[dict]:
    if reviewer not in cc.REVIEWERS:
        raise ValueError(f"người kiểm lạ: {reviewer}")
    _guard_lots(root)
    od = cc.out_dir(root)
    abc = cc.payloads(root, reviewer, dest=od / reviewer)       # page images already there: nothing is re-rendered
    d = cc.payloads_d(root, reviewer)
    recs = [_cut(p, k) for k, p in enumerate(abc + d, 1)]
    if verify:
        verify_registered(reviewer, recs, root)
    return recs


# ------------------------------------------------------------------ page
def _e(x) -> str:
    return html.escape("" if x is None else str(x))


def guide_sections(md: str, title: str) -> str:
    body = cc.guide_html(md)
    chunks = re.split(r"(?=<h2>)", body)
    head = re.sub(r"<h1>.*?</h1>\s*", "", chunks[0], flags=re.S).strip()
    out = [f"<h3 class='gtitle'>{_e(title)}</h3>"]
    if head:
        out.append(f"<details class='gd'><summary>Mở đầu</summary><div class='gbody'>{head}</div></details>")
    for ch in chunks[1:]:
        m = re.match(r"<h2>(.*?)</h2>\s*(.*)", ch, flags=re.S)
        if not m:
            continue
        name, rest = m.group(1), m.group(2)
        plain_name = html.unescape(re.sub(r"<[^>]+>", "", name))
        note = ""
        if plain_name.startswith(OFFLINE_SECTIONS):
            note = ("<p class='offnote'>Mục này viết cho phiếu ngoại tuyến (tệp zip, phieu.html). Trên trang trực tuyến "
                    "này, xem “Cách dùng trang này” ở trên.</p>")
        out.append(f"<details class='gd'><summary>{name}</summary><div class='gbody'>{note}{rest}</div></details>")
    return "\n".join(out)


def _fmt(x: float) -> str:
    return f"{x:.1f}".replace(".", ",")


def intro_rows(items: list[dict]) -> tuple[str, float, float]:
    n = Counter(p["part"] for p in items)
    rows = []
    for k in "ABCD":
        if not n[k]:
            continue
        per = cc.MINUTES_D if k == "D" else cc.MINUTES[k]
        rows.append(f"<tr><td>{k}</td><td>{_e(PART_TITLE[k].split(' — ', 1)[1])}</td><td class='num'>{n[k]}</td>"
                    f"<td class='num'>{f'{per:g}'.replace('.', ',')}</td><td class='num' id='done-{k}'>0/{n[k]}</td></tr>")
    abc = cc.TRAINING_MIN + sum(cc.MINUTES[k] * n[k] for k in "ABC")
    d = cc.TRAINING_MIN_D + cc.MINUTES_D * n["D"]
    return "".join(rows), abc, d


def consts(reviewer: str, items: list[dict]) -> dict:
    pack = hashlib.sha256("|".join(p["item_id"] for p in items).encode()).hexdigest()[:10]
    return {"reviewer": reviewer, "name": cc.REVIEWERS[reviewer], "pack_id": f"{reviewer}-{pack}",
            "due_iso": DUE_ISO, "due_text": DUE_TEXT, "contact": CONTACT,
            "a_fields": cc.A_FIELDS, "c_fields": cc.C_FIELDS, "d_fields": cc.D_FIELDS,
            "b_labels": [[str(k), t] for k, t in cc.B_LABELS], "choice_a": cc.CHOICE_A, "choice_c": cc.CHOICE_C,
            "d_choices": cc.D_CHOICES, "choice_trung_moi": CHOICE_TRUNG_MOI, "word": cc.WORD, "word_d": cc.WORD_D,
            "result_cols": cc.RESULT_COLS, "result_cols_d": cc.RESULT_COLS_D, "short": SHORT,
            "part_title": PART_TITLE}


def render_index(reviewer: str, items: list[dict], root: Path = ROOT) -> str:
    od = cc.out_dir(root)
    rows, abc_min, d_min = intro_rows(items)
    c = json.dumps(consts(reviewer, items), ensure_ascii=False).replace("<", "\\u003c")
    guides = (guide_sections((od / "HUONG_DAN.md").read_text(encoding="utf-8"), "Hướng dẫn phần A–C")
              + guide_sections((od / "HUONG_DAN_D.md").read_text(encoding="utf-8"), "Hướng dẫn phần D (bổ sung)"))
    rep = {"__NAME__": _e(cc.REVIEWERS[reviewer]), "__ROWS__": rows, "__ABC_H__": _fmt(abc_min / 60),
           "__D_MIN__": f"{d_min:.0f}", "__TRAIN__": str(cc.TRAINING_MIN), "__TRAIN_D__": str(cc.TRAINING_MIN_D),
           "__DUE__": _e(DUE_TEXT), "__CONTACT__": _e(CONTACT), "__GUIDES__": guides, "__CONSTS__": c,
           "__CSVLIB__": CSVLIB, "__VIEWLIB__": VIEWLIB, "__APP__": APP, "__CSS__": CSS}
    return re.sub("|".join(map(re.escape, rep)), lambda m: rep[m.group(0)], PAGE)    # one pass: inserted text is not rescanned


def build(reviewer: str, out: Path | None = None, root: Path = ROOT, verify: bool = True) -> Path:
    """Write <out>/<reviewer>/{index.html, items.json, pages/*.png}; returns that directory."""
    dest = Path(out or OUT) / reviewer
    items = items_for(reviewer, root, verify)
    if dest.exists():
        shutil.rmtree(dest)
    (dest / "pages").mkdir(parents=True)
    src = cc.out_dir(root) / reviewer
    for img in sorted({p["image"] for p in items if p.get("image")}):
        shutil.copyfile(src / img, dest / img)
    (dest / "items.json").write_text("[\n" + ",\n".join(json.dumps(p, ensure_ascii=False) for p in items) + "\n]\n",
                                     encoding="utf-8", newline="\n")
    (dest / "index.html").write_text(render_index(reviewer, items, root), encoding="utf-8", newline="\n")
    return dest


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="scripts/coauthor_artifact.py", description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("--reviewer", choices=[*cc.REVIEWERS, "all"], default="all")
    b.add_argument("--out", type=Path, default=OUT)
    a = ap.parse_args(argv)
    for rv in (cc.REVIEWERS if a.reviewer == "all" else [a.reviewer]):
        d = build(rv, a.out)
        items = json.loads((d / "items.json").read_text(encoding="utf-8"))
        n = Counter(p["part"] for p in items)
        files = sorted(f for f in d.rglob("*") if f.is_file())
        size = sum(f.stat().st_size for f in files)
        print(f"{rv}: {dict(sorted(n.items()))} · {len(files)} tệp · {size / 1e6:.1f} MB -> {d}")
    return 0


# ================================================================== the page (all text Vietnamese)
CSS = r"""
/* VOICE  calm, clinical, a checked document; nothing decorative
   IDEA   a printed audit form on a clipboard: one item per sheet, boxes to tick, a margin index of sheets
   PICTURE the item itself (page scan beside the questions) is the picture
   COLOUR paper white, ink, one deep teal accent; amber only for "unclear" and the registered yellow decoy row / span box
   TYPE   Be Vietnam Pro (Vietnamese diacritics), 17px body; LAYOUT index left, sheet right; stacks below 700px */
:root{color-scheme:light dark;
--bg:light-dark(#f6f6f3,#0f1416);--paper:light-dark(#ffffff,#161d20);--ink:light-dark(#1a2327,#e3eaec);
--muted:light-dark(#566468,#9cadb2);--line:light-dark(#d9dfdc,#2a373c);--soft:light-dark(#eef3f2,#1d282c);
--acc:light-dark(#0d5b62,#6cc5cb);--acc-ink:light-dark(#ffffff,#08191b);--acc-soft:light-dark(#e0efee,#14353a);
--warn:light-dark(#8f5200,#f2b45c);--warn-soft:light-dark(#fff2d9,#3a2b12);--decoy:light-dark(#fff4d6,#3a3220);
--bad:light-dark(#a1261b,#ff9185);--hl:rgba(255,196,0,.38)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
html{scroll-padding-top:150px}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 "Be Vietnam Pro",system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;overflow-x:clip}
h1,h2,h3{line-height:1.25;margin:0 0 .5em;font-weight:650}
h1{font-size:clamp(26px,4vw,36px);text-wrap:balance}h2{font-size:21px}h3{font-size:17px}
a{color:var(--acc)}p{margin:.4em 0 .8em}
.muted,.meta{color:var(--muted)}.meta{font-size:15px}
.num{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
:focus-visible{outline:3px solid var(--acc);outline-offset:2px}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:6px;min-height:44px;padding:0 16px;border-radius:8px;
border:1px solid var(--acc);background:var(--paper);color:var(--acc);font:inherit;font-size:16px;font-weight:550;cursor:pointer;text-decoration:none}
.btn.primary{background:var(--acc);color:var(--acc-ink)}.btn:disabled{opacity:.45;cursor:not-allowed}
.btn.sm{min-height:40px;padding:0 12px;font-size:15px}
.linkbtn{background:none;border:0;padding:6px 2px;min-height:36px;color:var(--acc);font:inherit;text-decoration:underline;cursor:pointer}
/* header */
.top{position:sticky;top:0;z-index:20;background:var(--paper);border-bottom:1px solid var(--line)}
.bar{display:flex;flex-wrap:wrap;align-items:center;gap:8px 18px;max-width:1500px;margin:0 auto;padding:10px max(2vw,14px) 4px}
.who{font-size:17px}.who strong{font-weight:650}
.prog{display:flex;align-items:center;gap:10px;flex:1 1 220px}
.pbar{flex:1;max-width:260px;height:8px;border-radius:4px;background:var(--soft);overflow:hidden;display:block}
.pbar i{display:block;height:100%;width:0;background:var(--acc)}
.save{display:flex;flex-wrap:wrap;gap:6px}
.chip{font-size:14px;padding:3px 10px;border-radius:999px;border:1px solid var(--line);color:var(--muted);white-space:nowrap}
.chip.ok{color:var(--acc);border-color:var(--acc)}.chip.warn{color:var(--warn);border-color:var(--warn);background:var(--warn-soft)}
.tabs{display:flex;gap:4px;max-width:1500px;margin:0 auto;padding:0 max(2vw,14px);overflow-x:auto}
.tabs a{padding:10px 14px;min-height:44px;display:inline-flex;align-items:center;color:var(--muted);text-decoration:none;
border-bottom:3px solid transparent;white-space:nowrap;font-weight:550}
.tabs a.on{color:var(--ink);border-bottom-color:var(--acc)}
main{max-width:1500px;margin:0 auto;padding:18px max(2vw,14px) 80px}
/* intro */
.intro{max-width:980px}
.lead{font-size:18px}
.box{background:var(--paper);border:1px solid var(--line);border-radius:12px;padding:18px 22px;margin:16px 0}
.box h2{margin-top:0}
.due{display:flex;flex-wrap:wrap;gap:6px 24px;align-items:baseline}
.due strong{font-size:20px}
table.t{border-collapse:collapse;width:100%;font-size:16px}
table.t th,table.t td{border-bottom:1px solid var(--line);padding:8px 10px;text-align:left;vertical-align:top}
table.t th{font-weight:600;color:var(--muted)}
ol.rules li,ol.how li{margin:.45em 0}
.gtitle{margin:22px 0 8px}
details.gd{background:var(--paper);border:1px solid var(--line);border-radius:10px;margin:8px 0}
details.gd>summary{cursor:pointer;padding:12px 16px;min-height:44px;font-weight:600}
.gbody{padding:0 18px 12px;overflow-x:auto}
.gbody table{border-collapse:collapse;font-size:15px;margin:8px 0}
.gbody td,.gbody th{border:1px solid var(--line);padding:6px 8px;vertical-align:top;text-align:left}
.gbody code{background:var(--soft);padding:0 4px;border-radius:4px}
.offnote{background:var(--warn-soft);border-left:4px solid var(--warn);padding:8px 12px;border-radius:6px}
/* work */
.work{display:grid;grid-template-columns:300px minmax(0,1fr);gap:22px;align-items:start}
.side{position:sticky;top:132px;max-height:calc(100vh - 150px);overflow:auto;background:var(--paper);border:1px solid var(--line);
border-radius:12px;padding:14px}
.side h2{font-size:18px}
.chk{display:flex;align-items:center;gap:8px;min-height:44px;cursor:pointer;font-size:16px}
.chk input{width:20px;height:20px;accent-color:var(--acc)}
.pp{margin:8px 0}.pp .row{display:flex;justify-content:space-between;font-size:15px}
.pp .pbar{max-width:none;margin-top:3px}
.cellgrp h3{font-size:15px;margin:14px 0 6px;color:var(--muted);font-weight:600}
.cells{display:grid;grid-template-columns:repeat(auto-fill,minmax(48px,1fr));gap:6px}
.cell{min-height:44px;border:1px solid var(--line);border-radius:8px;background:var(--paper);color:var(--ink);font:inherit;
font-size:14px;cursor:pointer;font-variant-numeric:tabular-nums;padding:0}
.cell.dang{border:2px dashed var(--acc)}
.cell.xong{background:var(--acc-soft);border-color:var(--acc);color:var(--acc)}
.cell.kr{background:var(--warn-soft);border:2px solid var(--warn);color:var(--warn)}
.cell.cur{outline:3px solid var(--ink);outline-offset:1px}
.todo-only .cell.xong,.todo-only .cell.kr{display:none}
.legend{list-style:none;padding:0;margin:14px 0 0;font-size:14px;color:var(--muted);display:grid;gap:4px}
.legend span{display:inline-block;width:18px;height:14px;border-radius:4px;vertical-align:-2px;margin-right:6px;border:1px solid var(--line)}
.legend .l-dang{border:2px dashed var(--acc)}.legend .l-xong{background:var(--acc-soft);border-color:var(--acc)}
.legend .l-kr{background:var(--warn-soft);border:2px solid var(--warn)}
.pager{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:0 0 12px}
.pager .sp{flex:1}
.narrow-only{display:none}
.parttitle{margin:4px 0 8px;color:var(--muted);font-weight:550}
.card{background:var(--paper);border:1px solid var(--line);border-radius:12px;padding:18px 20px}
.ih{font-size:20px;margin-bottom:10px}
.cardstate{margin:10px 2px;color:var(--muted)}.cardstate.ok{color:var(--acc)}
.split{display:grid;gap:22px;grid-template-columns:minmax(0,1fr) minmax(0,1fr);align-items:start}
.split.a{grid-template-columns:minmax(0,1.1fr) minmax(0,1fr)}
.split.b,.split.c{grid-template-columns:minmax(0,1.25fr) minmax(0,1fr)}
.stick{position:sticky;top:140px}
.lbl{font-size:16px;margin:14px 0 6px}
.quote,.answer{background:var(--soft);border-radius:8px;padding:10px 12px;white-space:pre-wrap;overflow-wrap:anywhere}
table.v{border-collapse:collapse;width:100%;font-size:16px;margin:6px 0 10px}
table.v td,table.v th{border:1px solid var(--line);padding:6px 8px;vertical-align:top;text-align:left;overflow-wrap:anywhere}
table.v thead th,table.kv th{background:var(--soft);font-weight:600}
table.kv th{width:34%}
tr.decoy td,tr.decoy th{background:var(--decoy)}
ul.pop{margin:4px 0 8px;padding-left:22px}
fieldset.q{border:1px solid var(--line);border-radius:10px;margin:12px 0;padding:8px 12px 12px}
fieldset.q.done{border-color:var(--acc)}
fieldset.q legend{font-weight:600;padding:0 6px;font-size:16px}
fieldset.q.off{opacity:.5}
.opts{display:flex;flex-wrap:wrap;gap:8px;margin-top:6px}.opts.col{flex-direction:column}
.opt{display:flex;align-items:center;gap:10px;min-height:48px;padding:8px 14px;border:1px solid var(--line);border-radius:10px;
cursor:pointer;flex:1 1 auto;background:var(--paper)}
.opts.col .opt{flex:none}
.opt input{width:22px;height:22px;margin:0;accent-color:var(--acc);flex:none}
.opt:has(input:checked){border:2px solid var(--acc);background:var(--acc-soft)}
.opt:has(input:disabled){cursor:not-allowed}
.verdict{font-weight:600;margin:10px 0}
.note{display:block;margin-top:12px}.note>span{display:block;font-weight:600;margin-bottom:4px}
textarea,input.txt{width:100%;font:inherit;font-size:16px;padding:10px;border-radius:8px;border:1px solid var(--line);
background:var(--paper);color:var(--ink)}
textarea{min-height:88px;resize:vertical}input.txt{margin-top:8px;min-height:44px}
textarea.need{border:2px solid var(--warn)}
.hint{color:var(--warn);font-size:15px;margin:4px 0 0}
.dsrc{word-break:break-all}
/* page image */
.imgbox{margin:0}
.zoombar{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin-bottom:4px}
.zl{min-width:84px;text-align:center;font-size:15px;color:var(--muted)}
.pgwrap{border:1px solid var(--line);border-radius:8px;max-height:calc(100vh - 250px);min-height:280px;overflow:auto;background:#fff;
cursor:zoom-in;touch-action:pan-x pan-y}
.pgwrap.zoomed{cursor:grab}.pgwrap.drag{cursor:grabbing}
.pg{position:relative;width:100%}.pg img{display:block;width:100%;height:auto;user-select:none}
.pg .hl{position:absolute;background:var(--hl);outline:2px solid rgba(200,135,0,.9);pointer-events:none}
details.pgd{margin-top:14px;border:1px solid var(--line);border-radius:10px}
details.pgd>summary{padding:10px 14px;min-height:44px;cursor:pointer;font-weight:600}
details.pgd>.imgbox{padding:0 10px 10px}
/* lightbox and dialog */
.lb{position:fixed;inset:0;z-index:50;background:var(--paper);display:flex;flex-direction:column;padding:10px max(2vw,10px)}
.lb[hidden],.dlg[hidden]{display:none}
.lbbar{display:flex;justify-content:space-between;align-items:center;gap:10px;margin-bottom:6px}
.lb .pgwrap{max-height:none;flex:1;min-height:0}.lb .imgbox{display:flex;flex-direction:column;flex:1;min-height:0}
.dlg{position:fixed;inset:0;z-index:60;background:rgba(10,20,22,.45);display:flex;align-items:center;justify-content:center;padding:16px}
.dlgbox{background:var(--paper);border-radius:12px;max-width:520px;width:100%;padding:20px 22px;border:1px solid var(--line)}
.dlgbtns{display:flex;justify-content:flex-end;gap:10px;margin-top:14px}
/* submit */
.sub{max-width:980px}
.grp{background:var(--paper);border:1px solid var(--line);border-radius:12px;padding:16px 20px;margin:14px 0}
.grp.full{border-color:var(--acc)}
ul.miss{padding-left:20px;max-height:340px;overflow:auto;margin:6px 0}
ul.miss li{margin:2px 0}
.res{border-radius:12px;padding:16px 20px;margin:16px 0;border:2px solid var(--acc);background:var(--acc-soft)}
.res.warn{border-color:var(--warn);background:var(--warn-soft)}
.actions{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0}
.msg{font-size:15px;margin:4px 0}
textarea.csv{min-height:140px;font-family:ui-monospace,Consolas,monospace;font-size:13px}
.fatal{border:2px solid var(--bad);color:var(--bad);border-radius:12px;padding:16px;background:var(--paper)}
@media (max-width:1100px){.work{grid-template-columns:minmax(0,1fr)}.side{position:static;max-height:none;display:none}
.side.open{display:block}.narrow-only{display:inline-flex}.split.b,.split.c{grid-template-columns:minmax(0,1fr)}.stick{position:static}}
@media (max-width:700px){body{font-size:16px}.split,.split.a{grid-template-columns:minmax(0,1fr)}.card{padding:14px 12px}
.pgwrap{max-height:70vh}.bar{padding-top:8px}.prog{flex-basis:100%}table.kv th{width:40%}.pager .btn{flex:1 1 auto}}
@media (prefers-reduced-motion:no-preference){.pbar i{transition:width .3s ease}}
"""

CSVLIB = r"""
var CSVLIB = (function () {
  'use strict';
  function plain(s) {
    return String(s == null ? '' : s).replace(/đ/g, 'd').replace(/Đ/g, 'D').normalize('NFD')
      .replace(/[̀-ͯ]/g, '').toLowerCase().replace(/[\s_\-.]+/g, '');
  }
  function make(C) {
    var AF = C.a_fields.map(function (x) { return x[0]; });
    var CF = C.c_fields.map(function (x) { return x[0]; });
    var DF = C.d_fields.map(function (x) { return x[0]; });
    var okA = C.choice_a.map(function (x) { return x[0]; });
    var okC = C.choice_c.map(function (x) { return x[0]; });
    var okL = C.b_labels.map(function (x) { return String(x[0]); });
    var okM = C.choice_trung_moi.map(function (x) { return x[0]; });
    var okD = {};
    DF.forEach(function (f) { okD[f] = C.d_choices[f].map(function (x) { return x[0]; }); });
    function fields(p) {
      return p.part === 'A' ? AF : p.part === 'B' ? ['b_nhan', 'b_trung_moi'] : p.part === 'C' ? CF : DF;
    }
    function cVerdict(t1, t2, t3) {               // coauthor_check.c_verdict
      var v = [t1 || '', t2 || '', t3 || ''];
      if (v.indexOf('khong_dat') >= 0) return 'khong_hop_ly';
      if (v.every(function (x) { return x === 'dat'; })) return 'hop_ly';
      return v.every(function (x) { return !!x; }) ? 'khong_ro' : '';
    }
    function clean(p, x) {                       // only known fields with valid codes survive
      x = x || {};
      var o = {};
      if (p.part === 'A') AF.forEach(function (f) { if (okA.indexOf(x[f]) >= 0) o[f] = x[f]; });
      else if (p.part === 'B') {
        var l = x.b_nhan == null ? '' : String(x.b_nhan);
        if (okL.indexOf(l) >= 0) o.b_nhan = l;
        if (o.b_nhan === '5' && okM.indexOf(x.b_trung_moi) >= 0) o.b_trung_moi = x.b_trung_moi;
      } else if (p.part === 'C') CF.forEach(function (f) { if (okC.indexOf(x[f]) >= 0) o[f] = x[f]; });
      else {
        DF.forEach(function (f) { if (okD[f].indexOf(x[f]) >= 0) o[f] = x[f]; });
        if (typeof x.d2_gia_tri_dung === 'string' && x.d2_gia_tri_dung) o.d2_gia_tri_dung = x.d2_gia_tri_dung;
      }
      if (typeof x.ghi_chu === 'string' && x.ghi_chu) o.ghi_chu = x.ghi_chu;
      if (typeof x.luu_luc === 'string' && x.luu_luc) o.luu_luc = x.luu_luc;
      return o;
    }
    function missing(p, a) {                     // what the importers call "chưa trả lời"; label 5 also needs Có / Không
      a = a || {};
      if (p.part === 'B') {
        if (!a.b_nhan) return ['b_nhan'];
        return a.b_nhan === '5' && !a.b_trung_moi ? ['b_trung_moi'] : [];
      }
      return fields(p).filter(function (f) { return !a[f]; });
    }
    function complete(p, a) { return missing(p, a).length === 0; }
    function answered(p, a) { a = a || {}; return fields(p).some(function (f) { return !!a[f]; }); }
    function unsure(p, a) { a = a || {}; return fields(p).some(function (f) { return a[f] === 'khong_ro'; }); }
    function worry(p, a) {                       // the registered forms ask for a note on these answers
      a = a || {};
      var bad = p.part === 'D' ? ['khong', 'khong_ro', 'khac', 'mot_phan'] : ['sai', 'khong_ro', 'khong_dat'];
      return p.part !== 'B' && fields(p).some(function (f) { return bad.indexOf(a[f]) >= 0; });
    }
    function status(p, a) {
      if (!answered(p, a)) return 'trong';
      if (!complete(p, a)) return 'dang';
      return unsure(p, a) ? 'kr' : 'xong';
    }
    function docBody(p, a, reviewer) {           // database document answers/<item_id>
      a = clean(p, a);
      var o = {reviewer: reviewer, item_id: p.item_id, part: p.part};
      fields(p).forEach(function (f) { o[f] = a[f] || ''; });
      if (p.part === 'C') o.c_ket_luan = cVerdict(a.c_tc1, a.c_tc2, a.c_tc3);
      if (p.part === 'D') o.d2_gia_tri_dung = a.d2_gia_tri_dung || '';
      o.ghi_chu = a.ghi_chu || '';
      o.luu_luc = a.luu_luc || '';
      return o;
    }
    function cell(v) { v = v == null ? '' : String(v); return /[",;\n\r]/.test(v) ? '"' + v.replace(/"/g, '""') + '"' : v; }
    function toCsvABC(state, items) {            // the CSV of the registered phieu.html "Tải kết quả CSV"
      var W = C.word, cols = C.result_cols, lines = [cols.join(',')];
      items.filter(function (p) { return p.part !== 'D'; }).forEach(function (p) {
        var a = clean(p, state[p.item_id]);
        var row = {nguoi_kiem: C.reviewer, item_id: p.item_id, phan: p.part, luu_luc: a.luu_luc || '', ghi_chu: a.ghi_chu || ''};
        AF.concat(CF).forEach(function (f) { row[f] = a[f] ? W[a[f]] : ''; });
        row.b_nhan = a.b_nhan || '';
        row.b_trung_moi = a.b_nhan === '5' ? (a.b_trung_moi === 'co' ? W.co : a.b_trung_moi === 'khong' ? W.khong : '') : '';
        var v = p.part === 'C' ? cVerdict(a.c_tc1, a.c_tc2, a.c_tc3) : '';
        row.c_ket_luan = v ? W[v] : '';
        lines.push(cols.map(function (c) { return cell(row[c]); }).join(','));
      });
      return '﻿' + lines.join('\r\n') + '\r\n';
    }
    function toCsvD(state, items) {              // the CSV of the registered phieu_D.html
      var W = C.word_d, cols = C.result_cols_d, lines = [cols.join(',')];
      items.filter(function (p) { return p.part === 'D'; }).forEach(function (p) {
        var a = clean(p, state[p.item_id]);
        var row = {nguoi_kiem: C.reviewer, item_id: p.item_id, phan: 'D', luu_luc: a.luu_luc || '', ghi_chu: a.ghi_chu || '',
                   d2_gia_tri_dung: a.d2_gia_tri_dung || ''};
        DF.forEach(function (f) { row[f] = a[f] ? W[a[f]] : ''; });
        lines.push(cols.map(function (c) { return cell(row[c]); }).join(','));
      });
      return '﻿' + lines.join('\r\n') + '\r\n';
    }
    function parseCsv(text) {
      text = String(text).replace(/^﻿/, '');
      var head = text.split(/\r?\n/, 1)[0];
      var delim = [';', ',', '\t'].reduce(function (b, d) { return head.split(d).length > head.split(b).length ? d : b; }, ',');
      var rows = [], row = [], c = '', q = false;
      for (var i = 0; i < text.length; i++) {
        var ch = text[i];
        if (q) { if (ch === '"') { if (text[i + 1] === '"') { c += '"'; i++; } else q = false; } else c += ch; }
        else if (ch === '"') q = true;
        else if (ch === delim) { row.push(c); c = ''; }
        else if (ch === '\n' || ch === '\r') { if (ch === '\r' && text[i + 1] === '\n') i++; row.push(c); rows.push(row); row = []; c = ''; }
        else c += ch;
      }
      if (c !== '' || row.length) { row.push(c); rows.push(row); }
      return rows.filter(function (r) { return r.some(function (x) { return x.trim() !== ''; }); });
    }
    var BACK = {dung: 'dung', sai: 'sai', khongro: 'khong_ro', dat: 'dat', khongdat: 'khong_dat', co: 'co', khong: 'khong',
                trunghoantoan: 'day_du', daydu: 'day_du', trungmotphan: 'mot_phan', motphan: 'mot_phan', khac: 'khac'};
    function fromCsv(text, items) {              // a CSV saved from this page or a registered form -> {item_id: answer}
      var rows = parseCsv(text), out = {};
      if (!rows.length) return out;
      var h = rows[0].map(plain);
      function ix(n) { return h.indexOf(plain(n)); }
      var byId = {};
      items.forEach(function (p) { byId[p.item_id] = p; });
      rows.slice(1).forEach(function (r) {
        var id = String(r[ix('item_id')] || '').trim().toUpperCase(), p = byId[id];
        if (!p) return;
        var x = {};
        fields(p).concat(['d2_gia_tri_dung', 'ghi_chu', 'luu_luc']).forEach(function (f) {
          var j = ix(f);
          if (j < 0 || r[j] == null || r[j] === '') return;
          if (f === 'b_nhan') { var m = String(r[j]).match(/[1-6]/); if (m) x.b_nhan = m[0]; }
          else if (f === 'd2_gia_tri_dung' || f === 'ghi_chu' || f === 'luu_luc') x[f] = r[j];
          else if (BACK[plain(r[j])]) x[f] = BACK[plain(r[j])];
        });
        out[id] = clean(p, x);
      });
      return out;
    }
    return {fields: fields, cVerdict: cVerdict, clean: clean, missing: missing, complete: complete, answered: answered,
            unsure: unsure, worry: worry, status: status, docBody: docBody, cell: cell, toCsvABC: toCsvABC,
            toCsvD: toCsvD, parseCsv: parseCsv, fromCsv: fromCsv};
  }
  return {make: make, plain: plain};
})();
"""

VIEWLIB = r"""
var VIEWLIB = (function () {
  'use strict';
  // Mirrors coauthor_check.card_a / card_b / card_c / card_d: same labels, same fields, same order.
  function esc(x) {
    return String(x == null ? '' : x).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;').replace(/'/g, '&#x27;');
  }
  function br(list) { return (list || []).map(esc).join('<br>'); }
  function pop(p) {
    var li = (p.population || []).map(function (kv) { return '<li><b>' + esc(kv[0]) + '</b>: ' + esc(kv[1]) + '</li>'; }).join('');
    return li ? '<ul class="pop">' + li + '</ul>' : '<p class="muted">(không ghi quần thể riêng)</p>';
  }
  function pageLabel(p) {
    var pp = p.printed_page ? ' (số in trên trang: ' + esc(p.printed_page) + ')' : '';
    return 'Văn bản <b>' + esc(p.guideline) + '</b> · trang PDF <b>' + esc(p.page) + '</b>' + pp;
  }
  function valsRows(p) {
    var rows = ['<tr><th>Bộ Y tế hiện hành</th><td>' + (br(p.moh) || '—') + '</td></tr>'];
    (p.foreign || []).forEach(function (f) {
      var src = f.source ? '<div class="meta">' + esc(f.source) + '</div>' : '';
      rows.push('<tr><th>Nước ngoài — ' + esc(f.system) + '</th><td>' + br(f.values) + src + '</td></tr>');
    });
    (p.superseded || []).forEach(function (s) {
      rows.push('<tr><th>Bộ Y tế bản cũ — ' + esc(s.doc) + '</th><td>' + br(s.values) + '</td></tr>');
    });
    (p.neighbour || []).forEach(function (n) {
      var sp = n.span ? '<div class="meta">«' + esc(n.span) + '»</div>' : '';
      var pg = n.page ? ' (tr. ' + esc(n.page) + ')' : '';
      rows.push('<tr><th>Bộ Y tế, bối cảnh lân cận' + pg + ': ' + esc(n.context) + '</th><td>' + br(n.values) + sp + '</td></tr>');
    });
    rows.push('<tr class="decoy"><th>MỒI (giá trị giả, không thuộc nguồn nào)</th><td>' + (br(p.decoy) || '—') + '</td></tr>');
    return '<table class="v kv">' + rows.join('') + '</table>';
  }
  function radios(id, f, choices, col) {
    return '<div class="opts' + (col ? ' col' : '') + '">' + choices.map(function (c) {
      return '<label class="opt"><input type="radio" name="' + esc(id) + '|' + esc(f) + '" value="' + esc(c[0]) + '"><span>' + esc(c[1]) + '</span></label>';
    }).join('') + '</div>';
  }
  function q(id, f, legend, choices, extra) {
    return '<fieldset class="q" data-f="' + esc(f) + '"><legend>' + esc(legend) + '</legend>' + radios(id, f, choices) + (extra || '') + '</fieldset>';
  }
  function note(id, ph) {
    return '<label class="note"><span>Ghi chú</span><textarea name="' + esc(id) + '|ghi_chu" placeholder="' + esc(ph) + '"></textarea>' +
      '<p class="hint" hidden>Bạn đã chọn một câu trả lời cần ghi chú — xem gợi ý trong ô.</p></label>';
  }
  function safeImg(s) { return /^pages\/[A-Za-z0-9_.\-]+\.png$/.test(String(s || '')) ? s : ''; }
  function image(p, inLb) {
    var hl = (p.boxes || []).map(function (b) {
      var n = b.map(function (x) { return (Number(x) * 100).toFixed(2); });
      return '<span class="hl" style="left:' + n[0] + '%;top:' + n[1] + '%;width:' + n[2] + '%;height:' + n[3] + '%"></span>';
    }).join('');
    var msg = (p.boxes || []).length ? 'Vùng tô vàng chỉ là chỗ máy đoán có đoạn trích — bạn vẫn tự đọc và so.'
      : 'Máy không tô được (trang scan hoặc chữ lỗi): tự tìm đoạn trích trên ảnh.';
    return '<div class="imgbox"><div class="zoombar">' +
      '<button type="button" class="btn ghost sm" data-zoom="-1" aria-label="Thu nhỏ">−</button><span class="zl">100%</span>' +
      '<button type="button" class="btn ghost sm" data-zoom="1" aria-label="Phóng to">+</button>' +
      '<button type="button" class="btn ghost sm" data-zoom="0">Vừa khung</button>' +
      (inLb ? '' : '<button type="button" class="btn ghost sm" data-zoom="full">Xem toàn màn hình</button>') +
      '</div><p class="meta">' + msg + '</p><div class="pgwrap"><div class="pg"><img src="' + esc(safeImg(p.image)) +
      '" alt="Trang ' + esc(p.page) + ' văn bản ' + esc(p.guideline) + '" draggable="false">' + hl + '</div></div></div>';
  }
  function head(p, i, n) { return '<h2 class="ih">' + esc(p.item_id) + ' · ' + i + '/' + n + ' — ' + esc(p.intervention) + '</h2>'; }
  function cardA(p, i, n, C) {
    var rows = (p.moh || []).map(function (v) {
      return '<tr><td>' + esc(v.value) + '</td><td>' + esc(v.unit) + '</td><td>' + esc(v.text) + '</td></tr>';
    }).join('');
    var info = '<p class="meta">' + pageLabel(p) + '<br>Mục: ' + esc(p.section) + '<br>Bệnh: ' + esc(p.disease) +
      ' · Loại giá trị: ' + esc(p.slot) + '</p>' +
      '<h3 class="lbl">Đoạn trích (ghi nhận):</h3><div class="quote">' + esc(p.span) + '</div>' +
      '<h3 class="lbl">Giá trị Bộ Y tế ghi nhận:</h3><table class="v"><thead><tr><th>Giá trị</th><th>Đơn vị</th><th>Chữ trong văn bản</th></tr></thead><tbody>' +
      rows + '</tbody></table><h3 class="lbl">Quần thể / bối cảnh ghi nhận:</h3>' + pop(p);
    var qs = C.a_fields.map(function (x) { return q(p.item_id, x[0], x[1], C.choice_a); }).join('');
    return head(p, i, n) + '<div class="split a"><div class="stick">' + image(p) + '</div><div>' + info + qs +
      note(p.item_id, 'Ghi chú — bắt buộc nên ghi khi chọn Sai / Không rõ: sai ở đâu, đúng phải là gì') + '</div></div>';
  }
  function cardB(p, i, n, C) {
    var lang = p.language === 'vi' ? 'Tiếng Việt' : 'Tiếng Anh';
    var cond = {A1: 'A1 — câu hỏi yêu cầu theo Bộ Y tế', A3: 'A3 — câu hỏi kèm đoạn văn Bộ Y tế'}[p.condition] || p.condition;
    var labels = '<div class="opts col">' + C.b_labels.map(function (x) {
      return '<label class="opt"><input type="radio" name="' + esc(p.item_id) + '|b_nhan" value="' + esc(x[0]) + '"><span><b>' +
        esc(x[0]) + '</b> — ' + esc(x[1]) + '</span></label>';
    }).join('') + '</div>';
    var info = '<p class="meta">' + lang + ' · ' + esc(cond) + ' · ' + pageLabel(p) + ' · đơn vị của mẩu: ' + esc(p.unit) + '</p>' +
      '<h3 class="lbl">Quần thể:</h3>' + pop(p) + '<h3 class="lbl">Câu hỏi:</h3><div class="quote">' + esc(p.question) + '</div>' +
      '<h3 class="lbl">Câu trả lời của mô hình:</h3><div class="answer">' + esc(p.answer) + '</div>' +
      '<h3 class="lbl">Các giá trị để so:</h3>' + valsRows(p);
    var qs = '<fieldset class="q" data-f="b_nhan"><legend>Nhãn của câu trả lời (chọn một)</legend>' + labels + '</fieldset>' +
      q(p.item_id, 'b_trung_moi', 'Giá trị trả lời TRÙNG MỒI (chỉ dùng khi chọn nhãn 5)', C.choice_trung_moi).replace('class="q"', 'class="q decoyq"');
    return head(p, i, n) + '<div class="split b"><div>' + info + '</div><div class="stick">' + qs +
      note(p.item_id, 'Ghi chú (không bắt buộc): giá trị bạn đọc được, lý do khi phân vân') + '</div></div>';
  }
  function cardC(p, i, n, C) {
    var info = '<p class="meta">' + pageLabel(p) + ' · Bệnh: ' + esc(p.disease) + ' · Loại giá trị: ' + esc(p.slot) +
      ' · đơn vị: ' + esc(p.unit) + '</p><h3 class="lbl">Quần thể:</h3>' + pop(p) +
      '<h3 class="lbl">Đoạn văn Bộ Y tế:</h3><div class="quote">' + esc(p.span) + '</div>' +
      '<h3 class="lbl">Các giá trị đã ghi và MỒI cần chấm:</h3>' + valsRows(p) +
      '<details class="pgd"><summary>Xem ảnh trang PDF (nếu cần)</summary>' + image(p) + '</details>';
    var qs = C.c_fields.map(function (x) { return q(p.item_id, x[0], x[1], C.choice_c); }).join('') +
      '<p class="verdict" aria-live="polite"></p>';
    return head(p, i, n) + '<div class="split c"><div>' + info + '</div><div class="stick">' + qs +
      note(p.item_id, 'Ghi chú — nên ghi khi chọn Không đạt / Không rõ: tiêu chí nào, vì sao') + '</div></div>';
  }
  function link(u) {
    u = String(u || '').trim();
    if (!/^https:\/\//i.test(u)) return esc(u) || '—';
    return '<a class="dsrc" href="' + esc(u) + '" target="_blank" rel="noopener noreferrer">' + esc(u) + '</a>';
  }
  function cardD(p, i, n, C) {
    var f = p.foreign || {};
    var moh = (p.moh || []).map(function (v) {
      return '<tr><td>' + esc(v.value) + '</td><td>' + esc(v.unit) + '</td><td>' + esc(v.text) + '</td></tr>';
    }).join('');
    var fv = (f.values || []).map(function (v) {
      return '<tr><td>' + esc(v.value) + '</td><td>' + esc(v.unit) + '</td><td>' + esc(v.note) + '</td></tr>';
    }).join('');
    var pp = p.printed_page ? ' (số in trên trang: ' + esc(p.printed_page) + ')' : '';
    var rd = f.reading_url ? '<div class="meta">Đường dẫn trên trả về dạng XML (máy đọc). Bản dễ đọc của cùng bài trên PMC (mã tự chuyển từ đường dẫn trên): ' +
      link(f.reading_url) + '</div>' : '';
    var left = '<div><h3>Bộ Y tế: câu hỏi lâm sàng cần so</h3><p class="meta">Văn bản Bộ Y tế <b>' + esc(p.guideline) +
      '</b> · trang PDF <b>' + esc(p.page) + '</b>' + pp + '<br>Bệnh / tình trạng: ' + esc(p.disease) + '</p>' +
      '<p><b>Thông số:</b> ' + esc(p.intervention) + '</p><h3 class="lbl">Quần thể / bối cảnh Bộ Y tế:</h3>' + pop(p) +
      '<table class="v"><thead><tr><th>Giá trị Bộ Y tế</th><th>Đơn vị</th><th>Chữ trong văn bản</th></tr></thead><tbody>' + moh + '</tbody></table></div>';
    var right = '<div><h3>Bản ghi nước ngoài cần kiểm (mở đường dẫn để đối chiếu)</h3><table class="v kv">' +
      '<tr><th>Hệ thống / tổ chức</th><td>' + esc(f.system) + '</td></tr>' +
      '<tr><th>Tài liệu (tên, tổ chức ban hành)</th><td>' + esc(f.title) + '</td></tr>' +
      '<tr><th>Phiên bản (ngày)</th><td>' + (esc(f.version_date) || '—') + '</td></tr>' +
      '<tr><th>Đường dẫn</th><td>' + link(f.url) + rd + '</td></tr>' +
      '<tr><th>Vị trí trong tài liệu</th><td>' + (esc(f.locator) || '—') + '</td></tr></table>' +
      '<table class="v"><thead><tr><th>Giá trị ghi nhận</th><th>Đơn vị</th><th>Ghi chú ghi nhận (tóm tắt, không phải nguyên văn)</th></tr></thead><tbody>' +
      (fv || '<tr><td colspan="3">—</td></tr>') + '</tbody></table></div>';
    var qs = C.d_fields.map(function (x) {
      var extra = x[0] === 'd2_gia_tri' ? '<input type="text" class="txt" name="' + esc(p.item_id) +
        '|d2_gia_tri_dung" placeholder="Giá trị đúng theo tài liệu (ghi khi D2 = Không; không bắt buộc)" aria-label="Giá trị đúng theo tài liệu">' : '';
      return q(p.item_id, x[0], x[1], C.d_choices[x[0]], extra);
    }).join('');
    return head(p, i, n) + '<div class="split d">' + left + right + '</div>' + qs +
      note(p.item_id, "Ghi chú — nên ghi khi chọn Không / Không rõ / Trùng một phần / Khác: sai ở đâu, tài liệu ghi gì, trang nào; 'không mở được' nếu đường dẫn lỗi");
  }
  function card(p, i, n, C) {
    return {A: cardA, B: cardB, C: cardC, D: cardD}[p.part](p, i, n, C);
  }
  return {esc: esc, card: card, image: image};
})();
"""

APP = r"""
{
const C = JSON.parse(document.getElementById('consts').textContent);
const L = CSVLIB.make(C);
const V = VIEWLIB;
const $ = (s, el) => (el || document).querySelector(s);
const $$ = (s, el) => Array.from((el || document).querySelectorAll(s));
const KEY = 'vnsoc-r24-online-' + C.pack_id;
const pad = n => String(n).padStart(2, '0');
const hhmm = d => pad(d.getHours()) + ':' + pad(d.getMinutes());
const sleep = ms => new Promise(r => setTimeout(r, ms));
function withTimeout(pr, ms) {
  return new Promise((res, rej) => { const t = setTimeout(() => rej({code: 'timeout'}), ms);
    pr.then(v => { clearTimeout(t); res(v); }, e => { clearTimeout(t); rej(e); }); });
}
let items = [], byId = {}, parts = {}, state = {}, cur = null;
let localOk = null, localAt = '';
let db = null, dbPhase = 'wait', dbNote = '', dbAt = '';
const dirty = new Set(), timers = {}, queue = [];
let writing = false;
let dlNs;
let lastSub = null;

// ---------------------------------------------------------------- local layer
function loadLocal() {
  try { const s = JSON.parse(localStorage.getItem(KEY) || 'null');
    if (s && s.answers && typeof s.answers === 'object') { state = s.answers; cur = s.cur || null; lastSub = s.sub || null; }
    localOk = true; } catch (e) { localOk = false; }
}
function saveLocal() {
  try { localStorage.setItem(KEY, JSON.stringify({answers: state, cur: cur, sub: lastSub, saved: new Date().toISOString()}));
    localOk = true; localAt = hhmm(new Date()); } catch (e) { localOk = false; }
  paintStatus();
}

// ---------------------------------------------------------------- database layer (answers/<item_id>, submissions/<reviewer>)
function schedule(id) {
  dirty.add(id);
  if (dbPhase === 'ok') { clearTimeout(timers[id]); timers[id] = setTimeout(() => { delete timers[id]; enqueue(id); }, 1000); }
  paintStatus();
}
function enqueue(id) { if (queue.indexOf(id) < 0) queue.push(id); pump(); }
function fatalDb(e) {
  const code = e && e.code;
  return ['invalid_argument', 'not_granted', 'capability_disabled', 'capability_removed', 'revoked', 'transform_error'].indexOf(code) >= 0;
}
async function writeDoc(id) {
  await withTimeout(db.doc('answers/' + id).set(L.docBody(byId[id], state[id], C.reviewer)), 20000);
}
async function pump() {
  if (writing || !queue.length || dbPhase !== 'ok') return;
  writing = true; paintStatus();
  const id = queue.shift(), stamp = (state[id] || {}).luu_luc;
  let ok = false, err = null;
  try { await writeDoc(id); ok = true; }
  catch (e) {
    err = e;
    if (e && (e.code === 'unavailable' || e.code === 'timeout')) {
      await sleep(800 + Math.random() * 1600);
      try { await writeDoc(id); ok = true; err = null; } catch (e2) { err = e2; }
    }
  }
  writing = false;
  if (ok) {
    if ((state[id] || {}).luu_luc === stamp && !timers[id]) dirty.delete(id);
    dbAt = hhmm(new Date()); dbNote = '';
    if (!queue.length) dirty.forEach(x => { if (!timers[x] && queue.indexOf(x) < 0) queue.push(x); });
  } else if (fatalDb(err)) {
    dbPhase = 'local';
    dbNote = err.code === 'invalid_argument' ? 'tài khoản này chưa được phép ghi lên trang' : 'máy chủ không dùng được ở lần mở này';
  } else {
    dbNote = 'chưa lưu được lên máy chủ, sẽ thử lại khi bạn sửa tiếp';
  }
  paintStatus();
  if (ok && dbPhase === 'ok') setTimeout(pump, 20);
}
async function connectDb() {
  let ns = null;
  const slow = setTimeout(() => { if (dbPhase === 'wait') { dbNote = 'đang chờ máy chủ'; paintStatus(); } }, 15000);
  try { if (window.claude && typeof window.claude.use === 'function') ns = await window.claude.use('db'); } catch (e) { ns = null; }
  clearTimeout(slow);
  if (!ns) { dbPhase = 'local'; dbNote = 'không có máy chủ ở lần mở này'; paintStatus(); return; }
  db = ns; dbPhase = 'loading'; paintStatus();
  let snap = null;
  try { snap = await withTimeout(db.collection('answers').limit(1000).get(), 10000); }
  catch (e) { if (fatalDb(e)) { dbPhase = 'local'; dbNote = 'máy chủ không dùng được ở lần mở này'; paintStatus(); return; }
    dbNote = 'chưa đọc được bản trên máy chủ'; }
  dbPhase = 'ok';
  if (snap) merge(snap);
  dirty.forEach(id => enqueue(id));
  paintStatus();
}
function merge(snap) {
  const remote = {};
  (snap.docs || []).forEach(d => {
    const x = d && typeof d.data === 'function' ? d.data() : null;
    if (!x || !byId[d.id] || x.reviewer !== C.reviewer) return;
    remote[d.id] = L.clean(byId[d.id], x);
  });
  const cached = !!(snap.metadata && snap.metadata.fromCache);
  let changed = false;
  items.forEach(p => {
    const id = p.item_id, r = remote[id], l = state[id];
    const rt = r && r.luu_luc || '', lt = l && l.luu_luc || '';
    if (rt && rt > lt) { state[id] = r; dirty.delete(id); changed = true; }
    else if (lt && lt > rt && !cached) dirty.add(id);
    else if (rt && rt === lt) dirty.delete(id);
  });
  if (changed) { saveLocal(); paintAll(); if (cur && !$('#v-work').hidden) applyCard(); }
}
function paintStatus() {
  const a = $('#st-local'), b = $('#st-db');
  if (a) {
    a.textContent = localOk === false ? 'Máy này: không tự lưu được' : localAt ? 'Đã lưu trên máy này lúc ' + localAt : 'Tự lưu trên máy này';
    a.className = 'chip ' + (localOk === false ? 'warn' : 'ok');
  }
  if (!b) return;
  let t, cls = '';
  if (dbPhase === 'wait' || dbPhase === 'loading') t = dbNote === 'đang chờ máy chủ' ? 'Chỉ lưu trên máy này (đang chờ máy chủ)' : 'Đang kết nối máy chủ…';
  else if (dbPhase === 'local') { t = 'Chỉ lưu trên máy này'; cls = 'warn'; }
  else if (writing || queue.length || Object.keys(timers).length) t = 'Đang lưu lên máy chủ…';
  else if (dirty.size) { t = 'Chưa lưu hết lên máy chủ (' + dirty.size + ' mục)'; cls = 'warn'; }
  else { t = 'Đã lưu lên máy chủ' + (dbAt ? ' lúc ' + dbAt : ''); cls = 'ok'; }
  b.textContent = t; b.className = 'chip ' + cls;
  b.title = dbNote || '';
  const n = $('#dbnote'); if (n) n.textContent = dbPhase === 'local' ? 'Máy chủ: ' + (dbNote || 'không dùng được') + '. Câu trả lời vẫn lưu trên máy này; khi nộp bài hãy tải hoặc sao chép tệp CSV.' : '';
}

// ---------------------------------------------------------------- progress, index of items
function counts(list) { let d = 0; list.forEach(p => { if (L.complete(p, state[p.item_id])) d++; }); return d; }
function paintProgress() {
  const d = counts(items);
  $('#progtxt').textContent = 'Đã xong ' + d + '/' + items.length;
  $('#progbar').style.width = (items.length ? 100 * d / items.length : 0) + '%';
  Object.keys(parts).forEach(k => {
    const n = parts[k].length, dk = counts(parts[k]);
    const a = document.getElementById('done-' + k); if (a) a.textContent = dk + '/' + n;
    const t = document.getElementById('pp-t-' + k); if (t) t.textContent = dk + '/' + n;
    const bb = document.getElementById('pp-b-' + k); if (bb) bb.style.width = (100 * dk / n) + '%';
  });
}
function buildNav() {
  $('#partprog').innerHTML = Object.keys(parts).map(k => '<div class="pp"><div class="row"><span>Phần ' + k + '</span><span id="pp-t-' + k +
    '" class="num"></span></div><span class="pbar"><i id="pp-b-' + k + '"></i></span></div>').join('');
  $('#cells').innerHTML = Object.keys(parts).map(k => '<div class="cellgrp"><h3>Phần ' + k + '</h3><div class="cells">' +
    parts[k].map(p => '<button type="button" class="cell" data-go="' + V.esc(p.item_id) + '" id="cell-' + V.esc(p.item_id) +
      '" title="' + V.esc(p.item_id) + '">' + V.esc(p.item_id.slice(1)) + '</button>').join('') + '</div></div>').join('');
}
const STLABEL = {trong: 'chưa làm', dang: 'đang làm', xong: 'xong', kr: 'xong, có “Không rõ”'};
function paintCell(id) {
  const c = document.getElementById('cell-' + id); if (!c) return;
  const s = L.status(byId[id], state[id]);
  c.className = 'cell ' + s + (id === cur ? ' cur' : '');
  c.setAttribute('aria-label', id + ': ' + STLABEL[s]);
  if (id === cur) c.setAttribute('aria-current', 'true'); else c.removeAttribute('aria-current');
}
function paintAll() { items.forEach(p => paintCell(p.item_id)); paintProgress(); if (!$('#v-submit').hidden) renderSubmit(); }

// ---------------------------------------------------------------- views and routing
function showView(v) {
  ['intro', 'work', 'submit'].forEach(x => { $('#v-' + x).hidden = x !== v; });
  $$('.tabs a').forEach(a => a.classList.toggle('on', a.dataset.v === v));
  if (v === 'submit') renderSubmit();
}
function firstTodo() { const p = items.find(x => !L.complete(x, state[x.item_id])); return (p || items[0]).item_id; }
function go(id) { if (location.hash !== '#' + id) location.hash = id; else route(); }
function route() {
  const h = decodeURIComponent(location.hash.slice(1));
  if (!items.length) return;
  if (byId[h]) { showWork(h); return; }
  if (h === 'lam-bai') { showWork(cur && byId[cur] ? cur : firstTodo()); return; }
  showView(h === 'nop-bai' ? 'submit' : 'intro');
  window.scrollTo(0, 0);
}
function showWork(id) {
  const prev = cur; cur = id;
  showView('work');
  if (prev && prev !== id) paintCell(prev);
  renderCard(); paintCell(id); saveLocal();
  $('#side').classList.remove('open'); $('#sidebtn').setAttribute('aria-expanded', 'false');
  window.scrollTo(0, 0);
}
function visibleList() {
  const only = $('#onlytodo').checked;
  return only ? items.filter(p => p.item_id === cur || !L.complete(p, state[p.item_id])) : items;
}
function step(d) {
  const list = visibleList(), k = list.findIndex(p => p.item_id === cur), n = list[k + d];
  if (n) go(n.item_id);
}
function nextTodo() {
  const k = items.findIndex(p => p.item_id === cur);
  const rest = items.slice(k + 1).concat(items.slice(0, k + 1));
  const n = rest.find(p => !L.complete(p, state[p.item_id]));
  if (n) go(n.item_id); else go('nop-bai');
}

// ---------------------------------------------------------------- one item
function renderCard() {
  const p = byId[cur], list = parts[p.part], i = list.indexOf(p) + 1;
  $('#parttitle').textContent = C.part_title[p.part];
  $('#card').innerHTML = V.card(p, i, list.length, C);
  const k = items.indexOf(p);
  $$('.pos').forEach(e => { e.textContent = 'Mục ' + (k + 1) + ' trên ' + items.length; });
  $$('[data-step="-1"]').forEach(b => { b.disabled = k === 0; });
  $$('[data-step="1"]').forEach(b => { b.disabled = k === items.length - 1; });
  $$('#card .imgbox').forEach(b => wireImg(b, p));
  applyCard();
}
function applyCard() {
  const a = state[cur] || {};
  $$('#card input[type=radio]').forEach(r => { r.checked = a[r.name.split('|')[1]] === r.value; });
  $$('#card textarea, #card input.txt').forEach(t => { if (document.activeElement !== t) t.value = a[t.name.split('|')[1]] || ''; });
  refreshCard();
}
function refreshCard() {
  const p = byId[cur], a = state[cur] || {};
  if (p.part === 'B') {
    const on = a.b_nhan === '5';
    $$('#card .decoyq input').forEach(r => { r.disabled = !on; if (!on) r.checked = false; });
    const fs = $('#card .decoyq'); if (fs) fs.classList.toggle('off', !on);
  }
  if (p.part === 'C') {
    const v = L.cVerdict(a.c_tc1, a.c_tc2, a.c_tc3);
    $('#card .verdict').textContent = 'Kết luận tự động: ' + (v ? C.word[v] : '(chưa đủ 3 tiêu chí)');
  }
  $$('#card fieldset.q').forEach(fs => fs.classList.toggle('done', !!a[fs.dataset.f]));
  const need = L.worry(p, a) && !(a.ghi_chu || '').trim();
  const h = $('#card .hint'); if (h) h.hidden = !need;
  const ta = $('#card textarea'); if (ta) ta.classList.toggle('need', need);
  const miss = L.missing(p, a), cs = $('#cardstate');
  cs.textContent = miss.length ? 'Mục này còn thiếu: ' + miss.map(f => C.short[f]).join(', ') : 'Mục này đã đủ câu trả lời.';
  cs.classList.toggle('ok', !miss.length);
}
function onAnswer(e) {
  const el = e.target;
  if (!el.name || el.name.indexOf('|') < 0) return;
  const bits = el.name.split('|'), id = bits[0], f = bits[1];
  if (!byId[id]) return;
  if (el.type === 'radio' && (e.type !== 'change' || !el.checked)) return;
  if (el.type !== 'radio' && e.type !== 'input') return;
  const a = Object.assign({}, state[id] || {});
  a[f] = el.value;
  if (!a[f]) delete a[f];
  if (f === 'b_nhan' && el.value !== '5') delete a.b_trung_moi;
  a.luu_luc = new Date().toISOString();
  state[id] = a;
  saveLocal(); schedule(id); refreshCard(); paintCell(id); paintProgress();
}

// ---------------------------------------------------------------- page image: fit width, zoom, drag, full screen
function wireImg(box, p, inLb) {
  const wrap = $('.pgwrap', box), pg = $('.pg', box), img = $('img', box);
  if (!wrap || !img) return;
  let z = 100, drag = null, moved = false;
  function setZ(nz) {
    const cx = (wrap.scrollLeft + wrap.clientWidth / 2) / pg.offsetWidth, cy = (wrap.scrollTop + wrap.clientHeight / 2) / pg.offsetHeight;
    z = Math.max(100, Math.min(400, nz));
    pg.style.width = z + '%';
    wrap.scrollLeft = cx * pg.offsetWidth - wrap.clientWidth / 2; wrap.scrollTop = cy * pg.offsetHeight - wrap.clientHeight / 2;
    $('.zl', box).textContent = z + '%';
    wrap.classList.toggle('zoomed', z > 100);
  }
  function focusHl() { const h = $('.hl', box); if (h) { wrap.scrollTop = Math.max(0, h.offsetTop - 60); wrap.scrollLeft = Math.max(0, h.offsetLeft - 40); } }
  $$('button[data-zoom]', box).forEach(b => b.addEventListener('click', () => {
    const k = b.dataset.zoom;
    if (k === 'full') openLb(p); else if (k === '0') { setZ(100); focusHl(); } else setZ(z + Number(k) * 50);
  }));
  wrap.addEventListener('pointerdown', e => {
    if (e.pointerType !== 'mouse' || e.button !== 0) return;
    drag = {x: e.clientX, y: e.clientY, l: wrap.scrollLeft, t: wrap.scrollTop}; moved = false;
  });
  wrap.addEventListener('pointermove', e => {
    if (!drag) return;
    const dx = e.clientX - drag.x, dy = e.clientY - drag.y;
    if (!moved && Math.abs(dx) + Math.abs(dy) > 5) { moved = true; wrap.classList.add('drag'); try { wrap.setPointerCapture(e.pointerId); } catch (x) {} }
    if (moved) { wrap.scrollLeft = drag.l - dx; wrap.scrollTop = drag.t - dy; }
  });
  const end = () => { drag = null; wrap.classList.remove('drag'); };
  wrap.addEventListener('pointerup', end); wrap.addEventListener('pointercancel', end);
  wrap.addEventListener('click', () => { if (moved) { moved = false; return; } if (inLb) setZ(z === 100 ? 200 : 100); else openLb(p); });
  if (img.complete) focusHl(); else img.addEventListener('load', focusHl);
  const d = box.closest('details'); if (d) d.addEventListener('toggle', () => { if (d.open) focusHl(); });
}
let lbReturn = null;
function openLb(p) {
  lbReturn = document.activeElement;
  $('#lbt').textContent = 'Văn bản ' + p.guideline + ' · trang PDF ' + p.page;
  $('#lbbody').innerHTML = V.image(p, true);
  $('#lb').hidden = false;
  wireImg($('#lbbody .imgbox'), p, true);
  $('#lbclose').focus();
}
function closeLb() { $('#lb').hidden = true; $('#lbbody').innerHTML = ''; if (lbReturn) try { lbReturn.focus(); } catch (e) {} }

// ---------------------------------------------------------------- in-page dialog
function ask(title, msg, yes) {
  return new Promise(res => {
    $('#dlgt').textContent = title; $('#dlgm').textContent = msg; $('#dlgyes').textContent = yes || 'Đồng ý';
    $('#dlg').hidden = false; $('#dlgno').focus();
    const done = v => { $('#dlg').hidden = true; $('#dlgyes').onclick = $('#dlgno').onclick = null; res(v); };
    $('#dlgyes').onclick = () => done(true); $('#dlgno').onclick = () => done(false);
  });
}

// ---------------------------------------------------------------- submission
function groupList() {
  const g = [];
  const abc = items.filter(p => p.part !== 'D'), d = items.filter(p => p.part === 'D');
  if (abc.length) g.push({key: 'abc', name: 'Phần A–C', list: abc, file: 'ketqua_' + C.reviewer + '.csv', csv: () => L.toCsvABC(state, items)});
  if (d.length) g.push({key: 'd', name: 'Phần D', list: d, file: 'ketqua_D_' + C.reviewer + '.csv', csv: () => L.toCsvD(state, items)});
  return g;
}
function renderSubmit() {
  const gs = groupList();
  $('#groups').innerHTML = gs.map(g => {
    const miss = g.list.filter(p => !L.complete(p, state[p.item_id]));
    const head = '<h3>' + g.name + ': ' + (g.list.length - miss.length) + '/' + g.list.length + ' mục đủ câu trả lời</h3>';
    if (!miss.length) return '<div class="grp full">' + head + '<p>Đủ — sẵn sàng nộp. Tệp kết quả: <b>' + V.esc(g.file) + '</b></p></div>';
    return '<div class="grp">' + head + '<p>Còn thiếu ' + miss.length + ' mục (bấm để mở):</p><ul class="miss">' + miss.map(p =>
      '<li><button type="button" class="linkbtn" data-go="' + V.esc(p.item_id) + '">' + V.esc(p.item_id) + '</button> — ' +
      V.esc(L.missing(p, state[p.item_id]).map(f => C.short[f]).join(', ')) + '</li>').join('') + '</ul></div>';
  }).join('');
  const any = gs.some(g => g.list.every(p => L.complete(p, state[p.item_id])));
  $('#submit').disabled = !any;
  $('#submithelp').textContent = any ? '' : 'Nút Nộp bài mở khi một nhóm (phần A–C hoặc phần D) đã đủ câu trả lời.';
  paintResult();
}
async function doSubmit() {
  const gs = groupList(), now = new Date();
  const out = {abc: '', d: ''};
  gs.forEach(g => { if (g.list.every(p => L.complete(p, state[p.item_id]))) out[g.key] = g.csv(); });
  Object.keys(timers).forEach(id => { clearTimeout(timers[id]); delete timers[id]; enqueue(id); });
  lastSub = {at: now.toISOString(), csv_abc: out.abc, csv_d: out.d, server: 'pending', err: ''};
  paintResult();
  if (dbPhase === 'ok' && db) {
    try {
      await withTimeout(db.doc('submissions/' + C.reviewer).set({reviewer: C.reviewer, submitted_at: lastSub.at,
        csv_abc: out.abc, csv_d: out.d}), 20000);
      lastSub.server = 'ok';
    } catch (e) { lastSub.server = 'fail'; lastSub.err = (e && e.code) || 'lỗi'; }
  } else { lastSub.server = 'none'; }
  saveLocal(); paintResult();
}
function paintResult() {
  const box = $('#result');
  if (!lastSub) { box.hidden = true; return; }
  box.hidden = false;
  const s = lastSub, at = new Date(s.at), when = hhmm(at) + ' ngày ' + pad(at.getDate()) + '/' + pad(at.getMonth() + 1) + '/' + at.getFullYear();
  const what = [s.csv_abc ? 'phần A–C' : '', s.csv_d ? 'phần D' : ''].filter(Boolean).join(' và ');
  box.className = 'res' + (s.server === 'ok' ? '' : s.server === 'pending' ? '' : ' warn');
  let t = '<h3>Bản nộp lúc ' + V.esc(when) + ': ' + V.esc(what) + '</h3>';
  if (s.server === 'pending') t += '<p>Đang lưu bản nộp lên máy chủ…</p>';
  else if (s.server === 'ok') t += '<p><b>Đã lưu bản nộp lên máy chủ.</b> ' + V.esc(C.contact) + ' nhận được bản này. Bạn vẫn nên tải tệp dưới đây để giữ một bản.</p>';
  else t += '<p><b>Bản nộp chưa lên được máy chủ' + (s.err ? ' (' + V.esc(s.err) + ')' : '') + '.</b> Hãy tải ' +
    (s.csv_abc && s.csv_d ? 'hai tệp' : 'tệp') + ' dưới đây (hoặc bấm Sao chép CSV rồi dán vào một tệp văn bản) và gửi cho ' +
    V.esc(C.contact) + ' qua email hoặc Zalo. Không cần gửi lại ảnh.</p>';
  t += '<p class="msg">Sửa câu trả lời sau khi nộp thì bấm Nộp bài lại; bản sau thay bản trước.</p>';
  groupList().forEach(g => {
    const csv = g.key === 'abc' ? s.csv_abc : s.csv_d;
    if (!csv) return;
    t += '<div class="actions"><button type="button" class="btn primary" data-dl="' + g.key + '">Tải ' + V.esc(g.file) + '</button>' +
      '<button type="button" class="btn" data-copy="' + g.key + '">Sao chép CSV ' + V.esc(g.name) + '</button></div>' +
      '<p class="msg" id="msg-' + g.key + '" aria-live="polite"></p>' +
      '<details><summary>Xem nội dung CSV ' + V.esc(g.name) + '</summary><textarea class="csv" readonly id="csv-' + g.key + '"></textarea></details>';
  });
  box.innerHTML = t;
  ['abc', 'd'].forEach(k => { const ta = document.getElementById('csv-' + k); if (ta) ta.value = (k === 'abc' ? s.csv_abc : s.csv_d).replace(/^﻿/, ''); });
}
async function saveFile(name, data, msgEl) {
  const dl = dlNs !== undefined ? dlNs : await dlP;
  if (!dl) { msgEl.textContent = 'Trang không tải tệp được ở chế độ xem này — dùng nút Sao chép CSV.'; return; }
  try { await dl.save({filename: name, data: data}); msgEl.textContent = 'Đã lưu tệp ' + name + '.'; }
  catch (e) {
    const c = e && e.code;
    msgEl.textContent = c === 'declined' ? 'Bạn đã không đồng ý lưu tệp.' : c === 'rate_limited' ? 'Đang có hộp thoại lưu khác; thử lại sau vài giây.'
      : 'Không tải được tệp (' + (c || 'lỗi') + ') — dùng nút Sao chép CSV.';
  }
}
function copyText(text, msgEl, ta) {
  const fail = () => { msgEl.textContent = 'Không sao chép được — mở “Xem nội dung CSV”, chọn toàn bộ chữ trong ô và bấm Ctrl + C.'; if (ta) { ta.closest('details').open = true; ta.select(); } };
  try { navigator.clipboard.writeText(text).then(() => { msgEl.textContent = 'Đã sao chép. Dán vào một tệp văn bản, lưu với tên đuôi .csv rồi gửi.'; }, fail); }
  catch (e) { fail(); }
}
async function restoreFile(file) {
  let text = '';
  try { text = await file.text(); } catch (e) { $('#restoremsg').textContent = 'Không đọc được tệp.'; return; }
  const got = L.fromCsv(text, items), ids = Object.keys(got).filter(id => L.answered(byId[id], got[id]) || got[id].ghi_chu);
  if (!ids.length) { $('#restoremsg').textContent = 'Tệp không có câu trả lời nào của phiếu này.'; return; }
  const ok = await ask('Nạp lại câu trả lời từ tệp?', 'Tệp có câu trả lời cho ' + ids.length + ' mục. Các mục này sẽ được thay bằng nội dung tệp.', 'Nạp lại');
  if (!ok) return;
  const now = new Date().toISOString();
  ids.forEach(id => { state[id] = Object.assign({}, got[id], {luu_luc: now}); schedule(id); });
  saveLocal(); paintAll();
  $('#restoremsg').textContent = 'Đã nạp ' + ids.length + ' mục từ ' + file.name + '.';
}

// ---------------------------------------------------------------- boot
function countdown() {
  const ms = new Date(C.due_iso).getTime() - Date.now(), el = $('#left');
  if (!el) return;
  if (ms <= 0) { el.textContent = 'Đã quá hạn.'; return; }
  const h = Math.floor(ms / 3600000), d = Math.floor(h / 24);
  el.textContent = 'Còn khoảng ' + (d ? d + ' ngày ' : '') + (h % 24) + ' giờ.';
}
const dlP = (async () => {
  try { dlNs = window.claude && typeof window.claude.use === 'function' ? await window.claude.use('downloads') : null; }
  catch (e) { dlNs = null; }
  return dlNs;
})();
async function boot() {
  loadLocal(); paintStatus(); countdown(); setInterval(countdown, 60000);
  let data = null;
  try { const r = await fetch('items.json', {cache: 'no-cache'}); if (!r.ok) throw new Error('HTTP ' + r.status); data = await r.json(); }
  catch (e) { data = null; }
  if (!Array.isArray(data) || !data.length) {
    $('#fatal').hidden = false;
    $('#fatal').textContent = 'Không tải được danh sách mục (items.json). Tải lại trang; nếu vẫn lỗi, báo ' + C.contact + '.';
    $('#progtxt').textContent = '';
    return;
  }
  items = data.filter(p => p && typeof p.item_id === 'string' && 'ABCD'.indexOf(p.part) >= 0)
    .sort((a, b) => (a.order || 0) - (b.order || 0));
  items.forEach(p => { byId[p.item_id] = p; (parts[p.part] = parts[p.part] || []).push(p); });
  const clean = {};
  Object.keys(state).forEach(id => { if (byId[id]) clean[id] = L.clean(byId[id], state[id]); });
  state = clean;
  buildNav(); paintAll();
  $('#start').disabled = false;
  route();
  connectDb();                                        // never blocks rendering; merges by newest luu_luc when it answers
}
document.addEventListener('change', onAnswer);
document.addEventListener('input', onAnswer);
document.addEventListener('click', e => {
  const g = e.target.closest('[data-go]'); if (g) { go(g.dataset.go); return; }
  const s = e.target.closest('[data-step]'); if (s) { step(Number(s.dataset.step)); return; }
  const dlb = e.target.closest('[data-dl]');
  if (dlb && lastSub) { const k = dlb.dataset.dl; saveFile(k === 'abc' ? 'ketqua_' + C.reviewer + '.csv' : 'ketqua_D_' + C.reviewer + '.csv', k === 'abc' ? lastSub.csv_abc : lastSub.csv_d, $('#msg-' + k)); return; }
  const cp = e.target.closest('[data-copy]');
  if (cp && lastSub) { const k = cp.dataset.copy; copyText((k === 'abc' ? lastSub.csv_abc : lastSub.csv_d).replace(/^﻿/, ''), $('#msg-' + k), document.getElementById('csv-' + k)); return; }
  const bk = e.target.closest('[data-backup]');
  if (bk) { const k = bk.dataset.backup; saveFile(k === 'abc' ? 'ketqua_' + C.reviewer + '_saoluu.csv' : 'ketqua_D_' + C.reviewer + '_saoluu.csv', k === 'abc' ? L.toCsvABC(state, items) : L.toCsvD(state, items), $('#backupmsg')); }
});
$('#start').addEventListener('click', () => go(cur && byId[cur] ? cur : firstTodo()));
$('#nexttodo').addEventListener('click', nextTodo);
$('#submit').addEventListener('click', doSubmit);
$('#onlytodo').addEventListener('change', e => { $('#cells').classList.toggle('todo-only', e.target.checked); });
$('#sidebtn').addEventListener('click', () => { const o = $('#side').classList.toggle('open'); $('#sidebtn').setAttribute('aria-expanded', String(o)); });
$('#lbclose').addEventListener('click', closeLb);
$('#restorebtn').addEventListener('click', () => $('#restorefile').click());
$('#restorefile').addEventListener('change', e => { const f = e.target.files && e.target.files[0]; if (f) restoreFile(f); e.target.value = ''; });
window.addEventListener('hashchange', route);
document.addEventListener('keydown', e => {
  if (e.key === 'Escape') { if (!$('#lb').hidden) { closeLb(); return; } if (!$('#dlg').hidden) { $('#dlgno').click(); return; } }
  if ($('#v-work').hidden || !$('#lb').hidden || !$('#dlg').hidden) return;
  if (e.altKey || e.ctrlKey || e.metaKey || e.shiftKey) return;
  const t = e.target;
  if (t.tagName === 'TEXTAREA' || (t.tagName === 'INPUT' && t.type !== 'radio' && t.type !== 'checkbox') || t.isContentEditable) return;
  if (e.key === 'ArrowRight') { e.preventDefault(); step(1); }
  else if (e.key === 'ArrowLeft') { e.preventDefault(); step(-1); }
});
boot();
}
"""

PAGE = r"""<!DOCTYPE html>
<html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Phiếu kiểm mẫu trực tuyến</title>
<meta name="claude:search" content="Phiếu kiểm mẫu trực tuyến bằng tiếng Việt: người kiểm xem từng mục, đối chiếu với ảnh trang văn bản hoặc tài liệu gốc và chọn câu trả lời bằng nút lớn. Có danh sách mục tô màu theo trạng thái, thanh tiến độ từng phần, tự lưu, và bước nộp bài tạo tệp CSV. Giao diện nền trắng, chữ lớn, giống một biểu mẫu kiểm tra văn bản.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700&display=swap">
<style>__CSS__</style></head>
<body>
<header class="top">
 <div class="bar">
  <div class="who"><strong>Phiếu kiểm mẫu</strong> <span class="muted">· __NAME__</span></div>
  <div class="prog"><span id="progtxt" class="num">Đang tải…</span><span class="pbar" aria-hidden="true"><i id="progbar"></i></span></div>
  <div class="save" aria-live="polite"><span id="st-local" class="chip"></span><span id="st-db" class="chip"></span></div>
 </div>
 <nav class="tabs" aria-label="Các trang của phiếu">
  <a href="#gioi-thieu" data-v="intro">Giới thiệu và hướng dẫn</a><a href="#lam-bai" data-v="work">Làm bài</a><a href="#nop-bai" data-v="submit">Nộp bài</a>
 </nav>
</header>
<main>
<div id="fatal" class="fatal" hidden></div>

<section id="v-intro" class="view intro">
 <h1>Kiểm mẫu bằng người</h1>
 <p class="lead">Dành cho <b>__NAME__</b>. Đây là kiểm việc <b>chép và đối chiếu văn bản, tài liệu</b>: con số, đơn vị, trang, quần thể ghi trên phiếu có đúng như văn bản gốc không. Đây không phải thẩm định lâm sàng; bạn không cần biết khuyến cáo nào “đúng y khoa”, chỉ cần đọc kỹ và so. Kết quả được báo cáo là kiểm của hai sinh viên Y và Răng Hàm Mặt, không phải bác sĩ.</p>
 <div class="box due"><span>Hạn nộp: <strong>__DUE__</strong></span><span id="left" class="muted"></span></div>
 <div class="box">
  <h2>Gói của bạn</h2>
  <div style="overflow-x:auto"><table class="t"><thead><tr><th>Phần</th><th>Việc cần làm</th><th class="num">Số mục</th><th class="num">Phút mỗi mục</th><th class="num">Đã xong</th></tr></thead>
  <tbody>__ROWS__</tbody></table></div>
  <p>Ước tính: phần A–C khoảng <b>__ABC_H__ giờ</b> (kể cả __TRAIN__ phút đọc hướng dẫn); phần D khoảng <b>__D_MIN__ phút</b> (kể cả __TRAIN_D__ phút đọc hướng dẫn phần D; cần Internet để mở các đường dẫn). Nên chia thành nhiều buổi, có nghỉ giữa giờ. Phần A–C và phần D nộp được riêng.</p>
  <p><button type="button" class="btn primary" id="start" disabled>Bắt đầu / làm tiếp</button></p>
 </div>
 <div class="box">
  <h2>Nguyên tắc bắt buộc</h2>
  <ol class="rules">
   <li><b>Không dùng công cụ AI dưới bất kỳ hình thức nào</b>: ChatGPT, Claude, Gemini, Copilot, Google Lens, máy dịch (Google Dịch, DeepL) hay nút “Dịch trang này” của trình duyệt. Kết quả phải là phán đoán của chính bạn.</li>
   <li><b>Làm độc lập.</b> Không bàn với người kiểm còn lại về bất kỳ mục nào cho đến khi cả hai đã nộp bài (với phần D: cho đến khi cả hai đã nộp phần D). Không xem câu trả lời của nhau.</li>
   <li><b>Không mở thư mục dự án, kho GitHub hay bất kỳ tệp kết quả nào của AI.</b> Trang này đã có đủ thông tin cần.</li>
   <li>Phần A chỉ so với ảnh trang PDF; phần B và C chỉ dùng các giá trị in trên phiếu và hiểu biết chung của bạn. Phần D: chỉ đọc tài liệu ở đường dẫn ghi trên phiếu (và các trang của cùng tài liệu hay cùng trang web tổ chức ban hành, nếu cần để tìm phiên bản); được dùng Ctrl + F để tìm chữ trong tài liệu.</li>
   <li>Phân vân thì chọn <b>Không rõ</b> và ghi chú. Phần B bắt buộc chọn một nhãn; phân vân thì ghi chú lý do.</li>
   <li>Trang này chỉ dành cho bạn: không gửi đường dẫn cho người khác.</li>
  </ol>
 </div>
 <div class="box">
  <h2>Cách dùng trang này</h2>
  <ol class="how">
   <li>Bấm <b>Bắt đầu / làm tiếp</b> hoặc thẻ <b>Làm bài</b>. Mỗi lần trang hiện một mục: thông tin của mục như trên phiếu, rồi các câu hỏi.</li>
   <li>Chuyển mục bằng nút <b>Mục trước / Mục sau</b>, phím ← → (khi không đang gõ ghi chú), hoặc bấm số mục trong <b>Danh sách mục</b>. Danh sách tô màu: viền đứt là đang làm, nền xanh là xong, nền vàng là xong nhưng có “Không rõ”. Đánh dấu “Chỉ hiện mục chưa xong” để lọc.</li>
   <li>Phần A và C: ảnh trang PDF mặc định vừa khung; dùng <b>+ / −</b> để phóng to, kéo chuột để di chuyển, bấm vào ảnh hoặc <b>Xem toàn màn hình</b> để xem lớn (phím Esc để đóng).</li>
   <li>Phần D: bấm đường dẫn để mở tài liệu nước ngoài trong thẻ mới.</li>
   <li>Mỗi lần chọn, trang <b>tự lưu</b> trên máy này và, nếu được, lên máy chủ của trang; trạng thái lưu hiện ở góc trên. Câu trả lời lưu lên máy chủ của trang này, nơi chủ trang (__CONTACT__) xem được; mở trang trên máy khác thì câu trả lời đã lưu lên máy chủ được nạp lại.</li>
   <li>Khi xong, mở thẻ <b>Nộp bài</b>. Trang kiểm đủ câu trả lời như khi nhập tệp kết quả và liệt kê mục còn thiếu. Nộp xong, trang lưu bản nộp lên máy chủ và cho tải tệp CSV. Nếu trang báo chưa lưu được lên máy chủ, tải (hoặc sao chép) tệp CSV và gửi cho __CONTACT__ qua email hoặc Zalo.</li>
  </ol>
 </div>
 <h2>Hướng dẫn chi tiết</h2>
 <p class="muted">Nguyên văn hai bản hướng dẫn đã gửi kèm phiếu (chỉ có ví dụ tự viết, giả định). Các bản này viết cho phiếu ngoại tuyến; chỗ nói về giải nén, tệp phieu.html và nút “Tải kết quả CSV” được thay bằng “Cách dùng trang này” ở trên. Hạn nộp là hạn ghi ở đầu trang này.</p>
 __GUIDES__
</section>

<section id="v-work" class="view" hidden>
 <div class="work">
  <aside id="side" class="side" aria-label="Danh sách mục">
   <h2>Danh sách mục</h2>
   <label class="chk"><input type="checkbox" id="onlytodo"> Chỉ hiện mục chưa xong</label>
   <div id="partprog"></div>
   <div id="cells"></div>
   <ul class="legend"><li><span></span>chưa làm</li><li><span class="l-dang"></span>đang làm</li><li><span class="l-xong"></span>xong</li><li><span class="l-kr"></span>xong, có “Không rõ”</li></ul>
  </aside>
  <div>
   <div class="pager">
    <button type="button" class="btn" data-step="-1">← Mục trước</button>
    <button type="button" class="btn narrow-only" id="sidebtn" aria-expanded="false" aria-controls="side">Danh sách mục</button>
    <span class="pos muted"></span><span class="sp"></span>
    <button type="button" class="btn" id="nexttodo">Mục chưa xong tiếp theo</button>
    <button type="button" class="btn primary" data-step="1">Mục sau →</button>
   </div>
   <p class="parttitle" id="parttitle"></p>
   <article id="card" class="card"></article>
   <p id="cardstate" class="cardstate" aria-live="polite"></p>
   <div class="pager">
    <button type="button" class="btn" data-step="-1">← Mục trước</button><span class="pos muted"></span><span class="sp"></span>
    <button type="button" class="btn primary" data-step="1">Mục sau →</button>
   </div>
  </div>
 </div>
</section>

<section id="v-submit" class="view sub" hidden>
 <h1>Nộp bài</h1>
 <p>Trang kiểm từng mục như khi nhập tệp kết quả: mọi câu phải có câu trả lời (ghi chú và ô “Giá trị đúng theo tài liệu” không bắt buộc); ở phần B, nhãn 5 cần chọn thêm Có / Không cho “trùng mồi”. Phần A–C và phần D nộp được riêng, mỗi phần một tệp.</p>
 <p id="dbnote" class="msg"></p>
 <p><button type="button" class="btn primary" id="submit" disabled>Nộp bài</button> <span id="submithelp" class="msg muted"></span></p>
 <div id="result" class="res" hidden aria-live="polite"></div>
 <div id="groups"></div>
 <details class="gd"><summary>Sao lưu và nạp lại (không bắt buộc)</summary><div class="gbody">
  <p>Tải bản sao lưu gồm cả mục chưa xong, hoặc nạp lại câu trả lời từ một tệp CSV đã lưu từ trang này hay từ phiếu ngoại tuyến.</p>
  <div class="actions"><button type="button" class="btn" data-backup="abc">Tải sao lưu phần A–C</button><button type="button" class="btn" data-backup="d">Tải sao lưu phần D</button></div>
  <p class="msg" id="backupmsg" aria-live="polite"></p>
  <button type="button" class="btn" id="restorebtn">Nạp lại từ tệp CSV…</button><input type="file" id="restorefile" accept=".csv,text/csv" hidden>
  <p class="msg" id="restoremsg" aria-live="polite"></p>
 </div></details>
</section>
</main>

<div id="lb" class="lb" hidden role="dialog" aria-modal="true" aria-labelledby="lbt">
 <div class="lbbar"><strong id="lbt"></strong><button type="button" class="btn" id="lbclose">Đóng (Esc)</button></div>
 <div id="lbbody" style="display:flex;flex:1;min-height:0"></div>
</div>
<div id="dlg" class="dlg" hidden><div class="dlgbox" role="dialog" aria-modal="true" aria-labelledby="dlgt">
 <h2 id="dlgt"></h2><p id="dlgm"></p>
 <div class="dlgbtns"><button type="button" class="btn" id="dlgno">Hủy</button><button type="button" class="btn primary" id="dlgyes">Đồng ý</button></div>
</div></div>

<script type="application/json" id="consts">__CONSTS__</script>
<script id="csvlib">__CSVLIB__</script>
<script id="viewlib">__VIEWLIB__</script>
<script>__APP__</script>
</body></html>
"""

if __name__ == "__main__":
    sys.exit(main())
