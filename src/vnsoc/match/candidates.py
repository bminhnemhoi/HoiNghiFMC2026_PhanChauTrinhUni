"""Candidate foreign counterparts for main-study atoms (T3.3, step 1 — code only; an agent confirms each pair).

For every atom, the ForeignRecords of the same disease group (configs/foreign_groups.yaml) are scored:
  * hard filters: same value kind; for num the record's unit converts to the atom's unit (atom context, e.g. weight);
    for cat at least one label of the atom's cat_options; outside first-line (value kind drugs), when both the atom
    (intervention + condition) and the record topic name specific drugs, the two sets must share one (a paracetamol
    dose is not the counterpart of an N-acetylcysteine dose);
  * score: word overlap between the atom's condition/intervention/population text and the record's topic (Vietnamese
    folded, stop words removed), plus a bonus for shared drugs.
Selection (decision D34): among compatible records with score >= MIN_SCORE, the K best by word overlap and the K_COS best
by meaning (bge-m3 cosine of atom description and record topic, vnsoc.match.semantic) are united, then a floor drops a
candidate weak on BOTH measures (score < FLOOR_SCORE and cosine < FLOOR_COS). On the pilot's recorded foreign values
(76 reachable by the hard filters once the pilot atoms were re-found, 2/10/2026) word overlap alone at K = 8 recovered
70 (lists of near-identical anaphylaxis records pushed the right one to rank 10-20), cosine alone at K = 8 72, the
union 6 + 6 75 with about as many pairs (22,156 vs 21,799); the floor removed no recovered value.
What remains is written for the matching agents to accept or reject; nothing is attached to an atom here. Matching
sensitivity is measured afterwards on the pilot's recorded pairs (vnsoc.match.sensitivity).

  $PY -m vnsoc.match.candidates                     # -> data/interim/match_candidates.jsonl
"""
from __future__ import annotations

import functools
import json
import re
import sys
import unicodedata

import yaml

from vnsoc.paths import paths

K, K_COS = 6, 6                       # D34: top 6 by word overlap united with top 6 by cosine
MIN_SCORE = 0.25
FLOOR_SCORE, FLOOR_COS = 0.4, 0.6     # D34: drop a candidate only when weak on both measures
STOP = set("và hoặc của cho có không là với trong theo các những một người bệnh nhân mỗi lần ngày liều khi từ đến "
           "the of and or for in with to a an per dose patients patient adults adult".split())


def fold(s: str) -> str:
    s = unicodedata.normalize("NFD", (s or "").lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn").replace("đ", "d")
    return re.sub(r"[^a-z0-9 ]+", " ", s)


def tokens(s: str) -> set[str]:
    return {w for w in fold(s).split() if len(w) > 1 and w not in STOP}


def atom_text(a: dict) -> str:
    pop = " ".join(str(v) for v in (a.get("population") or {}).values())
    return " ".join([a.get("condition") or "", a.get("intervention") or "", a.get("disease") or "", pop])


_DRUG_TABLES: list = []


@functools.lru_cache(maxsize=None)
def named_drugs(text: str) -> frozenset[str]:
    """Specific INNs named in a free text (class tokens such as 'tenofovir' excluded); cached per text."""
    from vnsoc.normalize_vi import parse_drugs

    if not _DRUG_TABLES:
        from vnsoc.extract.verify_span import drug_tables

        _DRUG_TABLES.extend(drug_tables())
    syn, combos = _DRUG_TABLES
    return frozenset(n for n in parse_drugs(text or "", syn, combos).names if "|" not in n)


def same_drug_context(atom: dict, rec: dict) -> bool:
    """False when atom and record both name specific drugs and none is shared (value kind drugs excepted)."""
    if atom.get("value_kind") == "drugs":
        return True
    mine = named_drugs(f"{atom.get('intervention') or ''} {atom.get('condition') or ''}")
    theirs = named_drugs(rec.get("topic") or "")
    return not (mine and theirs) or bool(mine & theirs)


def convertible(it: dict, atom: dict) -> bool:
    from vnsoc import normalize_vi as nv

    return it.get("lo") is not None and nv.Num(float(it["lo"]), float(it["hi"]), it.get("unit") or atom.get("unit")).to(
        atom.get("unit"), atom.get("context") or {}) is not None


def compatible(atom: dict, rec: dict) -> bool:
    kind = atom.get("value_kind")
    items = rec.get("values") or []
    if not items or not same_drug_context(atom, rec):
        return False
    if kind == "num":
        # derived items (computed by the collector, flagged derived=True) never count in conflict status; an
        # unconvertible one must not hide the record's own values (acute store update, 2/10/2026: 7 records)
        prim = [it for it in items if not it.get("derived")]
        return bool(prim) and all(it.get("lo") is not None and convertible(it, atom) for it in prim)
    if kind == "bp":
        return all(it.get("sys") is not None for it in items)
    if kind == "schedule":
        return all(it.get("seq") for it in items)
    if kind == "drugs":
        return all(it.get("key_drugs") for it in items)   # a different first-line regimen is exactly a conflict
    if kind == "cat":
        labels = set((atom.get("cat_options") or {}).keys())
        return any(it.get("label") in labels for it in items)
    return False


def score(atom: dict, rec: dict) -> float:
    a, r = tokens(atom_text(atom)), tokens(rec.get("topic") or "")
    if not a or not r:
        return 0.0
    s = len(a & r) / min(len(a), len(r))
    if atom.get("value_kind") == "drugs":
        mine = {d for it in atom.get("vn") or [] for d in it.get("key_drugs") or []}
        theirs = {d for it in rec.get("values") or [] for d in it.get("key_drugs") or []}
        s += 0.3 * bool(mine & theirs)
    return round(s, 4)


def group_of(root=None) -> dict[str, str]:
    cfg = yaml.safe_load((paths(root).configs / "foreign_groups.yaml").read_text(encoding="utf-8"))
    return {doc: g for g, docs in cfg["groups"].items() for doc in docs}


def checked_records(root=None) -> dict[str, list[dict]]:
    """{group: records} from data/interim/foreign_parts/<group>.jsonl (pilot__<group>.jsonl = pilot import), keeping only
    records that passed the store check (record_id in data/interim/foreign_values.jsonl, vnsoc.match.foreign_store):
    a record rejected by the evidence check is never proposed, reviewed or attached."""
    P = paths(root)
    store = P.root / "data" / "interim" / "foreign_values.jsonl"
    ok = {json.loads(x)["record_id"] for x in store.read_text(encoding="utf-8").splitlines() if x.strip()} \
        if store.exists() else None
    recs: dict[str, list[dict]] = {}
    for f in sorted((P.root / "data" / "interim" / "foreign_parts").glob("*.jsonl")):
        g = f.stem.split("__", 1)[1] if f.stem.startswith("pilot__") else f.stem
        rows = [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines() if x.strip()]
        recs.setdefault(g, []).extend(r for r in rows if ok is None or r.get("record_id") in ok)
    return recs


def disease_keywords(root=None) -> dict[str, list[str]]:
    cfg = yaml.safe_load((paths(root).configs / "foreign_groups.yaml").read_text(encoding="utf-8"))
    return cfg.get("disease_keywords") or {}


def groups_for(atom: dict, groups: dict[str, str], keywords: dict[str, list[str]] | None = None,
               fields: tuple[str, ...] = ("disease", "condition")) -> list[str]:
    """The document's group first, then (D35) every other group whose keyword names the atom's disease (whole word),
    then (D35b, 2/10/2026) every group whose keyword names its condition — the pathogen or comorbidity context the
    disease field does not carry ('Viêm phổi … do Burkholderia pseudomallei (melioidosis)', 'Lao … ở người nhiễm HIV')."""
    out = [groups[atom["guideline"]]] if atom.get("guideline") in groups else []
    for field in fields:
        text = unicodedata.normalize("NFC", atom.get(field) or "").lower()
        for g, kws in (keywords or {}).items():
            if g not in out and any(re.search(r"(?<!\w)" + re.escape(unicodedata.normalize("NFC", k).lower()) + r"(?!\w)",
                                              text) for k in kws):
                out.append(g)
    return out


def _select(a: dict, pool: dict, k: int, min_score: float, cos, k_cos: int) -> list[dict]:
    scored = [(s, rid) for s, rid in sorted(((score(a, r), rid) for rid, r in pool.items() if compatible(a, r)),
                                            reverse=True) if s >= min_score]
    if cos is None:
        return [{"record_id": rid, "score": s} for s, rid in scored[:k]]
    both = [{"record_id": rid, "score": s, "cos": round(cos(a, pool[rid]), 4)} for s, rid in scored]
    by_cos = sorted(both, key=lambda x: (-x["cos"], x["record_id"]))[:k_cos]
    top = both[:k] + [x for x in by_cos if x not in both[:k]]
    return [x for x in top if x["score"] >= FLOOR_SCORE or x["cos"] >= FLOOR_COS]


def candidates(atoms: list[dict], records: dict[str, list[dict]], groups: dict[str, str],
               k: int = K, min_score: float = MIN_SCORE, cos=None, k_cos: int = K_COS,
               keywords: dict[str, list[str]] | None = None) -> list[dict]:
    """Compatible records per atom with score >= min_score: the k best by word overlap; with `cos(atom, record)` also
    the k_cos best by cosine (D34 union), then the D34 floor; each pair carries its score (and cosine). With
    `keywords` (D35) the selection is repeated, separately, in each further group naming the atom's disease, and
    appended (`group` stays the document's group; pairs from another group carry `group`)."""
    out = []
    for a in atoms:
        gs = groups_for(a, groups, keywords)
        top, seen = [], set()
        for i, g in enumerate(gs):
            pool = {r["record_id"]: r for r in records.get(g, [])}
            for x in _select(a, pool, k, min_score, cos, k_cos):
                if x["record_id"] not in seen:
                    seen.add(x["record_id"])
                    top.append(x if i == 0 else dict(x, group=g))
        if top:
            out.append({"atom_id": a["atom_id"], "group": gs[0], "candidates": top})
    return out


def main(argv=None) -> int:
    from vnsoc.extract.atoms_merge import load_parts

    P = paths()
    atoms = load_parts(P.root / "data" / "interim" / "atoms_parts")
    recs = checked_records()
    from vnsoc.match.semantic import cosine_fn, embed_all

    vec = embed_all([atom_text(a) for a in atoms] + [r.get("topic") or "" for rs in recs.values() for r in rs],
                    P.root / "data" / "cache" / "match_embeddings.npz")
    rows = candidates(atoms, recs, group_of(), cos=cosine_fn(vec), keywords=disease_keywords())
    out = P.root / "data" / "interim" / "match_candidates.jsonl"
    out.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    print(f"{len(atoms)} mẩu; {len(rows)} mẩu có ứng viên; {sum(len(r['candidates']) for r in rows)} cặp -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
