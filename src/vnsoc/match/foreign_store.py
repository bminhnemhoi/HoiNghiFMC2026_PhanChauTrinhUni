"""Versioned foreign reference store (T2.6): merge data/interim/foreign_parts/*.jsonl into
data/interim/foreign_values.jsonl and check every record by code.

A record is kept only when it is schema-valid (schemas.ForeignRecord), its page_sha256 names a cached source that is
not an anti-bot/interstitial page (vnsoc.match.sources.block_hashes) and every recorded number / key drug name is
found in that cached text (the same evidence check as the pilot, vnsoc.extract.pilot_merge.source_warnings). No
passage text is stored: every string field is at most 200 characters (legal rule: values + citation + locator only).

  $PY -m vnsoc.match.foreign_store            # merge + check -> foreign_values.jsonl, foreign_rejects.jsonl
  $PY -m vnsoc.match.foreign_store --only ckd # check one group's parts only, write nothing (safe while agents run)
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from vnsoc.paths import paths
from vnsoc.schemas import ForeignRecord

MAX_TEXT = 200


def long_text_fields(rec: dict) -> list[str]:
    """Names of string fields (incl. value 'text') longer than MAX_TEXT characters."""
    out = [k for k, v in rec.items() if isinstance(v, str) and len(v) > MAX_TEXT and k not in ("url",)]
    out += [f"values[{i}].text" for i, it in enumerate(rec.get("values") or [])
            if isinstance(it.get("text"), str) and len(it["text"]) > MAX_TEXT]
    return out


def noncanonical_units(rec: dict) -> list[str]:
    """Value units the reader would not convert because they are not written in canonical form ('hour' for 'h',
    'mg/24h' for 'mg/day'): unit conversion works on canonical names, so such a record silently fails the
    compatibility filter (pair review r5 hypertension 01, 2/10/2026)."""
    from vnsoc.normalize_vi import canon_unit

    return [f"{it['unit']!r} (chuẩn: {canon_unit(it['unit'])!r})" for it in rec.get("values") or []
            if it.get("unit") and canon_unit(it["unit"]) != it["unit"]]


DRUG_LABEL_RE = re.compile(r"\bSmPC\b|\bEPAR\b|Summary of Product Characteristics|FDA[- ]approved prescribing information|"
                           r"full prescribing information|highlights of prescribing information|package insert|DailyMed|"
                           r"accessdata\.fda\.gov|ema\.europa\.eu/en/documents/product-information", re.I)
#                          not "WHO Model Prescribing Information" (a WHO publication)


def drug_label_source(rec: dict) -> str | None:
    """A drug label (FDA prescribing information/package insert, DailyMed, EMA SmPC/EPAR product information) is not a
    value of a named foreign guideline system (prereg §3.1 item 3; DECISIONS D41(1), D43). WHO Model Formulary is a
    WHO publication and passes."""
    text = " ".join(str(rec.get(k) or "") for k in ("source", "url"))
    return "nguồn là nhãn thuốc (D41/D43), không phải hướng dẫn" if DRUG_LABEL_RE.search(text) else None


def first_version_after(rec: dict) -> str | None:
    """A first_version_date (earliest edition containing the value) that can only fall AFTER the record's own version
    date is an entry error: 'first' is compared at its first day, the version at its last day."""
    from vnsoc.match.atom_flags import cutoff_start, version_end

    first, ver = cutoff_start(rec.get("first_version_date")), version_end(rec.get("version_date"))
    if first and ver and first > ver:
        return f"first_version_date {rec['first_version_date']} sau version_date {rec['version_date']}"
    return None


def check_record(rec: dict, blocks: set[str], root=None) -> list[str]:
    from vnsoc.extract.pilot_merge import source_warnings

    probs = []
    try:
        ForeignRecord.model_validate(rec)
    except Exception as e:  # noqa: BLE001
        probs.append(f"schema: {str(e)[:200]}")
        return probs
    bad_units = noncanonical_units(rec)
    if bad_units:
        probs.append("đơn vị không chuẩn: " + "; ".join(bad_units))
    late = first_version_after(rec)
    if late:
        probs.append(late)
    label = drug_label_source(rec)
    if label:
        probs.append(label)
    long = long_text_fields(rec)
    if long:
        probs.append(f"trường chữ > {MAX_TEXT} ký tự (có thể là đoạn văn nguồn): {long}")
    atom_like = {"foreign": [{"source": rec["source"], "page_sha256": rec["page_sha256"], "values": rec["values"]}]}
    probs += source_warnings(atom_like, blocks, root)
    return probs


def load_parts(d: Path) -> list[dict]:
    rows = []
    for f in sorted(d.glob("*.jsonl")):
        rows += [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines() if x.strip()]
    return rows


def main(argv=None) -> int:
    import argparse

    from vnsoc.match.sources import block_hashes

    ap = argparse.ArgumentParser(prog="python -m vnsoc.match.foreign_store")
    ap.add_argument("--only", help="check the parts of this group (<group>.jsonl, pilot__<group>.jsonl); write nothing")
    args = ap.parse_args(argv)
    P = paths()
    parts = P.root / "data" / "interim" / "foreign_parts"
    rows = load_parts(parts)
    blocks = block_hashes()
    if args.only:
        mine = [json.loads(x) for f in (parts / f"{args.only}.jsonl", parts / f"pilot__{args.only}.jsonl") if f.exists()
                for x in f.read_text(encoding="utf-8").splitlines() if x.strip()]
        ids = [r.get("record_id") for r in rows]
        bad = 0
        for r in mine:
            probs = check_record(r, blocks) + (["record_id trùng"] if ids.count(r.get("record_id")) > 1 else [])
            if probs:
                bad += 1
                print(f"  LOẠI {r.get('record_id')}: {'; '.join(probs)[:300]}")
        print(f"{args.only}: {len(mine)} bản ghi, {bad} bị loại (không ghi tệp)")
        return 1 if bad else 0
    keep, bad, seen = [], [], set()
    for r in rows:
        probs = check_record(r, blocks)
        if r.get("record_id") in seen:
            probs.append("record_id trùng")
        seen.add(r.get("record_id"))
        (bad if probs else keep).append((r, probs))
    out = P.root / "data" / "interim" / "foreign_values.jsonl"
    out.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r, _ in keep), encoding="utf-8")
    rej = P.root / "data" / "interim" / "foreign_rejects.jsonl"
    rej.write_text("".join(json.dumps({"record_id": r.get("record_id"), "problems": p}, ensure_ascii=False) + "\n"
                           for r, p in bad), encoding="utf-8")
    by = {}
    for r, _ in keep:
        by[r["system"]] = by.get(r["system"], 0) + 1
    print(f"giữ {len(keep)} bản ghi {by}; loại {len(bad)} (xem {rej.name})")
    for r, p in bad[:30]:
        print(f"  LOẠI {r.get('record_id')}: {'; '.join(p)[:300]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
