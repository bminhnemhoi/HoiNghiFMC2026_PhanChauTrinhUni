"""Request set of the cue session (experiment id "cue"; configs/cuespec.yaml).

Fixed design: review/method_upgrade_2026-12-23/cue_session_spec.md. 242 H1 atoms x 9 cells, Vietnamese short answers,
the registered main decoding in every cell, one request list shared by the three main models:
  A0   the question without a cue                          prompts.messages            (registered, configs/conditions.yaml)
  A1   "according to the current MoH guideline"            prompts.messages            (registered)
  MD   the MoH document of the atom named by title         copied from the MD rows of extension/inputs/requests_v1.jsonl
                                                           (Addendum 6) and rebuilt with extension.cell_messages
  PC   the nearest conflicting foreign guideline named     posctl.pc_messages          (registered, configs/posctl.yaml)
  PX   the PC frame with the PC label of ANOTHER item      posctl.config()["prompt_vi"] + `px_assign` (new control)
  GI   a generic international cue in the PC frame         configs/cuespec.yaml new_sentences (NEW sentence)
  EX   an explicit exclusion instruction naming bodies     configs/cuespec.yaml new_sentences (NEW sentence)
  EN   the same instruction naming no foreign body         configs/cuespec.yaml new_sentences (NEW sentence)
  A0b  the A0 prompt a second time, in block "dup"         duplicate for the A/A control
No registered template is typed in this module or in configs/cuespec.yaml: registered builders are imported. No MoH
passage is used (no A2 or A3 material), so the request file holds questions and document titles only.

GI, EX and EN are drafts until the author approves them (configs/cuespec.yaml `sentences_approved`); `require_approved`
is the check a runner or a filing step calls. This module sends nothing and reads no model output.

Output (<out>, default experiments/cue/inputs): requests_v1.jsonl (2,178 rows, model-free), px_cues.jsonl (the PX
assignment, 242 rows), SHA256SUMS. A second run leaves every byte unchanged.

  $PY -m vnsoc.run.cuespec build            # write the three files
  $PY -m vnsoc.run.cuespec build --check    # rebuild in memory, compare with the files, write nothing
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import random
import string
import sys
from collections import Counter
from functools import lru_cache
from pathlib import Path

import yaml

from vnsoc.paths import paths
from vnsoc.run import posctl
from vnsoc.run.api_batch import prompt_hash
from vnsoc.run.prompts import _after_cue, conditions, messages, request_id

EXPERIMENT = "cue"
USER_KEYS = ["role", "content"]
ANCHORED = ("registered_condition", "extension_md", "posctl")    # cell sources with a registered prompt


class CueSpecError(RuntimeError):
    """The build differs from the fixed design: stop and report, never relax a rule."""


class NotApproved(RuntimeError):
    """The new sentences (GI, EX, EN) have not been approved by the author."""


@lru_cache(maxsize=4)
def config(root=None) -> dict:
    return yaml.safe_load((paths(root).configs / "cuespec.yaml").read_text(encoding="utf-8"))


def require_approved(root=None) -> None:
    """Raise NotApproved while configs/cuespec.yaml says the author has not approved GI, EX and EN."""
    if config(root).get("sentences_approved") is not True:
        raise NotApproved("configs/cuespec.yaml sentences_approved is not true: GI, EX and EN are drafts; "
                          "the request file must not be filed or sent to a model")


# ------------------------------------------------------------------ design constants
def cells(root=None) -> list[dict]:
    return [dict(c) for c in config(root)["cells"]]


def cell_codes(root=None, block: str | None = None) -> list[str]:
    return [c["code"] for c in cells(root) if block is None or c["block"] == block]


def sampling(root=None) -> dict:
    """The registered main decoding (configs/conditions.yaml `decoding`), key order of the main request rows."""
    dec = conditions(root)["decoding"]
    s = {"temperature": dec["temperature"], "max_tokens": dec["max_tokens"], "seed": dec["seed"]}
    if s != config(root)["sampling"]:
        raise CueSpecError(f"configs/cuespec.yaml sampling {config(root)['sampling']} differs from the registered "
                           f"decoding {s}")
    return s


def num_ctx(root=None) -> int:
    from vnsoc.run.engine import engine_config

    eng = engine_config(root)
    n = int(eng["num_ctx"])
    cfg = config(root)
    special = set(eng.get("num_ctx_by_condition") or {}) & {c["condition"] for c in cfg["cells"]}
    if n != int(cfg["num_ctx"]) or special:
        raise CueSpecError(f"num_ctx {cfg['num_ctx']} differs from configs/models.yaml local_engine ({n}; {special})")
    return n


def check_config(root=None) -> None:
    """The config must agree with itself and with the registered values it refers to."""
    from vnsoc.run.engine import engine_config
    from vnsoc.run.plan import QUEUE_SEED

    cfg, bad = config(root), []
    cs = cfg["cells"]
    codes = [c["code"] for c in cs]
    if len(set(codes)) != len(codes) or len(codes) != int(cfg["totals"]["cells"]):
        bad.append(f"cells: {codes}")
    if cfg["queue"]["rotation"] != [c["code"] for c in cs if c["block"] == "main"]:
        bad.append("queue.rotation is not the list of main-block cells")
    if cfg["queue"]["dup_block"] != [c["code"] for c in cs if c["block"] == "dup"]:
        bad.append("queue.dup_block is not the list of dup-block cells")
    for c in cs:
        if c["source"] == "duplicate":
            of = next((x for x in cs if x["code"] == c.get("of")), None)
            if of is None or of["condition"] != c["condition"] or of["block"] != "main":
                bad.append(f"cell {c['code']}: duplicate of {c.get('of')}")
        elif c["condition"] != c["code"]:
            bad.append(f"cell {c['code']}: condition {c['condition']}")
        if c["source"] == "new_sentence" and c["code"] not in cfg["new_sentences"]:
            bad.append(f"cell {c['code']}: no new sentence")
    if int(cfg["queue"]["seed"]) != QUEUE_SEED:
        bad.append(f"queue.seed {cfg['queue']['seed']} is not plan.QUEUE_SEED {QUEUE_SEED}")
    eng = engine_config(root)
    if str(cfg["engine"]["ollama_version"]) != str(eng["ollama_version"]):
        bad.append(f"ollama_version {cfg['engine']['ollama_version']} is not the registered {eng['ollama_version']}")
    if list(cfg["models"]) != list(posctl.config(root)["models"]) or set(cfg["models"]) - set(eng["pins"]):
        bad.append(f"models {cfg['models']} are not the three pinned main models")
    if cfg["language"] != "vi" or cfg["format"] != "short":
        bad.append("language/format must be vi/short")
    frame = posctl.config(root)["prompt_vi"]
    for code, s in cfg["new_sentences"].items():
        t = s["template_vi"]
        fields = sorted(f for _, f, _, _ in string.Formatter().parse(t) if f is not None)
        if fields != ["answer_line", "question"] or not t.endswith(", {question}\n{answer_line}"):
            bad.append(f"new sentence {code}: must end with ', {{question}}\\n{{answer_line}}' and hold no other field")
        if s.get("frame") == "posctl" and t != frame.replace("{foreign_source}", s["frame_label_vi"]):
            bad.append(f"new sentence {code}: not the registered PC frame with the label {s['frame_label_vi']!r}")
    if bad:
        raise CueSpecError("configs/cuespec.yaml: " + "; ".join(bad))
    sampling(root)
    num_ctx(root)


def row_key(question_id: str, cell: str) -> str:
    """Model-free row key of the request file."""
    return f"{question_id}|{cell}"


# ------------------------------------------------------------------ prompts
def _vi_short(question: dict) -> str:
    if question.get("language") != "vi" or question.get("format") != "short":
        raise ValueError("the cue session uses Vietnamese short questions only")
    return question["text"].strip()


def _answer_line(root=None) -> str:
    return conditions(root)["prompts"]["vi"]["answer_line"]


def frame_messages(question: dict, source_label: str, root=None) -> list[dict]:
    """The registered PC sentence frame (configs/posctl.yaml prompt_vi) with `source_label` as the named source.
    With the item's own PC label this is posctl.pc_messages; PX passes the donor item's label."""
    q = _vi_short(question)
    text = posctl.config(root)["prompt_vi"].format(foreign_source=source_label, question=_after_cue(q),
                                                   answer_line=_answer_line(root))
    return [{"role": "user", "content": text}]


def sentence_messages(question: dict, cell: str, root=None) -> list[dict]:
    """A NEW sentence of configs/cuespec.yaml (GI, EX, EN); question and answer line are filled as at A1 and PC."""
    q = _vi_short(question)
    text = config(root)["new_sentences"][cell]["template_vi"].format(question=_after_cue(q),
                                                                     answer_line=_answer_line(root))
    return [{"role": "user", "content": text}]


def extension_rows(root=None) -> dict[tuple[str, str], dict]:
    """(question_id, condition) -> Vietnamese row of the Addendum 6 request file (read-only; SHA-256 checked)."""
    from vnsoc.run.engine import file_sha256

    src = config(root)["md_source"]
    p = paths(root).root / src["path"]
    got = file_sha256(p)
    if got != src["sha256"]:
        raise CueSpecError(f"{src['path']}: SHA-256 {got[:12]} is not the registered {src['sha256'][:12]}")
    out = {}
    for x in p.read_text(encoding="utf-8").splitlines():
        if x.strip():
            r = json.loads(x)
            if r["language"] == "vi":
                out[(r["question_id"], r["condition"])] = r
    n = sum(1 for _, c in out if c == src["condition"])
    if n != int(src["n_rows"]):
        raise CueSpecError(f"{src['path']}: {n} {src['condition']} rows, expected {src['n_rows']}")
    return out


# ------------------------------------------------------------------ PX assignment
def px_assign(atoms: dict, atom_ids, root=None) -> dict[str, dict]:
    """Donor item of every item for the mismatched-source cell PX (spec section 4; configs/cuespec.yaml `px`).

    Items in ascending atom_id order, one random.Random(seed) created once. Eligible donors of item i: the items
    j != i that share no disease group with i and whose registered PC label is not the label of any foreign record
    of i. The rule is never relaxed: an item without a disease group or without an eligible donor stops the build.
    Returns atom_id -> {donor_atom_id, own_label, px_label, donor_system, n_eligible}."""
    from vnsoc.match import candidates

    H = sorted(set(atom_ids))
    grp, kws = candidates.group_of(root), candidates.disease_keywords(root)
    G, L, S, OWN = {}, {}, {}, {}
    for a in H:
        G[a] = set(candidates.groups_for(atoms[a], grp, kws))
        if not G[a]:
            raise CueSpecError(f"{a}: no disease group (configs/foreign_groups.yaml)")
        rec = posctl.cue_record(atoms[a])
        if rec is None:
            raise CueSpecError(f"{a}: no conflicting foreign record to name")
        L[a], S[a] = rec["label"], rec["system"]
        OWN[a] = {posctl.source_label(f) for f in atoms[a].get("foreign") or []}
    rng = random.Random(int(config(root)["px"]["seed"]))
    out = {}
    for i in H:
        E = [j for j in H if j != i and G[i].isdisjoint(G[j]) and L[j] not in OWN[i]]
        if not E:
            raise CueSpecError(f"{i}: no eligible PX donor")
        d = rng.choice(E)
        out[i] = {"donor_atom_id": d, "own_label": L[i], "px_label": L[d], "donor_system": S[d], "n_eligible": len(E)}
    return out


def px_digest(assign: dict[str, dict]) -> str:
    """SHA-256 (UTF-8) of "<atom_id>\\t<donor_atom_id>\\n" over ascending atom_id: the check value of the plan."""
    return hashlib.sha256("".join(f"{i}\t{assign[i]['donor_atom_id']}\n" for i in sorted(assign)).encode("utf-8")
                          ).hexdigest()


# ------------------------------------------------------------------ build
def queue_order(atom_ids, root=None) -> list[str]:
    """Sorted ids shuffled with random.Random(queue.seed): the order of posctl.build_posctl and extension.build."""
    order = sorted(set(atom_ids))
    random.Random(int(config(root)["queue"]["seed"])).shuffle(order)
    return order


def build(questions: list[dict], atoms: dict[str, dict], atom_ids, titles: dict[str, str], root=None
          ) -> tuple[list[dict], list[dict]]:
    """(request rows in queue order, PX assignment rows in ascending atom_id order)."""
    from vnsoc.run import extension as rx

    check_config(root)
    cfg = config(root)
    samp, nctx = sampling(root), num_ctx(root)
    by_code = {c["code"]: c for c in cfg["cells"]}
    ext = extension_rows(root)
    byatom: dict[str, list[dict]] = {}
    for q in questions:
        if q["format"] == "short" and q["language"] == "vi":
            byatom.setdefault(q["atom_id"], []).append(q)
    ids = sorted(set(atom_ids))
    assign = px_assign(atoms, ids, root)
    per: dict[str, tuple[dict, dict[str, list[dict]]]] = {}
    for aid in ids:
        atom = atoms[aid]
        q = posctl.pick_question(byatom.get(aid, []), aid)
        qid = q["question_id"]
        m: dict[str, list[dict]] = {}
        for c in cfg["cells"]:
            code, src = c["code"], c["source"]
            if src == "registered_condition":
                m[code] = messages(q, code, atom, None, root)
            elif src == "extension_md":
                row = ext.get((qid, code))
                if row is None or row["atom_id"] != aid or row["format"] != "short":
                    raise CueSpecError(f"{qid}: no {code} row in {cfg['md_source']['path']}")
                m[code] = copy.deepcopy(row["messages"])
                if m[code] != rx.cell_messages(q, atom, rx.MD, titles, root):
                    raise CueSpecError(f"{qid}: the {code} row differs from extension.cell_messages")
            elif src == "posctl":
                m[code] = posctl.pc_messages(q, atom, root)
                if m[code] != frame_messages(q, assign[aid]["own_label"], root):
                    raise CueSpecError(f"{qid}: PC frame with the own label differs from posctl.pc_messages")
            elif src == "posctl_frame_donor":
                m[code] = frame_messages(q, assign[aid]["px_label"], root)
            elif src == "new_sentence":
                m[code] = sentence_messages(q, code, root)
            elif src == "duplicate":
                m[code] = copy.deepcopy(m[c["of"]])
            else:
                raise CueSpecError(f"cell {code}: unknown source {src}")
            if src in ANCHORED:
                # anchor in a tracked registered file: the Addendum 6 rows carry the main-study A0, A1 and PC prompts
                anchor = ext.get((qid, c["condition"]))
                if anchor is None or anchor["prompt_hash"] != prompt_hash(m[code]):
                    raise CueSpecError(f"{qid}: the {code} prompt is not the one of {cfg['md_source']['path']}")
        per[aid] = (q, m)

    rows: list[dict] = []

    def emit(aid: str, code: str) -> None:
        q, m = per[aid]
        c = by_code[code]
        rows.append({"request_id": row_key(q["question_id"], code), "question_id": q["question_id"], "atom_id": aid,
                     "condition": c["condition"], "language": cfg["language"], "format": cfg["format"],
                     "messages": m[code], "prompt_hash": prompt_hash(m[code]), "sampling": dict(samp),
                     "num_ctx": nctx, "cell": code, "block": c["block"]})

    order = queue_order(ids, root)
    rot = list(cfg["queue"]["rotation"])
    for r, aid in enumerate(order):
        k = r % len(rot)
        for code in rot[k:] + rot[:k]:
            emit(aid, code)
    for aid in order:
        for code in cfg["queue"]["dup_block"]:
            emit(aid, code)
    px_rows = [{"atom_id": i, "own_label": a["own_label"], "donor_atom_id": a["donor_atom_id"],
                "px_label": a["px_label"], "donor_system": a["donor_system"], "n_eligible": a["n_eligible"],
                "prompt_hash": prompt_hash(per[i][1]["PX"])} for i, a in sorted(assign.items())]
    return rows, px_rows


def validate_row(row: dict, root=None) -> None:
    """Raise ValueError unless `row` has the fixed shape of a request row (spec section 5)."""
    cfg = config(root)
    by_code = {c["code"]: c for c in cfg["cells"]}
    rid = row.get("request_id")
    if list(row) != list(cfg["row_keys"]):
        raise ValueError(f"{rid}: keys {list(row)}")
    c = by_code.get(row["cell"])
    if c is None or row["block"] != c["block"] or row["condition"] != c["condition"]:
        raise ValueError(f"{rid}: cell/block/condition {row['cell']}/{row['block']}/{row['condition']}")
    if rid != row_key(row["question_id"], row["cell"]):
        raise ValueError(f"{rid}: request_id is not '<question_id>|<cell>'")
    if row["language"] != cfg["language"] or row["format"] != cfg["format"]:
        raise ValueError(f"{rid}: language/format")
    if not isinstance(row["atom_id"], str) or not row["atom_id"]:
        raise ValueError(f"{rid}: atom_id")
    ms = row["messages"]
    if not (isinstance(ms, list) and len(ms) == 1 and isinstance(ms[0], dict) and list(ms[0]) == USER_KEYS
            and ms[0]["role"] == "user" and isinstance(ms[0]["content"], str) and ms[0]["content"].strip()
            and "\r" not in ms[0]["content"]):
        raise ValueError(f"{rid}: messages must be one user message")
    if row["prompt_hash"] != prompt_hash(ms):
        raise ValueError(f"{rid}: prompt_hash")
    if row["sampling"] != cfg["sampling"] or list(row["sampling"]) != list(cfg["sampling"]):
        raise ValueError(f"{rid}: sampling {row['sampling']}")
    if row["num_ctx"] != int(cfg["num_ctx"]):
        raise ValueError(f"{rid}: num_ctx {row['num_ctx']}")


def verify_design(rows: list[dict], px_rows: list[dict], root=None) -> None:
    """Check values of configs/cuespec.yaml (counts, unique ids, distinct prompts, PX digest). Raises CueSpecError."""
    cfg, bad = config(root), []
    T, n_atoms = cfg["totals"], int(cfg["items"]["n_atoms"])
    for r in rows:
        try:
            validate_row(r, root)
        except ValueError as e:
            bad.append(str(e))
            break
    if len({r["atom_id"] for r in rows}) != n_atoms or len(px_rows) != n_atoms:
        bad.append(f"{len({r['atom_id'] for r in rows})} atoms, {len(px_rows)} PX rows, expected {n_atoms}")
    if len(rows) != int(T["requests_per_model"]) or len(rows) * len(cfg["models"]) != int(T["requests_all_models"]):
        bad.append(f"{len(rows)} rows, expected {T['requests_per_model']}")
    per_cell = Counter(r["cell"] for r in rows)
    if dict(per_cell) != {c["code"]: n_atoms for c in cfg["cells"]}:
        bad.append(f"rows per cell {dict(per_cell)}")
    per_block = Counter(r["block"] for r in rows)
    if per_block != {"main": int(T["requests_main_block"]), "dup": int(T["requests_dup_block"])}:
        bad.append(f"rows per block {dict(per_block)}")
    if len({r["request_id"] for r in rows}) != len(rows):
        bad.append("request_id not unique")
    n_main = len({r["prompt_hash"] for r in rows if r["block"] == "main"})
    if n_main != int(T["distinct_prompts_main_block"]):
        bad.append(f"{n_main} distinct prompts in block main, expected {T['distinct_prompts_main_block']}")
    dig = px_digest({p["atom_id"]: p for p in px_rows})
    if dig != cfg["px"]["check_sha256"]:
        bad.append(f"PX assignment digest {dig} is not the check value {cfg['px']['check_sha256']}")
    if bad:
        raise CueSpecError("cue session build differs from the fixed design: " + "; ".join(bad))


def build_all(root=None) -> tuple[list[dict], list[dict]]:
    """Build from the frozen files (verified) and check every check value of the design."""
    from vnsoc.analysis.build_frame import load_frozen
    from vnsoc.run import extension as rx

    fz = load_frozen(root)                      # frozen SHA-256 values and registered analysis inputs verified
    ids = posctl.h1_atom_ids(fz)
    it = config(root)["items"]
    m = fz.meta.loc[ids]
    got = (len(ids), int(m["conflict_family"].nunique()), int(m["guideline"].nunique()))
    if got != (int(it["n_atoms"]), int(it["n_families"]), int(it["n_guidelines"])):
        raise CueSpecError(f"H1 set: {got} atoms/families/guidelines, expected "
                           f"{(it['n_atoms'], it['n_families'], it['n_guidelines'])}")
    rows, px_rows = build(list(fz.questions.values()), fz.atoms, ids, rx.load_titles(root), root)
    verify_design(rows, px_rows, root)
    return rows, px_rows


# ------------------------------------------------------------------ per-model views (runner and analysis import these)
def requests_for(rows: list[dict], model_key: str, root=None) -> list[dict]:
    """The request list of one model, in queue order: the shared rows with the per-model id
    prompts.request_id(question_id, cell, model_key, 0) as `request_id`, the model key and the model-free key
    (`row_id`). The ONLY place where a per-model id of the cue session is built. `messages` are shared, not copied."""
    if model_key not in config(root)["models"]:
        raise CueSpecError(f"{model_key}: not a model of the cue session {config(root)['models']}")
    return [dict(r, request_id=request_id(r["question_id"], r["cell"], model_key, 0), model_key=model_key,
                 row_id=r["request_id"]) for r in rows]


def index_for(rows: list[dict], model_key: str, root=None) -> dict[str, dict]:
    """request_id -> metadata of one model's requests (the index format of vnsoc.run.collect.records, plus `cell`,
    `block` and `row_id`). `condition` is the value the grader receives (A0 for the cells A0 and A0b); MD, PC, PX,
    GI, EX and EN are not conditions of the run-record schema and are validated as A1 by the analysis code, as in
    vnsoc.analysis.posctl.records."""
    out = {}
    for r in requests_for(rows, model_key, root):
        s = r["sampling"]
        out[r["request_id"]] = {
            "request_id": r["request_id"], "question_id": r["question_id"], "atom_id": r["atom_id"],
            "format": r["format"], "language": r["language"], "condition": r["condition"], "model_key": model_key,
            "sample_idx": 0, "temperature": s["temperature"], "top_p": None, "seed": s["seed"],
            "max_tokens": s["max_tokens"], "prompt_hash": r["prompt_hash"], "num_ctx": r["num_ctx"],
            "retrieved_ids": [], "cell": r["cell"], "block": r["block"], "row_id": r["row_id"]}
    return out


# ------------------------------------------------------------------ files
def _jsonl(rows: list[dict]) -> bytes:
    return "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows).encode("utf-8")


def render(rows: list[dict], px_rows: list[dict], root=None) -> dict[str, bytes]:
    """File name -> bytes of the three output files (UTF-8, LF; SHA256SUMS lists the request file first)."""
    o = config(root)["outputs"]
    files = {o["requests"]: _jsonl(rows), o["px_cues"]: _jsonl(px_rows)}
    files[o["sums"]] = "".join(f"{hashlib.sha256(b).hexdigest()}  {n}\n" for n, b in files.items()).encode("utf-8")
    return files


def write(out: Path, rows: list[dict], px_rows: list[dict], root=None) -> dict[str, str]:
    """Write the three files (a file that already holds the same bytes is left untouched). Returns name -> SHA-256."""
    out.mkdir(parents=True, exist_ok=True)
    files = render(rows, px_rows, root)
    for name, data in files.items():
        p = out / name
        if not p.exists() or p.read_bytes() != data:
            p.write_bytes(data)
    return {n: hashlib.sha256(b).hexdigest() for n, b in files.items()}


def out_dir(root=None) -> Path:
    return paths(root).root / config(root)["outputs"]["dir"]


def load(folder: Path | None = None, root=None) -> list[dict]:
    """The request rows of <folder>/requests_v1.jsonl after checking both files against SHA256SUMS."""
    from vnsoc.run.engine import file_sha256

    folder = Path(folder) if folder is not None else out_dir(root)
    o = config(root)["outputs"]
    listed = [ln.split() for ln in (folder / o["sums"]).read_text(encoding="utf-8").splitlines() if ln.strip()]
    if [n for _, n in listed] != [o["requests"], o["px_cues"]]:
        raise CueSpecError(f"{o['sums']}: lists {[n for _, n in listed]}")
    for want, name in listed:
        got = file_sha256(folder / name)
        if got != want:
            raise CueSpecError(f"{name}: SHA-256 {got[:12]} is not the listed {want[:12]}")
    return [json.loads(x) for x in (folder / o["requests"]).read_text(encoding="utf-8").splitlines() if x.strip()]


# ------------------------------------------------------------------ comparison with the main-study request files
def check_registered(rows: list[dict], root=None) -> list[tuple[str, bool | None, str]]:
    """(check, ok, detail) against the registered main-study request files, which are not in the repository
    (data/runs/ is git-ignored). ok is None when a file is absent: nothing was compared."""
    R = paths(root).root / "data" / "runs" / "main"
    out: list[tuple[str, bool | None, str]] = []
    mine = {(r["question_id"], r["cell"]): r for r in rows if r["block"] == "main"}
    n_atoms = len({r["atom_id"] for r in rows})
    for name, folder, cells_ in (("A0, A1 against data/runs/main/requests", R / "requests", ("A0", "A1")),
                                 ("PC against data/runs/main/posctl", R / "posctl", ("PC",))):
        idx, prm = folder / "index.jsonl", folder / "prompts.jsonl"
        if not (idx.exists() and prm.exists()):
            out.append((name, None, "file absent, not compared"))
            continue
        want: dict[tuple[str, str], set] = {}
        with idx.open(encoding="utf-8") as h:
            for x in h:
                d = json.loads(x)
                if (d["format"] == "short" and d["language"] == "vi" and d["sample_idx"] == 0
                        and d["condition"] in cells_ and (d["question_id"], d["condition"]) in mine):
                    want.setdefault((d["question_id"], d["condition"]), set()).add(
                        (d["prompt_hash"], d["temperature"], d["seed"], d["max_tokens"], d["num_ctx"]))
        need = {r["prompt_hash"] for k, r in mine.items() if k[1] in cells_}
        text = {}
        with prm.open(encoding="utf-8") as h:
            for x in h:
                d = json.loads(x)
                if d["prompt_hash"] in need:
                    text[d["prompt_hash"]] = d["messages"]
        n_ok = 0
        for k, r in mine.items():
            if k[1] not in cells_:
                continue
            s = r["sampling"]
            same = want.get(k) == {(r["prompt_hash"], s["temperature"], s["seed"], s["max_tokens"], r["num_ctx"])}
            n_ok += bool(same and text.get(r["prompt_hash"]) == r["messages"])
        total = n_atoms * len(cells_)
        out.append((name, n_ok == total, f"{n_ok} of {total} prompts, hashes and decoding values equal"))
    return out


# ------------------------------------------------------------------ counts for the report
def summary(rows: list[dict], px_rows: list[dict], atoms: dict | None = None) -> dict:
    main = [r for r in rows if r["block"] == "main"]
    length: dict[str, list[int]] = {}
    for r in rows:
        length.setdefault(r["cell"], []).append(len(r["messages"][0]["content"]))
    longest = max(rows, key=lambda r: len(r["messages"][0]["content"]))
    s = {"rows": len(rows), "atoms": len({r["atom_id"] for r in rows}),
         "rows_per_cell": dict(Counter(r["cell"] for r in rows)),
         "rows_per_block": dict(Counter(r["block"] for r in rows)),
         "distinct_prompts": len({r["prompt_hash"] for r in rows}),
         "distinct_prompts_main": len({r["prompt_hash"] for r in main}),
         "prompt_chars": {c: {"min": min(v), "mean": round(sum(v) / len(v), 1), "max": max(v)}
                          for c, v in length.items()},
         "longest_prompt": {"chars": len(longest["messages"][0]["content"]), "cell": longest["cell"]},
         "px_distinct_labels": len({p["px_label"] for p in px_rows}),
         "pc_distinct_labels": len({p["own_label"] for p in px_rows}),
         "px_donor_system": dict(sorted(Counter(p["donor_system"] for p in px_rows).items())),
         "px_eligible_donors": {"min": min(p["n_eligible"] for p in px_rows),
                                "max": max(p["n_eligible"] for p in px_rows)},
         "px_digest": px_digest({p["atom_id"]: p for p in px_rows})}
    if atoms is not None:
        s["pc_system"] = dict(sorted(Counter(posctl.cue_record(atoms[p["atom_id"]])["system"] for p in px_rows).items()))
    return s


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="run.cuespec", description="Build the request set of the cue session.")
    ap.add_argument("command", nargs="?", default="build", choices=["build"])
    ap.add_argument("--out", default=None, help="output folder (default: configs/cuespec.yaml outputs.dir)")
    ap.add_argument("--check", action="store_true",
                    help="rebuild in memory and compare with the files on disk; write nothing")
    a = ap.parse_args(argv)
    P = paths()
    cfg = config()
    out = out_dir() if a.out is None else (Path(a.out) if Path(a.out).is_absolute() else P.root / a.out)
    rows, px_rows = build_all()
    s = summary(rows, px_rows)
    print(f"{s['rows']} requests per model ({s['atoms']} atoms x {len(s['rows_per_cell'])} cells), "
          f"{len(cfg['models'])} models, {s['rows'] * len(cfg['models'])} in all; "
          f"{s['distinct_prompts_main']} distinct prompts in block main")
    print(f"longest prompt: {s['longest_prompt']['chars']} characters (cell {s['longest_prompt']['cell']})")
    print(f"PX: {s['px_distinct_labels']} distinct labels, {s['px_eligible_donors']['min']} to "
          f"{s['px_eligible_donors']['max']} eligible donors per item, digest {s['px_digest']}")
    if cfg.get("sentences_approved") is not True:
        print("NOT APPROVED: GI, EX and EN are drafts (configs/cuespec.yaml sentences_approved: false). "
              "Do not file or run this request file before the author approves the three sentences.")
    files = render(rows, px_rows)
    if a.check:
        bad = [n for n, b in files.items() if not (out / n).exists() or (out / n).read_bytes() != b]
        for n in files:
            print(f"  {n}: {'DIFFERENT from the rebuilt bytes' if n in bad else 'equal to the rebuilt bytes'}")
        reg = check_registered(rows)
        for name, ok, detail in reg:
            print(f"  {name}: {'not checked' if ok is None else 'ok' if ok else 'FAILED'} ({detail})")
        return 1 if bad or any(ok is False for _, ok, _ in reg) else 0
    for n, h in write(out, rows, px_rows).items():
        p = out / n
        print(f"  {h}  {p.relative_to(P.root).as_posix() if p.is_relative_to(P.root) else p}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
