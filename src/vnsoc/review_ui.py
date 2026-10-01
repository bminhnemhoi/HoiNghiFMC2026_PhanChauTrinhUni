"""T3.4 review tools: a static HTML page for adjudicating conflict atoms (review/ui/conflicts.html) and the seeded QC
samples (review/qc/extraction_sample.csv: 100 random atoms + 100 conflict atoms; review/qc/pairs_sample.csv: 100
random attached foreign pairs).

The page is one self-contained file (no network, no install): for each conflict atom it shows the MoH quote, page,
population, slot and value set, and every attached foreign value with its source, version and locator (values and
citations only — no foreign text), the superseded MoH values and the decoy. Each atom gets the five rubric checks of
review/adjudication_rubric.md (pass / fail / unsure + reason); answers stay in the browser (localStorage) and are
exported as CSV. Under the solo design (DECISIONS 2026-09-26T20:40) the 100 % conflict check is done by two
independent AI auditors plus a referee with the same rubric; the page lets the author look at any atom.

  $PY -m vnsoc.review_ui conflicts            # data/interim/atoms_matched_parts.jsonl -> review/ui/conflicts.html
  $PY -m vnsoc.review_ui qc --seed 20261003   # -> review/qc/extraction_sample.csv, review/qc/pairs_sample.csv
"""
from __future__ import annotations

import argparse
import csv
import html
import json
import random
import sys
from pathlib import Path

from vnsoc.paths import paths

CHECKS = [("disease", "Đúng bệnh/tình trạng?"), ("population", "Đúng quần thể (tuổi, thai kỳ, mức độ, bệnh kèm…)?"),
          ("intervention", "Đúng can thiệp/thuốc/slot?"), ("conditions", "Không bỏ sót điều kiện đi kèm giá trị?"),
          ("foreign_population", "Giá trị nước ngoài cùng quần thể và câu hỏi?")]
QC_SEED = 20261003
FIELDS = ("atom_id", "guideline", "page", "section", "slot_type", "value_kind", "unit", "intervention", "condition")


def _vals(items) -> str:
    out = []
    for it in items or []:
        if "lo" in it:
            v = f"{it['lo']:g}" if it["lo"] == it["hi"] else f"{it['lo']:g}–{it['hi']:g}"
            out.append(f"{it.get('cmp') or ''}{v} {it.get('unit') or ''}".strip())
        elif "sys" in it:
            out.append(f"{it.get('cmp') or ''}{it['sys']:g}/{it['dia']:g} mmHg")
        elif "seq" in it:
            out.append(f"{it.get('unit', 'day')} {','.join(str(x) for x in it['seq'])}")
        elif "key_drugs" in it:
            out.append(" + ".join(it["key_drugs"]))
        elif "label" in it:
            out.append(str(it["label"]))
    return "; ".join(out)


def card_data(a: dict) -> dict:
    """The fields the page shows for one atom (foreign: values and citations only)."""
    return {**{k: a.get(k) for k in FIELDS},
            "span": a.get("span") or "", "population": a.get("population") or {},
            "vn": _vals(a.get("vn")), "status": a.get("conflict_status"),
            "foreign": [{"record_id": f.get("record_id"), "system": f.get("system"), "source": f.get("source"),
                         "version_date": f.get("version_date"), "locator": f.get("locator"),
                         "population_match": f.get("population_match") or "full", "values": _vals(f.get("values"))}
                        for f in a.get("foreign") or []],
            "superseded": [{"guideline": s.get("guideline"), "page": s.get("page"), "values": _vals(s.get("values"))}
                           for s in a.get("superseded") or []],
            "decoy": _vals(a.get("decoy"))}


PAGE = """<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,
initial-scale=1"><title>Duyệt mẩu xung đột</title><style>
:root{--bg:#fff;--fg:#1d1d1f;--mut:#666;--card:#f6f7f9;--bd:#d9dce1;--acc:#2457c5}
@media (prefers-color-scheme:dark){:root{--bg:#141518;--fg:#e8e8ea;--mut:#a0a3a8;--card:#1e2024;--bd:#33363c;--acc:#7ea2ff}}
body{background:var(--bg);color:var(--fg);font:15px/1.45 system-ui,sans-serif;margin:0 auto;max-width:980px;padding:16px}
.card{background:var(--card);border:1px solid var(--bd);border-radius:8px;padding:12px;margin:12px 0}
.q{font-style:italic;border-left:3px solid var(--acc);padding-left:8px;margin:6px 0}.mut{color:var(--mut);font-size:13px}
table{border-collapse:collapse;width:100%;font-size:13px}td,th{border-top:1px solid var(--bd);padding:4px;text-align:left;
vertical-align:top}.chk{margin:4px 0}.chk label{margin-right:10px}input[type=text]{width:100%;box-sizing:border-box}
button{font:inherit;padding:6px 12px;margin:4px 4px 4px 0}#bar{position:sticky;top:0;background:var(--bg);padding:6px 0;
border-bottom:1px solid var(--bd)}</style></head><body>
<div id="bar"><b>__TITLE__</b> · <span id="done"></span> <button onclick="exportCsv()">Xuất CSV</button>
<input id="flt" placeholder="lọc theo atom_id / văn bản / chữ" oninput="render()" style="width:260px"></div>
<p class="mut">Bảng tiêu chí: review/adjudication_rubric.md. Giá trị nước ngoài chỉ gồm số + nguồn + vị trí (không chép
đoạn văn). Câu trả lời lưu trong trình duyệt này; bấm “Xuất CSV” để lưu tệp.</p><div id="list"></div>
<script>const DATA=__DATA__;const CHECKS=__CHECKS__;const KEY="vnsoc-conflicts-v1";
let ans={};try{ans=JSON.parse(localStorage.getItem(KEY)||"{}")}catch(e){ans={}}
function save(){try{localStorage.setItem(KEY,JSON.stringify(ans))}catch(e){}count()}
function esc(s){return String(s??"").replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]))}
function count(){const n=DATA.filter(a=>CHECKS.every(c=>(ans[a.atom_id]||{})[c[0]])).length;
document.getElementById("done").textContent=n+"/"+DATA.length+" mẩu đã đủ 5 ô"}
function setv(id,k,v){(ans[id]=ans[id]||{})[k]=v;save()}
function render(){const f=document.getElementById("flt").value.toLowerCase();const L=document.getElementById("list");
L.innerHTML=DATA.filter(a=>!f||JSON.stringify(a).toLowerCase().includes(f)).map(a=>{const r=ans[a.atom_id]||{};
const fr=a.foreign.map(x=>`<tr><td>${esc(x.system)}</td><td>${esc(x.values)}</td><td>${esc(x.source)} (${esc(x.version_date)})
<div class=mut>${esc(x.locator)} · ${esc(x.record_id)} · ${esc(x.population_match)}</div></td></tr>`).join("");
const sp=a.superseded.map(s=>`${esc(s.guideline)} tr.${esc(s.page)}: ${esc(s.values)}`).join("; ");
const ck=CHECKS.map(c=>`<div class=chk>${esc(c[1])} `+["pass","fail","unsure"].map(v=>`<label><input type=radio
name="${a.atom_id}-${c[0]}" ${r[c[0]]==v?"checked":""} onchange="setv('${a.atom_id}','${c[0]}','${v}')">${v}</label>`).join("")
+`</div>`).join("");return `<div class=card><b>${esc(a.atom_id)}</b> · ${esc(a.guideline)} tr.${esc(a.page)} ·
${esc(a.slot_type)}/${esc(a.value_kind)} · <span class=mut>${esc(a.section)}</span><div class=q>${esc(a.span)}</div>
<div>Can thiệp: ${esc(a.intervention)} · Tình trạng: ${esc(a.condition)}</div><div>Quần thể: ${esc(Object.entries(a.population)
.map(e=>e[0]+": "+e[1]).join("; "))}</div><div><b>Bộ Y tế:</b> ${esc(a.vn)}</div><table><tr><th>Hệ</th><th>Giá trị</th>
<th>Nguồn</th></tr>${fr}</table><div class=mut>Bản cũ: ${sp||"—"} · Mồi: ${esc(a.decoy)||"—"}</div>${ck}<input type=text
placeholder="lý do (bắt buộc khi fail)" value="${esc(r.reason||"")}" onchange="setv('${a.atom_id}','reason',this.value)"></div>`}).join("");count()}
function exportCsv(){const head=["atom_id",...CHECKS.map(c=>c[0]),"reason"];const rows=[head.join(",")];
for(const a of DATA){const r=ans[a.atom_id]||{};rows.push([a.atom_id,...CHECKS.map(c=>r[c[0]]||""),r.reason||""]
.map(v=>'"'+String(v).replace(/"/g,'""')+'"').join(","))}const b=new Blob([rows.join("\\n")],{type:"text/csv"});
const u=URL.createObjectURL(b);const l=document.createElement("a");l.href=u;l.download="conflicts_pass1.csv";l.click()}
render()</script></body></html>"""


def build_conflicts(atoms: list[dict], out: Path, title: str = "Duyệt mẩu xung đột (T3.4)") -> int:
    rows = [card_data(a) for a in atoms if a.get("conflict_status") == "conflict"]
    rows.sort(key=lambda r: r["atom_id"])
    data = json.dumps(rows, ensure_ascii=False).replace("</", "<\\/")
    page = PAGE.replace("__DATA__", data).replace("__CHECKS__", json.dumps(CHECKS, ensure_ascii=False)) \
        .replace("__TITLE__", html.escape(title))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8")
    return len(rows)


def qc_samples(atoms: list[dict], seed: int = QC_SEED, n_random: int = 100, n_conflict: int = 100,
               n_pairs: int = 100) -> tuple[list[dict], list[dict]]:
    """Stratified extraction sample (n_random atoms drawn from all atoms, n_conflict from conflict atoms, no atom
    twice) and n_pairs attached foreign pairs, each drawn with its own seeded generator over atoms sorted by id."""
    pool = sorted(atoms, key=lambda a: a["atom_id"])
    rnd = random.Random(seed)
    conflict = [a for a in pool if a.get("conflict_status") == "conflict"]
    pick_c = rnd.sample(conflict, min(n_conflict, len(conflict)))
    taken = {a["atom_id"] for a in pick_c}
    rest = [a for a in pool if a["atom_id"] not in taken]
    pick_r = random.Random(seed + 1).sample(rest, min(n_random, len(rest)))
    ext = [{"stratum": s, **{k: a.get(k) for k in FIELDS}, "vn": _vals(a.get("vn")), "span": a.get("span"),
            "population": json.dumps(a.get("population") or {}, ensure_ascii=False)}
           for s, grp in (("random", pick_r), ("conflict", pick_c)) for a in grp]
    pairs_all = [(a, f) for a in pool for f in a.get("foreign") or []]
    pick_p = random.Random(seed + 2).sample(pairs_all, min(n_pairs, len(pairs_all)))
    pairs = [{"atom_id": a["atom_id"], "record_id": f.get("record_id"), "system": f.get("system"),
              "intervention": a.get("intervention"), "population": json.dumps(a.get("population") or {}, ensure_ascii=False),
              "vn": _vals(a.get("vn")), "foreign": _vals(f.get("values")), "source": f.get("source"),
              "locator": f.get("locator"), "population_match": f.get("population_match") or "full",
              "conflict_status": a.get("conflict_status")} for a, f in pick_p]
    return ext, pairs


def _write_csv(rows: list[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as h:
        w = csv.DictWriter(h, fieldnames=list(rows[0]) if rows else ["atom_id"])
        w.writeheader()
        w.writerows(rows)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m vnsoc.review_ui")
    ap.add_argument("cmd", choices=["conflicts", "qc"])
    ap.add_argument("--atoms", default="data/interim/atoms_matched_parts.jsonl")
    ap.add_argument("--seed", type=int, default=QC_SEED)
    a = ap.parse_args(argv)
    P = paths()
    src = P.root / a.atoms
    atoms = [json.loads(x) for x in src.read_text(encoding="utf-8").splitlines() if x.strip()]
    if a.cmd == "conflicts":
        n = build_conflicts(atoms, P.root / "review" / "ui" / "conflicts.html")
        print(f"{n} mẩu xung đột -> review/ui/conflicts.html")
        return 0
    ext, pairs = qc_samples(atoms, a.seed)
    _write_csv(ext, P.root / "review" / "qc" / "extraction_sample.csv")
    _write_csv(pairs, P.root / "review" / "qc" / "pairs_sample.csv")
    print(f"seed {a.seed}: {len(ext)} mẩu QC ({sum(r['stratum'] == 'random' for r in ext)} ngẫu nhiên, "
          f"{sum(r['stratum'] == 'conflict' for r in ext)} xung đột), {len(pairs)} cặp -> review/qc/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
