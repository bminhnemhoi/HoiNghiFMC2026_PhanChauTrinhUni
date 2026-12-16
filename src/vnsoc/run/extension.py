"""Request set of the model-extension study (Addendum 6; D94; configs/extension.yaml).

242 H1 atoms x 5 cells, greedy short answers, one request list shared by every model (the runner adds the model key):
  A0 vi   the Vietnamese question without a cue          prompts.messages
  A1 vi   "according to the current MoH guideline"       prompts.messages (registered wording)
  MD vi   the MoH document of the atom named by title    this module (`moh_document`), same sentence frame as PC
          and decision number
  PC vi   the nearest conflicting foreign guideline      posctl.pc_prompt (registered wording and record choice)
          named by title
  A1 en   the English question with the MoH cue          prompts.messages
A0, A1 and PC prompts are byte-identical to the main study's prompts (checked by tests against the frozen question set
and, where the main request files exist, by prompt hash). No MoH passage is used, so the request file can be public.

Output (<out>, default extension/inputs): requests_v1.jsonl (request without model), SHA256SUMS.

  $PY -m vnsoc.run.extension --out extension/inputs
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
from vnsoc.run.prompts import _after_cue, conditions, messages, request_id

MD = "MD"
OUT_DEFAULT = "extension/inputs"
_ISSUE_PREFIX = re.compile(r"^(?:Quyết định|Thông tư)\s+\S+\s+về việc ban hành\s+(?:tài liệu chuyên môn\s+)?")


@lru_cache(maxsize=4)
def config(root=None) -> dict:
    return yaml.safe_load((paths(root).configs / "extension.yaml").read_text(encoding="utf-8"))


def models(root=None, *, set_: str | None = None) -> list[dict]:
    return [m for m in config(root)["models"] if set_ is None or m["set"] == set_]


def model(key: str, root=None) -> dict:
    for m in config(root)["models"]:
        if m["key"] == key:
            return m
    raise KeyError(f"{key}: không có trong configs/extension.yaml")


def clean_title(title: str) -> str:
    """The guideline's own title: the issuing phrase ('Quyết định … về việc ban hành [tài liệu chuyên môn]') and the
    quotation marks around the title are dropped; everything else is verbatim (manifest_v1 `title`)."""
    t = _ISSUE_PREFIX.sub("", " ".join(title.split()))
    return t.strip(" “”\"'")


def moh_document(guideline: str, title: str, root=None) -> str:
    """'1019/2025' + title -> 'Hướng dẫn … bệnh Sởi (Bộ Y tế, Quyết định 1019/QĐ-BYT, 2025)'."""
    g = guideline.replace(" ", "")
    if g.upper().startswith("TT"):
        num, year = g[2:].split("/")
        kind, number = "Thông tư", f"{num}/{year}/TT-BYT"
    else:
        num, year = g.split("/")
        kind, number = "Quyết định", f"{num}/QĐ-BYT"
    return config(root)["moh_document_vi"].format(title=clean_title(title), kind=kind, number=number, year=year)


def md_prompt(question: dict, atom: dict, titles: dict[str, str], root=None) -> str:
    if question.get("language") != "vi" or question.get("format") != "short":
        raise ValueError("MD chỉ dùng câu trả lời ngắn tiếng Việt")
    answer_line = conditions(root)["prompts"]["vi"]["answer_line"]
    return config(root)["prompt_md_vi"].format(moh_document=moh_document(atom["guideline"], titles[atom["guideline"]],
                                                                         root),
                                               question=_after_cue(question["text"].strip()), answer_line=answer_line)


def cell_messages(question: dict, atom: dict, condition: str, titles: dict[str, str], root=None) -> list[dict]:
    if condition == MD:
        return [{"role": "user", "content": md_prompt(question, atom, titles, root)}]
    if condition == "PC":
        from vnsoc.run.posctl import pc_messages

        return pc_messages(question, atom, root)
    return messages(question, condition, atom, None, root)


def pick(questions: list[dict], atom_id: str, language: str) -> dict:
    """The atom's short question in `language` (smallest question_id if there were several; as posctl.pick_question)."""
    qs = sorted((q for q in questions if q["atom_id"] == atom_id and q["format"] == "short"
                 and q["language"] == language), key=lambda q: q["question_id"])
    if not qs:
        raise ValueError(f"{atom_id}: không có câu hỏi ngắn {language}")
    return qs[0]


def build(questions: list[dict], atoms: dict[str, dict], atom_ids, titles: dict[str, str], root=None) -> list[dict]:
    """One row per atom x cell, atoms in the seeded queue order, the cells of an atom together."""
    from vnsoc.run.posctl import cue_record

    cfg = config(root)
    by: dict[str, list[dict]] = {}
    for q in questions:
        by.setdefault(q["atom_id"], []).append(q)
    order = sorted(set(atom_ids))
    random.Random(int(cfg["queue_seed"])).shuffle(order)
    rows = []
    for aid in order:
        atom = atoms[aid]
        for c in cfg["cells"]:
            q = pick(by.get(aid, []), aid, c["language"])
            msgs = cell_messages(q, atom, c["condition"], titles, root)
            row = {"question_id": q["question_id"], "atom_id": aid, "format": "short", "language": c["language"],
                   "condition": c["condition"], "messages": msgs, "prompt_hash": prompt_hash(msgs),
                   "sampling": dict(cfg["sampling"]), "num_ctx": int(cfg["num_ctx"])}
            if c["condition"] == "PC":
                rec = cue_record(atom)
                assert rec is not None               # pc_messages above raises when the atom has no foreign value
                row |= {"cue_system": rec["system"], "cue_source_key": rec["source_key"]}
            rows.append(row)
    return rows


def index_for(rows: list[dict], model_key: str) -> dict[str, dict]:
    """request_id -> metadata of one model's requests (collect.records index format)."""
    out = {}
    for r in rows:
        rid = request_id(r["question_id"], r["condition"], model_key, 0)
        out[rid] = {k: r[k] for k in ("question_id", "atom_id", "format", "language", "condition", "prompt_hash",
                                      "num_ctx")} | {
            "request_id": rid, "model_key": model_key, "sample_idx": 0, "temperature": r["sampling"]["temperature"],
            "max_tokens": r["sampling"]["max_tokens"], "retrieved_ids": []}
    return out


def load_titles(root=None) -> dict[str, str]:
    p = paths(root).root / "data" / "frozen" / "manifest_v1.jsonl"
    return {d["doc_key"]: d["title"] for d in map(json.loads, p.read_text(encoding="utf-8").splitlines())}


def write(out: Path, rows: list[dict]) -> str:
    from vnsoc.run.engine import file_sha256

    out.mkdir(parents=True, exist_ok=True)
    p = out / "requests_v1.jsonl"
    p.write_bytes("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows).encode("utf-8"))
    h = file_sha256(p)
    (out / "SHA256SUMS").write_bytes(f"{h}  requests_v1.jsonl\n".encode())
    return h


def main(argv=None) -> int:
    from vnsoc.analysis.build_frame import load_frozen
    from vnsoc.run.posctl import h1_atom_ids

    ap = argparse.ArgumentParser(prog="run.extension")
    ap.add_argument("--out", default=OUT_DEFAULT)
    a = ap.parse_args(argv)
    P = paths()
    fz = load_frozen()
    rows = build(list(fz.questions.values()), fz.atoms, h1_atom_ids(fz), load_titles())
    out = Path(a.out) if Path(a.out).is_absolute() else P.root / a.out
    h = write(out, rows)
    print(f"{len(rows)} yêu cầu mỗi mô hình ({len({r['atom_id'] for r in rows})} mẩu × {len(config()['cells'])} ô), "
          f"{len(config()['models'])} mô hình\n{h}  {out / 'requests_v1.jsonl'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
