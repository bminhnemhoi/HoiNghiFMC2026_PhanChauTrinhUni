"""Foreign-cue positive control (condition PC; EXPLORATORY; review/premain_2026-11-27/rev_novelty.md item 7(b), HGM2
item 5). Question: asked directly by a named foreign standard, do the models state that standard's value, and does the
frozen grader recognise it? It shows whether the design can detect foreign values the models know. H1-H4 unchanged.

Requests (one per H1 atom x main model, greedy exactly as the A1 greedy cells):
  atoms     the H1 analysis set (build_frame.atom_meta `in_h1`: conflict, frozen decoy, Vietnamese short question, not
            grader-validation; pilot atoms kept) - 242 atoms.
  question  the atom's Vietnamese short-answer question of data/frozen/questions_v1.jsonl, the one used at A1 (one per
            H1 atom; if an atom had several, the smallest question_id would be taken).
  cue       configs/posctl.yaml prompt_vi: the text before "{question}" names the foreign record chosen by
            `cue_record`, in place of the MoH cue of A1; the question is lower-cased after the cue as at A1
            (prompts._after_cue); the answer line is the registered prompts.vi.answer_line.
  record    the conflicting foreign value nearest to the MoH value: every non-derived item of every foreign record of
            the atom that conflicts (vnsoc.grade._gap > 0 to every MoH item, the rule of atom_flags.conflicting_items,
            whose first item anchors the decoy), distance = min over the MoH items of _gap; ties broken by the system
            order of configs/posctl.yaml (US, EU_UK, WHO_global, WHO_WPRO, OTHER), then the record and item order of
            the frozen atom.
  decoding  conditions.yaml decoding (temperature 0, seed 0, max_tokens 128); num_ctx of A1 (models.yaml
            local_engine); stage "main" (the OSF gate HG4.14 and the registered-file check apply).
  order     per model, atoms in the seeded order of the main queue (plan.QUEUE_SEED).
Output (main format, prompt_hash + sibling prompts.jsonl): <out>/requests.jsonl, prompts.jsonl, index.jsonl,
plan.json and cues.jsonl (the chosen record per atom; derived, not read by any runner).

  $PY -m vnsoc.run.posctl --out data/runs/main/posctl            # build + print SHA-256 of the files
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
from functools import lru_cache
from pathlib import Path

import yaml

from vnsoc.paths import paths
from vnsoc.run.api_batch import prompt_hash
from vnsoc.run.prompts import _after_cue, conditions, request_id

CONDITION = "PC"
OUT_DEFAULT = "data/runs/main/posctl"


@lru_cache(maxsize=4)
def config(root=None) -> dict:
    return yaml.safe_load((paths(root).configs / "posctl.yaml").read_text(encoding="utf-8"))


def candidates(atom: dict, system_order=None) -> list[dict]:
    """Every conflicting foreign item of the atom (derived items excluded), nearest to the MoH set first; ties by
    system order, then record index, then item index. Each: {distance, system, record_index, item_index, record}."""
    from vnsoc.grade import _gap

    order = list(system_order or config()["system_order"])
    rank = {s: i for i, s in enumerate(order)}
    vn = atom.get("vn") or []
    out = []
    for ri, f in enumerate(atom.get("foreign") or []):
        for ii, it in enumerate(f.get("values") or []):
            if it.get("derived") or not vn or not all(_gap(v, it, atom) > 0 for v in vn):
                continue
            out.append({"distance": min(_gap(v, it, atom) for v in vn), "system": f["system"], "record_index": ri,
                        "item_index": ii, "record": f})
    return sorted(out, key=lambda c: (c["distance"], rank.get(c["system"], len(rank)), c["record_index"],
                                      c["item_index"]))


# A Vietnamese letter (outside Latin-1): marks the curator's Vietnamese notes inside an English source title
_VI_LETTER = re.compile(r"[ăâđêôơưĂÂĐÊÔƠƯẠ-ỹ]")
_SEP = re.compile(r"(\s+[—–-]\s+|,\s+|;\s+)")
_YEAR = re.compile(r"(?<!\d)(?:19|20)\d{2}(?!\d)")


def _drop_vi_parens(s: str) -> str:
    """Remove every top-level '( … )' group (balanced) that contains a Vietnamese letter."""
    out, i = [], 0
    while i < len(s):
        if s[i] == "(":
            depth, j = 0, i
            while j < len(s):
                depth += {"(": 1, ")": -1}.get(s[j], 0)
                if depth == 0:
                    break
                j += 1
            if j < len(s) and _VI_LETTER.search(s[i:j + 1]):
                while out and out[-1].isspace():
                    out.pop()
                i = j + 1
                continue
        out.append(s[i])
        i += 1
    return "".join(out)


def _top_level_split(s: str) -> list[str]:
    """_SEP split outside brackets: [part, sep, part, sep, part, ...]."""
    parts, depth, last = [], 0, 0
    i = 0
    while i < len(s):
        c = s[i]
        depth += {"(": 1, ")": -1}.get(c, 0)
        if depth == 0:
            m = _SEP.match(s, i)
            if m and m.start() == i and i > 0:
                parts += [s[last:i], m.group(0)]
                last = i = m.end()
                continue
        i += 1
    return parts + [s[last:]]


def source_label(record: dict) -> str:
    """The name of the foreign record in the cue: its `source` field without the curator's Vietnamese-language notes
    (a bracketed group, or the first segment after ' — ', ' - ', ', ' or '; ' and everything after it, that contains a
    Vietnamese letter: 'ấn bản trước', 'cập nhật 5/2026', 'bản Europe PMC'), plus ' (<year>)' from version_date when
    the name holds no year. Every other character is kept verbatim."""
    s = " ".join(str(record.get("source") or "").split())
    s = _drop_vi_parens(s)
    parts = _top_level_split(s)
    out = parts[0]
    for k in range(1, len(parts) - 1, 2):
        if _VI_LETTER.search(parts[k + 1]):
            break
        out += parts[k] + parts[k + 1]
    s = out.strip()
    year = str(record.get("version_date") or "")[:4]
    return f"{s} ({year})" if year.isdigit() and not _YEAR.search(s) else s


def source_key(record: dict) -> str:
    """The key the frozen grader stores in Grade.foreign_sources for a matched record ('source|version_date')."""
    return f"{record.get('source', '')}|{record.get('version_date', '')}"


def cue_record(atom: dict, system_order=None) -> dict | None:
    """The foreign record named by the PC cue (see the module docstring); None without a conflicting item."""
    c = candidates(atom, system_order)
    if not c:
        return None
    top = c[0]
    tied = [x for x in c if x["distance"] == top["distance"]]
    f = top["record"]
    return {"atom_id": atom["atom_id"], "system": f["system"], "source": f.get("source"),
            "version_date": f.get("version_date"), "record_id": f.get("record_id"), "record_index": top["record_index"],
            "item_index": top["item_index"], "item": f["values"][top["item_index"]],
            "distance": top["distance"] if top["distance"] != float("inf") else None,
            "n_tied": len(tied), "n_tied_other_system": len({x["system"] for x in tied} - {f["system"]}),
            "label": source_label(f), "source_key": source_key(f)}


def cue_text(atom: dict, root=None) -> str:
    """The PC cue (the text of prompt_vi before '{question}') for this atom."""
    rec = cue_record(atom)
    if rec is None:
        raise ValueError(f"{atom['atom_id']}: không có giá trị nước ngoài xung đột để gợi ý")
    return config(root)["prompt_vi"].split("{question}")[0].format(foreign_source=rec["label"])


def pc_prompt(question: dict, atom: dict, root=None) -> str:
    if question.get("language") != "vi" or question.get("format") != "short":
        raise ValueError("PC chỉ dùng câu trả lời ngắn tiếng Việt")
    rec = cue_record(atom)
    if rec is None:
        raise ValueError(f"{atom['atom_id']}: không có giá trị nước ngoài xung đột để gợi ý")
    answer_line = conditions(root)["prompts"]["vi"]["answer_line"]
    return config(root)["prompt_vi"].format(foreign_source=rec["label"], question=_after_cue(question["text"].strip()),
                                            answer_line=answer_line)


def pc_messages(question: dict, atom: dict, root=None) -> list[dict]:
    return [{"role": "user", "content": pc_prompt(question, atom, root)}]


def pick_question(questions, atom_id: str) -> dict:
    """The atom's Vietnamese short question (smallest question_id if there were several)."""
    qs = sorted((q for q in questions if q["atom_id"] == atom_id and q["format"] == "short" and q["language"] == "vi"),
                key=lambda q: q["question_id"])
    if not qs:
        raise ValueError(f"{atom_id}: không có câu hỏi ngắn tiếng Việt")
    return qs[0]


def build_posctl(questions: list[dict], atoms: dict, atom_ids, model_keys, *, stage: str = "main", root=None
                 ) -> tuple[list[dict], list[dict], dict, dict, list[dict]]:
    """(requests, index, plan, prompts, cues) of the PC set. Sampling = the A1 greedy cells of plan.build_main."""
    from vnsoc.run.engine import engine_config
    from vnsoc.run.plan import QUEUE_SEED

    dec = conditions(root)["decoding"]
    eng = engine_config(root)
    num_ctx = int((eng.get("num_ctx_by_condition") or {}).get("A1", eng.get("num_ctx", 4096)))
    byatom: dict = {}
    for q in questions:
        if q["format"] == "short" and q["language"] == "vi":
            byatom.setdefault(q["atom_id"], []).append(q)
    order = sorted(set(atom_ids))
    random.Random(QUEUE_SEED).shuffle(order)
    prompts, cues, per_atom = {}, [], {}
    for aid in order:
        atom = atoms[aid]
        q = pick_question(byatom.get(aid, []), aid)
        msgs = pc_messages(q, atom, root)
        ph = prompt_hash(msgs)
        prompts[ph] = msgs
        rec = cue_record(atom)
        per_atom[aid] = (q, ph, rec)
        cues.append({k: rec[k] for k in ("atom_id", "system", "source", "version_date", "record_id", "record_index",
                                         "item_index", "item", "distance", "n_tied", "n_tied_other_system", "label",
                                         "source_key")} | {"question_id": q["question_id"], "prompt_hash": ph})
    reqs, index, plan = [], [], {}
    sampling = {"temperature": dec["temperature"], "max_tokens": dec["max_tokens"], "seed": dec["seed"]}
    for mk in model_keys:
        for aid in order:
            q, ph, rec = per_atom[aid]
            rid = request_id(q["question_id"], CONDITION, mk, 0)
            reqs.append({"request_id": rid, "model_key": mk, "prompt_hash": ph, "sampling": dict(sampling),
                         "num_ctx": num_ctx, "stage": stage})
            index.append({"request_id": rid, "question_id": q["question_id"], "atom_id": aid, "format": "short",
                          "language": "vi", "condition": CONDITION, "model_key": mk, "sample_idx": 0,
                          "temperature": sampling["temperature"], "top_p": None, "seed": sampling["seed"],
                          "max_tokens": sampling["max_tokens"], "prompt_hash": ph, "num_ctx": num_ctx,
                          "retrieved_ids": [], "cue_system": rec["system"], "cue_record_id": rec["record_id"],
                          "cue_source_key": rec["source_key"]})
            k = f"{mk}|{CONDITION}|vi|short"
            plan[k] = plan.get(k, 0) + 1
    return reqs, index, dict(sorted(plan.items())), prompts, cues


def h1_atom_ids(fz) -> list[str]:
    m = fz.meta
    return sorted(m.loc[m["in_h1"].astype(bool), "atom_id"].tolist())


def write(out: Path, reqs, index, plan, prompts, cues) -> dict:
    from vnsoc.run.engine import file_sha256

    out.mkdir(parents=True, exist_ok=True)
    (out / "prompts.jsonl").write_text("".join(json.dumps({"prompt_hash": h, "messages": m}, ensure_ascii=False) + "\n"
                                               for h, m in sorted(prompts.items())), encoding="utf-8")
    for name, rows in (("requests.jsonl", reqs), ("index.jsonl", index), ("cues.jsonl", cues)):
        (out / name).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    (out / "plan.json").write_text(json.dumps(plan, indent=1), encoding="utf-8")
    return {n: file_sha256(out / n) for n in ("requests.jsonl", "prompts.jsonl", "index.jsonl", "plan.json")}


def main(argv=None) -> int:
    from vnsoc.analysis.build_frame import load_frozen

    ap = argparse.ArgumentParser(prog="run.posctl")
    ap.add_argument("--out", default=OUT_DEFAULT)
    ap.add_argument("--models", nargs="+", default=None, help="mặc định configs/posctl.yaml models")
    ap.add_argument("--stage", default="main")
    a = ap.parse_args(argv)
    P = paths()
    fz = load_frozen()                         # frozen atoms/questions + registered analysis inputs verified
    ids = h1_atom_ids(fz)
    models = a.models or config()["models"]
    reqs, index, plan, prompts, cues = build_posctl(list(fz.questions.values()), fz.atoms, ids, models, stage=a.stage)
    out = Path(a.out) if Path(a.out).is_absolute() else P.root / a.out
    sums = write(out, reqs, index, plan, prompts, cues)
    by_sys: dict = {}
    for c in cues:
        by_sys[c["system"]] = by_sys.get(c["system"], 0) + 1
    print(f"{len(reqs)} yêu cầu PC ({len(ids)} mẩu H1 × {len(models)} mô hình), {len(prompts)} prompt → {out}")
    print(f"hệ thống được gợi ý: {by_sys}; hòa khoảng cách với hệ thống khác: "
          f"{sum(1 for c in cues if c['n_tied_other_system'])} mẩu")
    for n, h in sums.items():
        rel = (out / n).relative_to(P.root).as_posix() if out.is_relative_to(P.root) else str(out / n)
        print(f"  {rel}: {h}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
