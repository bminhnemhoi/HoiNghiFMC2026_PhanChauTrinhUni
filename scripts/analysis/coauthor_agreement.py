"""R2.4 — agreement of the co-authors' human sample check (review/coauthor_check) with the AI audit, the grader and
each other. The co-authors are students of medicine and of odonto-stomatology, not physicians; their checks are
reported as human checks, separately from every AI check.

Inputs: review/coauthor_check/human_labels.csv (`scripts/coauthor_check.py import`), sample_{A,B,C}.csv and
assignment.csv (the seeded draw), review/grader_validation{,_2}/final.jsonl (AI reference labels: A = B, else
referee) and graded.jsonl (grader 1.3.4), data/frozen/atoms_v1.jsonl (AI status of the part-A atoms).

  A  per criterion (span, value, unit, page, population): the share of decided cells (Đúng/Sai) the reviewer marks
     Đúng = agreement with the AI audit, whose final verdict is 'pass' for every frozen H1 atom (context check +
     code span check), so Cohen's kappa human-AI is not defined and is not reported; 'Không rõ' counted apart.
     Exact Clopper-Pearson (one atom per item). Human-human on the overlap atoms: % and kappa over the five cells.
  B  label agreement human-AI reference and human-grader: % with the design-effect Clopper-Pearson interval, atoms as
     clusters (confirmatory.cp_design_effect, as registered for the grader validation), and Cohen's kappa (six
     labels) with a percentile cluster bootstrap over atoms; also weighted by the inverse inclusion probability
     (estimate for all 466 responses). PPV of grader label 4, AI label 4, grader label 6 and the decoy flags (all
     sampled with certainty). Human-human on the overlap responses.
  C  plausibility of the 40 H1 decoys (AI: plausible) = agreement on that stratum, exact CP; agreement on the 10
     AI-implausible decoys; % and kappa (two classes) on the 50 (a sample statistic of the stratified draw).
Human-AI and human-grader use the 'primary' reviewer of an overlap item (assignment.csv); the second rating is used
only for human-human agreement. Bootstrap: the registered B = 10,000 and seed (vnsoc.analysis.confirmatory).

Registry keys coauthor.* and review/coauthor_check/agreement.{json,md} are written only when every assigned item
has a complete human answer (real data) and not with --dry-run.

  $PY scripts/analysis/coauthor_agreement.py
  $PY scripts/analysis/coauthor_agreement.py --dry-run

Part D (OPTIONAL add-on; only if the author adopts it at HGM2 and files the Annex A Part D section) is analysed by a
separate call, `--part-d`, from human_labels_D.csv, sample_D.csv and assignment_D.csv; the A-C path above is unchanged.
  D  per criterion D1 source/version, D2 value at the locator, D3 unit, D5 recommendation for the same clinical
     question: the share of decided answers (Có/Không) that are 'Có' ('Không rõ' counted apart; strict variant counts
     it as not correct); D4 population: share 'full', share 'full or partial', share 'different'; pair correct
     (D4 full/partial and D5 'Có': the human counterpart of the AI matching-QC precision); all criteria correct; any
     criterion wrong. Design-effect Clopper-Pearson with the foreign SOURCE DOCUMENT (URL) as cluster (pairs citing one
     document share D1 and are correlated); exact CP when every URL holds one pair. Human-AI on D4 only (the AI's
     recorded population_match full/partial; every sampled record was attached by the automatic pipeline after an AI
     pairing decision match/partial, verified_by = 'auto', so the D1-D3, D5 shares are agreement with the AI pipeline,
     kappa undefined). Human-human on the 10 shared pairs: % and kappa pooled over
     D1, D2, D3, D5, and D4 separately (percentile cluster bootstrap over URLs, registered B and seed). Strata counts
     and a nominal-weight point estimate of 'all correct' are descriptive (the one-record-per-atom rule makes the
     stratum weights nominal). Keys coauthor.d_* (registry_items_d) and agreement_D.{json,md} are written only when
     every assigned Part D item has a complete answer and not with --dry-run.
  $PY scripts/analysis/coauthor_agreement.py --part-d [--dry-run]
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
for p in (ROOT / "src", ROOT / "scripts"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import coauthor_check as cc  # noqa: E402

NOTE = "kiểm bằng người: 2 đồng tác giả, sinh viên Y và Răng Hàm Mặt (không phải bác sĩ); R2.4"
A_CRIT = {"a_doan_trich": "span", "a_gia_tri": "value", "a_don_vi": "unit", "a_trang": "page", "a_quan_the": "population"}
LABELS6 = ["1", "2", "3", "4", "5", "6"]


# ------------------------------------------------------------------ statistics
def _settings():
    from vnsoc.analysis.confirmatory import BOOT_SEED, N_BOOT

    return N_BOOT, BOOT_SEED


def cp(k_c, n_c) -> dict:
    """Clopper-Pearson for a (possibly clustered) proportion: design-effect CP with clusters (exact CP when each
    cluster holds one item) — vnsoc.analysis.confirmatory.cp_design_effect."""
    from vnsoc.analysis.confirmatory import cp_design_effect

    if not len(n_c) or sum(n_c) == 0:
        return {"n": 0, "k": 0, "p": None, "lo": None, "hi": None}
    r = cp_design_effect(list(k_c), list(n_c))
    return {"n": r["n"], "k": r["k"], "p": r["rate"], "lo": r["lo"], "hi": r["hi"], "deff": r["deff"],
            "clusters": r["n_clusters"]}


def kappa_from(S: np.ndarray) -> np.ndarray:
    """Cohen's kappa from confusion matrices S[..., K, K] (rows: rater 1, columns: rater 2); nan when p_e = 1."""
    tot = S.sum(axis=(-1, -2))
    with np.errstate(invalid="ignore", divide="ignore"):
        po = np.trace(S, axis1=-2, axis2=-1) / tot
        pe = (S.sum(axis=-1) * S.sum(axis=-2)).sum(axis=-1) / tot ** 2
        k = (po - pe) / (1 - pe)
    return np.where(np.isclose(pe, 1.0), np.nan, k)


def agree_from(S: np.ndarray) -> np.ndarray:
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.trace(S, axis1=-2, axis2=-1) / S.sum(axis=(-1, -2))


def pairs_stats(pairs: list[tuple], cats: list[str], n_boot: int, seed: int) -> dict:
    """pairs: (cluster, x, y, weight). Unweighted % (design-effect CP over clusters) and kappa; weighted % and kappa;
    percentile cluster-bootstrap intervals for kappa and for the weighted quantities (same resamples)."""
    pairs = [p for p in pairs if p[1] in cats and p[2] in cats]
    if not pairs:
        return {"n": 0}
    ix = {c: i for i, c in enumerate(cats)}
    clusters = sorted({p[0] for p in pairs})
    cid = {c: i for i, c in enumerate(clusters)}
    K, C = len(cats), len(clusters)
    U, W = np.zeros((C, K, K)), np.zeros((C, K, K))
    kc, nc = np.zeros(C), np.zeros(C)
    for c, x, y, w in pairs:
        i = cid[c]
        U[i, ix[x], ix[y]] += 1
        W[i, ix[x], ix[y]] += w
        kc[i] += x == y
        nc[i] += 1
    out = {"n": len(pairs), "clusters": C, "agree": cp(kc, nc), "kappa": float(kappa_from(U.sum(0))),
           "agree_w": float(agree_from(W.sum(0))), "kappa_w": float(kappa_from(W.sum(0))),
           "confusion": {f"{a}->{b}": int(U.sum(0)[ix[a], ix[b]]) for a in cats for b in cats if U.sum(0)[ix[a], ix[b]]}}
    rng = np.random.default_rng(seed)
    cnt = np.stack([np.bincount(rng.integers(0, C, C), minlength=C) for _ in range(n_boot)]).astype(float)
    Su = (cnt @ U.reshape(C, K * K)).reshape(n_boot, K, K)
    Sw = (cnt @ W.reshape(C, K * K)).reshape(n_boot, K, K)
    for name, arr in (("kappa", kappa_from(Su)), ("kappa_w", kappa_from(Sw)), ("agree_w", agree_from(Sw))):
        ok = arr[np.isfinite(arr)]
        out[f"{name}_lo"], out[f"{name}_hi"] = ((float(np.percentile(ok, 2.5)), float(np.percentile(ok, 97.5)))
                                                if len(ok) else (None, None))
        out[f"{name}_boot_valid"] = int(len(ok))
    if not np.isfinite(out["kappa"]):
        out["kappa"] = None
    if not np.isfinite(out["kappa_w"]):
        out["kappa_w"] = None
    out["n_boot"], out["seed"] = n_boot, seed
    return out


def prop(rows: list[tuple]) -> dict:
    """rows: (cluster, success) -> design-effect CP."""
    by: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    for c, s in rows:
        by[c][0] += int(bool(s))
        by[c][1] += 1
    k, n = zip(*by.values()) if by else ((), ())
    return cp(k, n)


# ------------------------------------------------------------------ inputs
def load(root: Path = ROOT) -> dict:
    od = cc.out_dir(root)
    human = cc.read_csv(od / "human_labels.csv") if (od / "human_labels.csv").exists() else []
    gv = {(r["gv_sample"], r["row"]): r for r in cc.gv_rows(root)}
    return {"human": human, "assignment": cc.read_csv(od / "assignment.csv"),
            "A": {r["item_id"]: r for r in cc.read_csv(od / "sample_A.csv")},
            "B": {r["item_id"]: r for r in cc.read_csv(od / "sample_B.csv")},
            "C": {r["item_id"]: r for r in cc.read_csv(od / "sample_C.csv")}, "gv": gv}


def completeness(human: list[dict], assignment: list[dict]) -> list[str]:
    have = {(h["reviewer"], h["item_id"]): h for h in human}
    missing = []
    for a in assignment:
        h = have.get((a["reviewer"], a["item_id"]))
        need = {"A": list(A_CRIT), "B": ["b_nhan"], "C": ["c_tc1", "c_tc2", "c_tc3"]}[a["part"]]
        if h is None or any(not h.get(f) for f in need):
            missing.append(f"{a['reviewer']}:{a['item_id']}")
    return missing


def ratings(human: list[dict], assignment: list[dict]) -> tuple[dict, dict]:
    """(primary rating per item, both ratings per overlap item)."""
    prim = {a["item_id"]: a["reviewer"] for a in assignment if a["primary"] == "1"}
    by = {(h["reviewer"], h["item_id"]): h for h in human}
    primary = {it: by[(rv, it)] for it, rv in prim.items() if (rv, it) in by}
    both = {}
    for it in {a["item_id"] for a in assignment if a["overlap"] == "1"}:
        if ("thong", it) in by and ("huong", it) in by:
            both[it] = (by[("thong", it)], by[("huong", it)])
    return primary, both


# ------------------------------------------------------------------ parts
def part_a(d: dict, primary: dict, both: dict, n_boot: int, seed: int, ai_status: dict | None = None) -> dict:
    items = sorted(i for i in primary if i in d["A"])
    out: dict = {"n_items": len(items)}
    for f, name in A_CRIT.items():
        vals = [primary[i].get(f) for i in items]
        dec = [(d["A"][i]["atom_id"], v == "dung") for i, v in zip(items, vals) if v in ("dung", "sai")]
        out[name] = dict(prop(dec), unsure=sum(v == "khong_ro" for v in vals),
                         strict=prop([(d["A"][i]["atom_id"], v == "dung") for i, v in zip(items, vals)]))
    out["all_ok"] = prop([(d["A"][i]["atom_id"], all(primary[i].get(f) == "dung" for f in A_CRIT)) for i in items])
    out["any_wrong"] = prop([(d["A"][i]["atom_id"], any(primary[i].get(f) == "sai" for f in A_CRIT)) for i in items])
    if ai_status is not None:
        out["ai_pass_atoms"] = sum(bool(ai_status.get(d["A"][i]["atom_id"])) for i in items)
    out["kappa_human_ai"] = None
    out["kappa_human_ai_reason"] = "AI audit verdict is 'pass' for every frozen H1 atom (constant rater)"
    hh = [(d["A"][i]["atom_id"], t.get(f), h.get(f), 1.0) for i, (t, h) in sorted(both.items()) if i in d["A"]
          for f in A_CRIT]
    out["human_human"] = pairs_stats(hh, ["dung", "sai", "khong_ro"], n_boot, seed)
    out["human_human_by_criterion"] = {name: prop([(d["A"][i]["atom_id"], t.get(f) == h.get(f))
                                                   for i, (t, h) in sorted(both.items()) if i in d["A"]])
                                       for f, name in A_CRIT.items()}
    return out


def _bkey(label: str, decoy: bool) -> str:
    return f"{label}d" if label == "5" and decoy else label


def part_b(d: dict, primary: dict, both: dict, n_boot: int, seed: int) -> dict:
    rows = []
    for it in sorted(i for i in primary if i in d["B"]):
        s = d["B"][it]
        g = d["gv"][(int(s["gv_sample"]), s["row"])]
        h = primary[it]
        rows.append({"item": it, "atom": s["atom_id"], "w": float(s["weight"]), "stratum": s["stratum"],
                     "sample": int(s["gv_sample"]), "h": h["b_nhan"], "hd": h.get("b_trung_moi") == "co",
                     "ai": str(g["ref_label"]), "aid": g["ref_decoy"], "gr": str(g["gr_label"]), "grd": g["gr_decoy"]})
    out: dict = {"n_items": len(rows), "strata": dict(Counter(r["stratum"] for r in rows))}
    for other, od_ in (("ai", "aid"), ("grader", "grd")):
        o = "ai" if other == "ai" else "gr"
        out[other] = pairs_stats([(r["atom"], r["h"], r[o], r["w"]) for r in rows], LABELS6, n_boot, seed)
        out[f"{other}_with_decoy_flag"] = prop([(r["atom"], _bkey(r["h"], r["hd"]) == _bkey(r[o], r[od_]))
                                               for r in rows])
        out[f"{other}_by_sample"] = {str(s): prop([(r["atom"], r["h"] == r[o]) for r in rows if r["sample"] == s])
                                     for s in (1, 2)}
    out["grader4_ppv"] = prop([(r["atom"], r["h"] == "4") for r in rows if r["gr"] == "4"])
    out["ai4_ppv"] = prop([(r["atom"], r["h"] == "4") for r in rows if r["ai"] == "4"])
    out["grader6_ppv"] = prop([(r["atom"], r["h"] == "6") for r in rows if r["gr"] == "6"])
    out["grader_decoy_ppv"] = prop([(r["atom"], r["hd"]) for r in rows if r["grd"]])
    out["ai_decoy_ppv"] = prop([(r["atom"], r["hd"]) for r in rows if r["aid"]])
    h4 = [r for r in rows if r["h"] == "4"]
    out["human4_found_by_grader_w"] = (sum(r["w"] for r in h4 if r["gr"] == "4") / sum(r["w"] for r in h4)) if h4 else None
    out["human4_n"] = len(h4)
    hh = [(d["B"][i]["atom_id"], t.get("b_nhan"), h.get("b_nhan"), 1.0) for i, (t, h) in sorted(both.items()) if i in d["B"]]
    out["human_human"] = pairs_stats(hh, LABELS6, n_boot, seed)
    return out


def part_c(d: dict, primary: dict, n_boot: int, seed: int) -> dict:
    rows = []
    for it in sorted(i for i in primary if i in d["C"]):
        h = primary[it]
        v = h.get("c_ket_luan") or cc.c_verdict(h.get("c_tc1", ""), h.get("c_tc2", ""), h.get("c_tc3", ""))
        rows.append({"atom": d["C"][it]["atom_id"], "ai": "hop_ly" if d["C"][it]["stratum"] == "ai_plausible" else
                     "khong_hop_ly", "h": v})
    out: dict = {"n_items": len(rows), "unsure": sum(r["h"] == "khong_ro" for r in rows)}
    dec = [r for r in rows if r["h"] in ("hop_ly", "khong_hop_ly")]
    out["h1_plausible"] = prop([(r["atom"], r["h"] == "hop_ly") for r in dec if r["ai"] == "hop_ly"])
    out["implausible_agree"] = prop([(r["atom"], r["h"] == "khong_hop_ly") for r in dec if r["ai"] == "khong_hop_ly"])
    out["ai"] = pairs_stats([(r["atom"], r["h"], r["ai"], 1.0) for r in dec], ["hop_ly", "khong_hop_ly"], n_boot, seed)
    out["criteria"] = {f: dict(Counter(primary[i].get(f) for i in primary if i in d["C"])) for f in ("c_tc1", "c_tc2", "c_tc3")}
    return out


def analyse(d: dict, n_boot: int | None = None, seed: int | None = None, ai_status: dict | None = None) -> dict:
    nb, sd = _settings()
    n_boot, seed = n_boot or nb, seed if seed is not None else sd
    primary, both = ratings(d["human"], d["assignment"])
    return {"A": part_a(d, primary, both, n_boot, seed, ai_status), "B": part_b(d, primary, both, n_boot, seed),
            "C": part_c(d, primary, n_boot, seed), "missing": completeness(d["human"], d["assignment"]),
            "reviewers": sorted({h["reviewer"] for h in d["human"]}), "n_boot": n_boot, "seed": seed}


# ------------------------------------------------------------------ outputs
def _vn(x, nd: int = 3) -> str:
    return "—" if x is None else f"{x:.{nd}f}".replace(".", ",")


def registry_items(res: dict) -> list[tuple[str, object, str]]:
    """(key, value, display) of the coauthor.* registry keys."""
    out: list[tuple[str, object, str]] = []

    def p3(key, r):
        if r and r.get("p") is not None:
            out.extend([(f"{key}_p", round(r["p"], 4), _vn(r["p"])), (f"{key}_lo", round(r["lo"], 4), _vn(r["lo"])),
                        (f"{key}_hi", round(r["hi"], 4), _vn(r["hi"])), (f"{key}_n", r["n"], str(r["n"])),
                        (f"{key}_k", r["k"], str(r["k"]))])

    def kap(key, r, w=""):
        k = r.get(f"kappa{w}")
        if k is not None and r.get(f"kappa{w}_lo") is not None:
            out.extend([(key, round(k, 4), _vn(k)), (f"{key}_lo", round(r[f"kappa{w}_lo"], 4), _vn(r[f"kappa{w}_lo"])),
                        (f"{key}_hi", round(r[f"kappa{w}_hi"], 4), _vn(r[f"kappa{w}_hi"]))])

    A, B, C = res["A"], res["B"], res["C"]
    out.append(("coauthor.a_n", A["n_items"], str(A["n_items"])))
    out.append(("coauthor.atoms_n", A["n_items"], str(A["n_items"])))      # placeholders already in manuscript/main.md
    out.append(("coauthor.labels_n", B["n_items"], str(B["n_items"])))
    out.append(("coauthor.decoys_n", C["n_items"], str(C["n_items"])))
    for name in A_CRIT.values():
        p3(f"coauthor.a_{name}", A[name])
        out.append((f"coauthor.a_{name}_unsure", A[name]["unsure"], str(A[name]["unsure"])))
    p3("coauthor.a_all_ok", A["all_ok"])
    p3("coauthor.a_any_wrong", A["any_wrong"])
    if A["human_human"].get("n"):
        p3("coauthor.a_hh_agree", A["human_human"]["agree"])
        kap("coauthor.a_hh_kappa", A["human_human"])
    out.append(("coauthor.b_n", B["n_items"], str(B["n_items"])))
    for who in ("ai", "grader"):
        if B[who].get("n"):
            p3(f"coauthor.b_{who}_agree", B[who]["agree"])
            kap(f"coauthor.b_{who}_kappa", B[who])
            kap(f"coauthor.b_{who}_kappa_w", B[who], "_w")
            out.extend([(f"coauthor.b_{who}_agree_w", round(B[who]["agree_w"], 4), _vn(B[who]["agree_w"]))])
            if B[who].get("agree_w_lo") is not None:
                out.extend([(f"coauthor.b_{who}_agree_w_lo", round(B[who]["agree_w_lo"], 4), _vn(B[who]["agree_w_lo"])),
                            (f"coauthor.b_{who}_agree_w_hi", round(B[who]["agree_w_hi"], 4), _vn(B[who]["agree_w_hi"]))])
    for k in ("grader4_ppv", "ai4_ppv", "grader6_ppv", "grader_decoy_ppv", "ai_decoy_ppv"):
        p3(f"coauthor.b_{k}", B[k])
    if B["human_human"].get("n"):
        p3("coauthor.b_hh_agree", B["human_human"]["agree"])
        kap("coauthor.b_hh_kappa", B["human_human"])
    out.append(("coauthor.c_n", C["n_items"], str(C["n_items"])))
    out.append(("coauthor.c_unsure", C["unsure"], str(C["unsure"])))
    p3("coauthor.c_h1_plausible", C["h1_plausible"])
    p3("coauthor.c_implausible_agree", C["implausible_agree"])
    if C["ai"].get("n"):
        p3("coauthor.c_ai_agree", C["ai"]["agree"])
        kap("coauthor.c_ai_kappa", C["ai"])
    return out


def markdown(res: dict) -> str:
    A, B, C = res["A"], res["B"], res["C"]

    def pr(r):
        return f"{r['k']}/{r['n']} = {_vn(r['p'])} [{_vn(r['lo'])}; {_vn(r['hi'])}]" if r and r.get("p") is not None else "—"

    def kp(r, w=""):
        return (f"{_vn(r.get('kappa' + w))} [{_vn(r.get('kappa' + w + '_lo'))}; {_vn(r.get('kappa' + w + '_hi'))}]"
                if r.get("n") else "—")

    lines = ["# Kiểm mẫu bằng người (R2.4): đồng thuận", "",
             f"Người kiểm: {', '.join(res['reviewers'])} — sinh viên Y và Răng Hàm Mặt, **không phải bác sĩ**. "
             f"KTC 95%: Clopper–Pearson (hiệu ứng thiết kế, cụm = mẩu) cho tỉ lệ; bootstrap cụm theo mẩu "
             f"(B = {res['n_boot']}, seed {res['seed']}) cho kappa.", "",
             "## A. Mẩu H1 so với ảnh trang PDF (AI: đạt ở mọi mẩu → % Đúng = đồng thuận người–AI)", "",
             "| Tiêu chí | Đúng / quyết định | Không rõ |", "|---|---|---|"]
    lines += [f"| {name} | {pr(A[name])} | {A[name]['unsure']} |" for name in A_CRIT.values()]
    lines += ["", f"- Mẩu đúng cả 5 ô: {pr(A['all_ok'])}; có ít nhất một ô Sai: {pr(A['any_wrong'])}",
              f"- Người–người (mẩu chồng lấn, 5 ô gộp): {pr(A['human_human'].get('agree'))}; kappa {kp(A['human_human'])}",
              "", "## B. Nhãn câu trả lời (466 câu kiểm bộ chấm)", "",
              f"- Người–AI (nhãn tham chiếu cuối): {pr(B['ai'].get('agree'))}; kappa {kp(B['ai'])}; "
              f"có trọng số (ước lượng cho 466): {_vn(B['ai'].get('agree_w'))}, kappa {kp(B['ai'], '_w')}",
              f"- Người–bộ chấm 1.3.4: {pr(B['grader'].get('agree'))}; kappa {kp(B['grader'])}; "
              f"có trọng số: {_vn(B['grader'].get('agree_w'))}, kappa {kp(B['grader'], '_w')}",
              f"- PPV nhãn 4 của bộ chấm: {pr(B['grader4_ppv'])}; của AI tham chiếu: {pr(B['ai4_ppv'])}",
              f"- PPV nhãn 6 của bộ chấm: {pr(B['grader6_ppv'])}; cờ mồi bộ chấm: {pr(B['grader_decoy_ppv'])}; "
              f"cờ mồi AI: {pr(B['ai_decoy_ppv'])}",
              f"- Người–người: {pr(B['human_human'].get('agree'))}; kappa {kp(B['human_human'])}",
              f"- Ma trận người → AI: {B['ai'].get('confusion')}", f"- Ma trận người → bộ chấm: {B['grader'].get('confusion')}",
              "", "## C. Độ hợp lý của mồi", "",
              f"- Mồi H1 (AI: hợp lý) được người chấm hợp lý: {pr(C['h1_plausible'])}",
              f"- Mồi AI chấm không hợp lý, người cũng chấm không hợp lý: {pr(C['implausible_agree'])}",
              f"- Đồng thuận 50 mồi: {pr(C['ai'].get('agree'))}; kappa {kp(C['ai'])}; Không rõ: {C['unsure']}", ""]
    return "\n".join(lines)


# ================================================================== Part D (optional add-on)
NOTE_D = ("kiểm bằng người, phần D bổ sung (bản ghi nước ngoài của tập H1, mở URL và vị trí đã lưu): 2 đồng tác giả, "
          "sinh viên Y và Răng Hàm Mặt (không phải bác sĩ)")
D_CRIT = {"d1_nguon": "source", "d2_gia_tri": "value", "d3_don_vi": "unit", "d5_cung_cau_hoi": "same_question"}
D_POP = "d4_quan_the"
D_YN = ["co", "khong", "khong_ro"]
D_POPCAT = ["day_du", "mot_phan", "khac", "khong_ro"]
AI_POP = {"full": "day_du", "partial": "mot_phan", "none": "khac", "different": "khac"}
PLANNED_D_KEYS = [f"coauthor.d_{x}" for x in (
    "n", "clusters", *(f"{c}_{s}" for c in ("source", "value", "unit", "same_question") for s in ("p", "lo", "hi", "n", "k",
                                                                                                  "unsure")),
    "unit_has_unit_p", "pop_full_p", "pop_full_or_partial_p", "pop_different_p", "pop_unsure", "pair_ok_p",
    "pair_ok_strict_p", "all_ok_p", "any_wrong_p", "pop_ai_agree_p", "hh_agree_p", "hh_kappa", "hh_pop_agree_p",
    "hh_pop_kappa")]                                       # documentation; registry_items_d gives the full list (_lo/_hi/_n/_k)


def load_d(root: Path = ROOT) -> dict | None:
    """Part D inputs, or None when the Part D sample has not been drawn."""
    od = cc.out_dir(root)
    if not (od / "sample_D.csv").exists():
        return None
    human = cc.read_csv(od / "human_labels_D.csv") if (od / "human_labels_D.csv").exists() else []
    return {"human": human, "assignment": cc.read_csv(od / "assignment_D.csv"),
            "D": {r["item_id"]: r for r in cc.read_csv(od / "sample_D.csv")}}


def completeness_d(human: list[dict], assignment: list[dict]) -> list[str]:
    have = {(h["reviewer"], h["item_id"]): h for h in human}
    need = [*D_CRIT, D_POP]
    return [f"{a['reviewer']}:{a['item_id']}" for a in assignment
            if (h := have.get((a["reviewer"], a["item_id"]))) is None or any(not h.get(f) for f in need)]


def _d_ok(h: dict) -> bool:
    return all(h.get(f) == "co" for f in D_CRIT) and h.get(D_POP) in ("day_du", "mot_phan")


def _d_wrong(h: dict) -> bool:
    return any(h.get(f) == "khong" for f in D_CRIT) or h.get(D_POP) == "khac"


def part_d(d: dict, n_boot: int, seed: int, ai_pop: dict | None = None) -> dict:
    """ai_pop: item_id -> the AI's recorded population_match of the sampled record (full/partial); never on a form."""
    primary, both = ratings(d["human"], d["assignment"])
    items = sorted(i for i in primary if i in d["D"])

    def cl(i):
        return d["D"][i]["url"]

    out: dict = {"n_items": len(items), "clusters": len({cl(i) for i in items}),
                 "strata": dict(Counter(d["D"][i]["stratum"] for i in items))}
    for f, name in D_CRIT.items():
        vals = [primary[i].get(f) for i in items]
        out[name] = dict(prop([(cl(i), v == "co") for i, v in zip(items, vals) if v in ("co", "khong")]),
                         unsure=sum(v == "khong_ro" for v in vals),
                         strict=prop([(cl(i), v == "co") for i, v in zip(items, vals)]))
    out["unit_has_unit"] = prop([(cl(i), primary[i].get("d3_don_vi") == "co") for i in items
                                 if d["D"][i].get("has_unit") == "1" and primary[i].get("d3_don_vi") in ("co", "khong")])
    pop = {i: primary[i].get(D_POP) for i in items}
    dec = [i for i in items if pop[i] in ("day_du", "mot_phan", "khac")]
    out["population"] = {"full": prop([(cl(i), pop[i] == "day_du") for i in dec]),
                         "full_or_partial": prop([(cl(i), pop[i] in ("day_du", "mot_phan")) for i in dec]),
                         "different": prop([(cl(i), pop[i] == "khac") for i in dec]),
                         "unsure": sum(pop[i] == "khong_ro" for i in items), "counts": dict(Counter(pop.values()))}
    pair_dec = [i for i in dec if primary[i].get("d5_cung_cau_hoi") in ("co", "khong")]
    out["pair_ok"] = prop([(cl(i), pop[i] != "khac" and primary[i].get("d5_cung_cau_hoi") == "co") for i in pair_dec])
    out["pair_ok_strict"] = prop([(cl(i), pop[i] in ("day_du", "mot_phan") and primary[i].get("d5_cung_cau_hoi") == "co")
                                  for i in items])
    out["all_ok"] = prop([(cl(i), _d_ok(primary[i])) for i in items])
    out["any_wrong"] = prop([(cl(i), _d_wrong(primary[i])) for i in items])
    w = {i: float(d["D"][i]["weight"]) for i in items}
    out["all_ok_w"] = (sum(w[i] for i in items if _d_ok(primary[i])) / sum(w.values())) if items else None
    out["by_stratum"] = {s: {"n": sum(d["D"][i]["stratum"] == s for i in items),
                             "all_ok": sum(d["D"][i]["stratum"] == s and _d_ok(primary[i]) for i in items),
                             "any_wrong": sum(d["D"][i]["stratum"] == s and _d_wrong(primary[i]) for i in items)}
                         for s in sorted({d["D"][i]["stratum"] for i in items})}
    if ai_pop is not None:
        rows = [(cl(i), pop[i], AI_POP.get(ai_pop.get(i) or "")) for i in dec if AI_POP.get(ai_pop.get(i) or "")]
        out["pop_ai_agree"] = prop([(c, h == a) for c, h, a in rows])
        out["pop_ai_confusion"] = dict(Counter(f"{h}->{a}" for _, h, a in rows))
    hh = [(cl(i), t.get(f), h.get(f), 1.0) for i, (t, h) in sorted(both.items()) if i in d["D"] for f in D_CRIT]
    out["human_human"] = pairs_stats(hh, D_YN, n_boot, seed)
    out["human_human_population"] = pairs_stats([(cl(i), t.get(D_POP), h.get(D_POP), 1.0)
                                                 for i, (t, h) in sorted(both.items()) if i in d["D"]],
                                                D_POPCAT, n_boot, seed)
    out["human_human_by_criterion"] = {name: prop([(cl(i), t.get(f) == h.get(f)) for i, (t, h) in sorted(both.items())
                                                   if i in d["D"]]) for f, name in {**D_CRIT, D_POP: "population"}.items()}
    return out


def analyse_d(d: dict, n_boot: int | None = None, seed: int | None = None, ai_pop: dict | None = None) -> dict:
    nb, sd = _settings()
    n_boot, seed = n_boot or nb, seed if seed is not None else sd
    return {"D": part_d(d, n_boot, seed, ai_pop), "missing": completeness_d(d["human"], d["assignment"]),
            "reviewers": sorted({h["reviewer"] for h in d["human"]}), "n_boot": n_boot, "seed": seed}


def registry_items_d(res: dict) -> list[tuple[str, object, str]]:
    """(key, value, display) of the coauthor.d_* registry keys (Part D)."""
    out: list[tuple[str, object, str]] = []
    D = res["D"]

    def p3(key, r):
        if r and r.get("p") is not None:
            out.extend([(f"{key}_p", round(r["p"], 4), _vn(r["p"])), (f"{key}_lo", round(r["lo"], 4), _vn(r["lo"])),
                        (f"{key}_hi", round(r["hi"], 4), _vn(r["hi"])), (f"{key}_n", r["n"], str(r["n"])),
                        (f"{key}_k", r["k"], str(r["k"]))])

    def kap(key, r):
        if r.get("kappa") is not None and r.get("kappa_lo") is not None:
            out.extend([(key, round(r["kappa"], 4), _vn(r["kappa"])), (f"{key}_lo", round(r["kappa_lo"], 4),
                        _vn(r["kappa_lo"])), (f"{key}_hi", round(r["kappa_hi"], 4), _vn(r["kappa_hi"]))])

    out.append(("coauthor.d_n", D["n_items"], str(D["n_items"])))
    out.append(("coauthor.d_clusters", D["clusters"], str(D["clusters"])))
    for name in D_CRIT.values():
        p3(f"coauthor.d_{name}", D[name])
        out.append((f"coauthor.d_{name}_unsure", D[name]["unsure"], str(D[name]["unsure"])))
    p3("coauthor.d_unit_has_unit", D["unit_has_unit"])
    p3("coauthor.d_pop_full", D["population"]["full"])
    p3("coauthor.d_pop_full_or_partial", D["population"]["full_or_partial"])
    p3("coauthor.d_pop_different", D["population"]["different"])
    out.append(("coauthor.d_pop_unsure", D["population"]["unsure"], str(D["population"]["unsure"])))
    for k in ("pair_ok", "pair_ok_strict", "all_ok", "any_wrong"):
        p3(f"coauthor.d_{k}", D[k])
    if "pop_ai_agree" in D:
        p3("coauthor.d_pop_ai_agree", D["pop_ai_agree"])
    if D["human_human"].get("n"):
        p3("coauthor.d_hh_agree", D["human_human"]["agree"])
        kap("coauthor.d_hh_kappa", D["human_human"])
    if D["human_human_population"].get("n"):
        p3("coauthor.d_hh_pop_agree", D["human_human_population"]["agree"])
        kap("coauthor.d_hh_pop_kappa", D["human_human_population"])
    return out


def markdown_d(res: dict) -> str:
    D = res["D"]

    def pr(r):
        return f"{r['k']}/{r['n']} = {_vn(r['p'])} [{_vn(r['lo'])}; {_vn(r['hi'])}]" if r and r.get("p") is not None else "—"

    def kp(r):
        return f"{_vn(r.get('kappa'))} [{_vn(r.get('kappa_lo'))}; {_vn(r.get('kappa_hi'))}]" if r.get("n") else "—"

    names = {"source": "D1 nguồn và phiên bản", "value": "D2 giá trị tại vị trí", "unit": "D3 đơn vị",
             "same_question": "D5 khuyến cáo cùng câu hỏi"}
    lines = ["# Kiểm mẫu bằng người, phần D (bổ sung): bản ghi nước ngoài của tập H1", "",
             f"Người kiểm: {', '.join(res['reviewers'])} — sinh viên Y và Răng Hàm Mặt, **không phải bác sĩ**. "
             f"KTC 95%: Clopper–Pearson (hiệu ứng thiết kế, cụm = tài liệu nguồn/URL, {D['clusters']} cụm); bootstrap "
             f"cụm (B = {res['n_boot']}, seed {res['seed']}) cho kappa.", "",
             "| Tiêu chí | Có / quyết định | Không rõ |", "|---|---|---|"]
    lines += [f"| {names[n]} | {pr(D[n])} | {D[n]['unsure']} |" for n in D_CRIT.values()]
    P = D["population"]
    lines += ["", f"- D3 chỉ trên mục có đơn vị: {pr(D['unit_has_unit'])}",
              f"- D4 quần thể: trùng hoàn toàn {pr(P['full'])}; hoàn toàn hoặc một phần {pr(P['full_or_partial'])}; "
              f"khác {pr(P['different'])}; không rõ {P['unsure']}",
              f"- Cặp đúng (D4 hoàn toàn/một phần và D5 Có): {pr(D['pair_ok'])}; tính Không rõ là sai: {pr(D['pair_ok_strict'])}",
              f"- Đúng mọi tiêu chí: {pr(D['all_ok'])} (trọng số danh nghĩa: {_vn(D['all_ok_w'])}); có ít nhất một "
              f"tiêu chí sai: {pr(D['any_wrong'])}",
              f"- Theo tầng: {D['by_stratum']}"]
    if "pop_ai_agree" in D:
        lines.append(f"- D4 người–AI (population_match): {pr(D['pop_ai_agree'])}; {D['pop_ai_confusion']}")
    lines += [f"- Người–người (D1, D2, D3, D5 gộp): {pr(D['human_human'].get('agree'))}; kappa {kp(D['human_human'])}",
              f"- Người–người D4: {pr(D['human_human_population'].get('agree'))}; kappa {kp(D['human_human_population'])}", ""]
    return "\n".join(lines)


def main_d(dry_run: bool = False, root: Path = ROOT) -> int:
    d = load_d(root)
    if d is None:
        print("Chưa rút mẫu phần D (review/coauthor_check/sample_D.csv): không tính, không ghi.")
        return 0
    if not d["human"]:
        print("Chưa có câu trả lời phần D (review/coauthor_check/human_labels_D.csv): không tính, không ghi.")
        return 0
    atoms = cc.load_atoms(root, {r["atom_id"] for r in d["D"].values()})
    ai_pop = {}
    for it, r in d["D"].items():
        rec = [f for f in atoms[r["atom_id"]].get("foreign") or [] if f.get("record_id") == r["record_id"]]
        ai_pop[it] = rec[0].get("population_match") if rec else None
    res = analyse_d(d, ai_pop=ai_pop)
    print(markdown_d(res))
    if res["missing"]:
        print(f"Chưa đủ phần D: thiếu {len(res['missing'])} mục ({', '.join(res['missing'][:8])} …): không ghi registry.")
        return 2 if not dry_run else 0
    if dry_run:
        return 0
    from vnsoc.numbers import put

    items = registry_items_d(res)
    for key, value, display in items:
        put(key, value, display, NOTE_D)
    od = cc.out_dir(root)
    (od / "agreement_D.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str) + "\n", encoding="utf-8")
    (od / "agreement_D.md").write_text(markdown_d(res), encoding="utf-8")
    print(f"registry: {len(items)} khóa coauthor.d_*; -> review/coauthor_check/agreement_D.{{json,md}}")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="scripts/analysis/coauthor_agreement.py")
    ap.add_argument("--dry-run", action="store_true", help="tính và in, không ghi registry hay tệp")
    ap.add_argument("--part-d", action="store_true", help="chỉ phần D bổ sung (nếu tác giả đã chọn thêm ở HGM2)")
    a = ap.parse_args(argv)
    if a.part_d:
        return main_d(a.dry_run)
    d = load()
    if not d["human"]:
        print("Chưa có câu trả lời của đồng tác giả (review/coauthor_check/human_labels.csv): không tính, không ghi.")
        return 0
    atoms = cc.load_atoms(ROOT, {r["atom_id"] for r in d["A"].values()})
    ai_status = {i: x.get("context_checked") == "pass" and bool(x.get("span_verified")) and cc.is_h1(x) for i, x in atoms.items()}
    res = analyse(d, ai_status=ai_status)
    print(markdown(res))
    if res["missing"]:
        print(f"Chưa đủ: thiếu {len(res['missing'])} mục ({', '.join(res['missing'][:8])} …): không ghi registry.")
        return 2 if not a.dry_run else 0
    if a.dry_run:
        return 0
    from vnsoc.numbers import put

    for key, value, display in registry_items(res):
        put(key, value, display, NOTE)
    od = cc.out_dir(ROOT)
    (od / "agreement.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str) + "\n", encoding="utf-8")
    (od / "agreement.md").write_text(markdown(res), encoding="utf-8")
    print(f"registry: {len(registry_items(res))} khóa coauthor.*; -> review/coauthor_check/agreement.{{json,md}}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
