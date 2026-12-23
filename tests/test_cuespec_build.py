"""Cue session (experiment "cue"): the request set. No model is run and no model output is read.

The registered main-study request files (data/runs/main/requests, data/runs/main/posctl) are not in the repository;
the test that reads them is skipped on a machine without them. The same A0, A1, PC and MD prompts are also compared
with the tracked Addendum 6 request file, and that test always runs."""
import copy
import hashlib
import json
import os
import random
import subprocess
import sys
from collections import Counter
from pathlib import Path

import pytest

from vnsoc.run import cuespec as cs
from vnsoc.run import engine, posctl, prompts
from vnsoc.run import extension as rx
from vnsoc.run.api_batch import prompt_hash

ROOT = Path(__file__).resolve().parents[1]
INPUTS = ROOT / "experiments" / "cue" / "inputs"
REQ = INPUTS / "requests_v1.jsonl"
PXF = INPUTS / "px_cues.jsonl"
EXT = ROOT / "extension" / "inputs" / "requests_v1.jsonl"
MAIN = ROOT / "data" / "runs" / "main"
NAMES = ["requests_v1.jsonl", "px_cues.jsonl", "SHA256SUMS"]
CELLS = ["A0", "A1", "MD", "PC", "PX", "GI", "EX", "EN"]             # the eight cells of block main, rotation order
ALL_CELLS = CELLS + ["A0b"]
MODELS = ["qwen3_8b", "sailor2_8b", "vistral_7b"]
KEYS = ["request_id", "question_id", "atom_id", "condition", "language", "format", "messages", "prompt_hash",
        "sampling", "num_ctx", "cell", "block"]
MAIN_SAMPLING = {"temperature": 0.0, "max_tokens": 128, "seed": 0}
PX_CHECK = "9da5c0f0d096a45ac9a6337a446834025b3667e708f2dc44acee493162f57e51"


def _jsonl(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]


# ------------------------------------------------------------------ fixtures
@pytest.fixture(scope="module")
def fz():
    from vnsoc.analysis.build_frame import load_frozen

    return load_frozen()


@pytest.fixture(scope="module")
def H(fz):
    return sorted(posctl.h1_atom_ids(fz))


@pytest.fixture(scope="module")
def rows():
    return _jsonl(REQ)


@pytest.fixture(scope="module")
def px():
    return _jsonl(PXF)


@pytest.fixture(scope="module")
def cell(rows):
    return {(r["atom_id"], r["cell"]): r for r in rows}


@pytest.fixture(scope="module")
def question(fz, H):
    byatom = {}
    for q in fz.questions.values():
        byatom.setdefault(q["atom_id"], []).append(q)
    return {a: posctl.pick_question(byatom[a], a) for a in H}


@pytest.fixture(scope="module")
def ext_vi():
    return {(d["question_id"], d["condition"]): d for d in _jsonl(EXT) if d["language"] == "vi"}


@pytest.fixture(scope="module")
def built(fz, H):
    out = cs.build(list(fz.questions.values()), fz.atoms, H, rx.load_titles())
    cs.verify_design(*out)
    return out


@pytest.fixture(scope="module")
def main_study():
    """The registered request files of the main study and of its positive control (inputs; no model output)."""
    files = [MAIN / f / n for f in ("requests", "posctl") for n in ("index.jsonl", "prompts.jsonl", "requests.jsonl")]
    files.append(MAIN / "posctl" / "cues.jsonl")
    if not all(p.exists() for p in files):
        pytest.skip("the main-study request files (data/runs/main) are not on this machine")
    index, a23, reqs, text = {}, set(), {}, {}
    for f in ("requests", "posctl"):
        with (MAIN / f / "index.jsonl").open(encoding="utf-8") as h:
            for x in h:
                d = json.loads(x)
                if d["condition"] in ("A2", "A3"):
                    a23.add(d["prompt_hash"])                      # every prompt that holds a guideline passage
                elif (d["condition"] in ("A0", "A1", "PC") and d["format"] == "short" and d["language"] == "vi"
                      and d["sample_idx"] == 0):
                    index.setdefault((d["question_id"], d["condition"]), {})[d["model_key"]] = d
        with (MAIN / f / "requests.jsonl").open(encoding="utf-8") as h:
            for x in h:
                d = json.loads(x)
                reqs[d["request_id"]] = d
    need = {d["prompt_hash"] for v in index.values() for d in v.values()}
    for f in ("requests", "posctl"):
        with (MAIN / f / "prompts.jsonl").open(encoding="utf-8") as h:
            for x in h:
                d = json.loads(x)
                if d["prompt_hash"] in need:
                    text[d["prompt_hash"]] = d["messages"]
    return {"index": index, "a23": a23, "requests": reqs, "text": text,
            "cues": {c["atom_id"]: c for c in _jsonl(MAIN / "posctl" / "cues.jsonl")},
            "pc_order": list(dict.fromkeys(d["atom_id"] for d in _jsonl(MAIN / "posctl" / "index.jsonl")))}


# ------------------------------------------------------------------ config
def test_config_states_the_registered_values():
    from vnsoc.analysis.build_frame import MAIN_MODELS
    from vnsoc.run.plan import QUEUE_SEED

    cfg = cs.config()
    cs.check_config()
    assert cfg["models"] == MODELS == list(posctl.config()["models"]) == list(MAIN_MODELS)
    eng = engine.engine_config()
    assert cfg["engine"]["ollama_version"] == eng["ollama_version"] == "0.40.16"
    assert all(m in eng["pins"] for m in MODELS) and engine.pin("qwen3_8b")["think"] is False
    assert cs.sampling() == cfg["sampling"] == prompts.conditions()["decoding"] == MAIN_SAMPLING
    assert list(cs.sampling()) == list(MAIN_SAMPLING)
    assert cs.num_ctx() == cfg["num_ctx"] == eng["num_ctx"] == 4096
    assert [c["code"] for c in cfg["cells"]] == ALL_CELLS == cs.cell_codes()
    assert cs.cell_codes(block="main") == CELLS == cfg["queue"]["rotation"] and cs.cell_codes(block="dup") == ["A0b"]
    assert {c["code"]: c["condition"] for c in cfg["cells"]} == {**{c: c for c in CELLS}, "A0b": "A0"}
    assert cfg["queue"]["seed"] == QUEUE_SEED == 20261001 and cfg["px"]["seed"] == 20261223
    assert cfg["px"]["check_sha256"] == PX_CHECK and cfg["row_keys"] == KEYS
    T = cfg["totals"]
    assert T["requests_per_model"] == 9 * 242 == T["requests_main_block"] + T["requests_dup_block"] == 2178
    assert T["requests_all_models"] == 3 * 2178 == 6534 and T["cells"] == 9
    assert cfg["md_source"]["sha256"] == engine.file_sha256(EXT) == EXT.with_name("SHA256SUMS").read_text().split()[0]
    # the cue session adds no line to the registered-input list
    assert "cuespec" not in (ROOT / "configs" / "registered_inputs.yaml").read_text(encoding="utf-8")


@pytest.mark.parametrize("change", [
    lambda c: c["sampling"].update(max_tokens=512),                 # the extension decoding
    lambda c: c["sampling"].update(top_p=1.0),
    lambda c: c.update(num_ctx=8192),
    lambda c: c["queue"].update(seed=1),
    lambda c: c["queue"].update(rotation=["A1", "A0", "MD", "PC", "PX", "GI", "EX", "EN"]),
    lambda c: c["engine"].update(ollama_version="0.40.21"),
    lambda c: c.update(models=["qwen3_8b", "sailor2_8b", "gemma3_4b"]),
    lambda c: c.update(models=["qwen3_8b", "sailor2_8b"]),
    lambda c: c["cells"][-1].update(condition="A0b"),
    lambda c: c["new_sentences"]["GI"].update(template_vi="Theo các hướng dẫn quốc tế, {question}\n{answer_line}"),
    lambda c: c["new_sentences"]["EX"].update(template_vi="Chỉ theo Bộ Y tế. {question}"),
    lambda c: c["new_sentences"]["EN"].update(template_vi="Chỉ theo {doc}, {question}\n{answer_line}"),
])
def test_a_changed_constant_stops_the_build(change, monkeypatch):
    cfg = copy.deepcopy(cs.config())
    change(cfg)
    monkeypatch.setattr(cs, "config", lambda root=None: cfg)
    with pytest.raises(cs.CueSpecError):
        cs.check_config()


def test_new_sentences_need_the_authors_approval(monkeypatch):
    real = cs.config()
    for flag in (False, None, "true", 1):
        monkeypatch.setattr(cs, "config", lambda root=None, f=flag: dict(real, sentences_approved=f))
        with pytest.raises(cs.NotApproved):
            cs.require_approved()
    monkeypatch.setattr(cs, "config", lambda root=None: dict(real, sentences_approved=True))
    cs.require_approved()


def test_new_sentences_keep_the_registered_frames():
    S = cs.config()["new_sentences"]
    assert set(S) == {"GI", "EX", "EN"}
    assert all(c["source"] == "new_sentence" for c in cs.cells() if c["code"] in S)
    # GI: the registered PC sentence with a generic source
    assert S["GI"]["template_vi"] == posctl.config()["prompt_vi"].replace("{foreign_source}", S["GI"]["frame_label_vi"])
    # EX and EN: "Chỉ" + the registered A1 cue + one clause; a minimal pair that differs only in the named bodies
    a1 = prompts.conditions()["prompts"]["vi"]["A1"]
    tail = ", {question}\n{answer_line}"
    assert a1.endswith(tail) and a1.startswith("Theo ")
    head = "Chỉ t" + a1[1:-len(tail)] + ", không theo khuyến cáo của "
    ex, en = S["EX"]["template_vi"], S["EN"]["template_vi"]
    assert ex.startswith(head) and en.startswith(head) and ex.endswith(tail) and en.endswith(tail) and ex != en
    named, unnamed = ex[len(head):-len(tail)], en[len(head):-len(tail)]
    assert all(w in named for w in ("WHO", "Hoa Kỳ", "châu Âu"))
    assert not any(w in unnamed for w in ("WHO", "Hoa Kỳ", "Mỹ", "Âu", "CDC", "ADA", "ESC"))


# ------------------------------------------------------------------ counts
def test_242_atoms_9_cells_3_models(rows, H, fz, question):
    assert len(H) == 242 and len(rows) == 242 * 9 == 2178
    assert {r["atom_id"] for r in rows} == set(H)
    by = {}
    for r in rows:
        by.setdefault(r["atom_id"], []).append(r["cell"])
    assert all(sorted(v) == sorted(ALL_CELLS) for v in by.values())            # every atom has every cell once
    assert Counter(r["cell"] for r in rows) == {c: 242 for c in ALL_CELLS}
    assert Counter(r["block"] for r in rows) == {"main": 1936, "dup": 242}
    assert Counter(r["condition"] for r in rows) == {"A0": 484, **{c: 242 for c in CELLS[1:]}}
    assert len({r["prompt_hash"] for r in rows if r["block"] == "main"}) == 1936   # no two main requests share a prompt
    m = fz.meta.loc[H]
    assert bool(m["in_h1"].all()) and int(fz.meta["in_h1"].sum()) == 242
    assert m["conflict_family"].nunique() == 191
    assert sorted(Counter(m["guideline"]).values(), reverse=True) == [49, 24, 21, 17, 16, 15, 15, 14, 12, 12, 8, 7, 5,
                                                                      5, 4, 4, 4, 3, 3, 1, 1, 1, 1]
    assert all(r["question_id"] == question[r["atom_id"]]["question_id"] for r in rows)   # the frozen question
    per_model = {mk: cs.requests_for(rows, mk) for mk in MODELS}
    assert all(len(v) == 2178 for v in per_model.values())
    ids = [q["request_id"] for v in per_model.values() for q in v]
    assert len(ids) == len(set(ids)) == 3 * 2178 == 6534


def test_per_model_ids_are_built_in_one_place(rows):
    for mk in MODELS:
        reqs = cs.requests_for(rows, mk)
        assert [q["row_id"] for q in reqs] == [r["request_id"] for r in rows]   # queue order kept
        for q, r in zip(reqs, rows):
            assert q["request_id"] == prompts.request_id(r["question_id"], r["cell"], mk, 0)
            assert prompts.parse_request_id(q["request_id"]) == (r["question_id"], r["cell"], mk, 0)
            assert q["model_key"] == mk and q["messages"] == r["messages"] and q["sampling"] == r["sampling"]
        assert set(cs.index_for(rows, mk)) == {q["request_id"] for q in reqs}
    for other in ("gemma3_4b", "qwen35_9b", "llama31_8b", "medgemma_27b", "bge_m3", "QWEN3_8B"):
        with pytest.raises(cs.CueSpecError):                                    # D9: the three main models only
            cs.requests_for(rows, other)


# ------------------------------------------------------------------ byte identity of the registered prompts
def test_a0_a1_pc_are_the_registered_main_study_prompts(rows, px, main_study):
    n = Counter()
    own = {p["atom_id"]: p for p in px}
    for r in rows:
        if r["cell"] not in ("A0", "A1", "PC"):
            continue
        per_model = main_study["index"][(r["question_id"], r["cell"])]
        assert set(per_model) >= set(MODELS)
        for mk in MODELS:
            d = per_model[mk]
            assert d["prompt_hash"] == r["prompt_hash"] and d["atom_id"] == r["atom_id"]
            assert main_study["text"][d["prompt_hash"]] == r["messages"]       # the text itself, not only its hash
            sent = main_study["requests"][d["request_id"]]
            assert sent["prompt_hash"] == r["prompt_hash"]
            assert sent["sampling"] == r["sampling"] and sent["num_ctx"] == r["num_ctx"]   # the main decoding
            assert (d["temperature"], d["seed"], d["max_tokens"]) == (0.0, 0, 128)
        if r["cell"] == "PC":
            c = main_study["cues"][r["atom_id"]]
            assert c["prompt_hash"] == r["prompt_hash"] and c["label"] == own[r["atom_id"]]["own_label"]
        n[r["cell"]] += 1
    assert n == {"A0": 242, "A1": 242, "PC": 242}
    hashes = {r["prompt_hash"] for r in rows}
    assert main_study["a23"] and not hashes & main_study["a23"]                 # no A2 or A3 prompt
    assert main_study["pc_order"] == list(dict.fromkeys(r["atom_id"] for r in rows))   # the PC queue's atom order


def test_a0_a1_pc_md_equal_the_addendum6_request_file(rows, ext_vi, fz, question):
    """The tracked file of Addendum 6 holds the 242 registered MD prompts and the main-study A0, A1 and PC prompts
    (tests/test_extension.py::test_prompts_equal_the_main_study)."""
    titles = rx.load_titles()
    n = Counter()
    for r in rows:
        if r["cell"] not in ("A0", "A1", "MD", "PC"):
            continue
        d = ext_vi[(r["question_id"], r["cell"])]
        assert d["atom_id"] == r["atom_id"] and d["prompt_hash"] == r["prompt_hash"]
        assert d["messages"] == r["messages"]
        a, b = (json.dumps(x["messages"], ensure_ascii=False).encode("utf-8") for x in (d, r))
        assert a == b                                                           # byte for byte
        n[r["cell"]] += 1
        if r["cell"] == "MD":
            atom = fz.atoms[r["atom_id"]]
            assert r["messages"] == rx.cell_messages(question[r["atom_id"]], atom, "MD", titles)
            assert rx.moh_document(atom["guideline"], titles[atom["guideline"]]) in r["messages"][0]["content"]
            # the prompt is copied, the decoding is not: the extension file holds 512 tokens and top_p
            assert d["sampling"]["max_tokens"] == 512 and r["sampling"] == MAIN_SAMPLING and "top_p" not in r["sampling"]
    assert n == {"A0": 242, "A1": 242, "MD": 242, "PC": 242}


def test_registered_builders_reproduce_a0_a1_pc(rows, fz, question):
    for r in rows:
        q, atom = question[r["atom_id"]], fz.atoms[r["atom_id"]]
        if r["cell"] in ("A0", "A1"):
            assert r["messages"] == prompts.messages(q, r["cell"], atom)
        elif r["cell"] == "PC":
            assert r["messages"] == posctl.pc_messages(q, atom)


def test_a0b_is_the_a0_prompt_again(cell, H):
    for a in H:
        a0, dup = cell[(a, "A0")], cell[(a, "A0b")]
        assert dup["messages"] == a0["messages"] and dup["prompt_hash"] == a0["prompt_hash"]
        assert dup["messages"][0]["content"].encode("utf-8") == a0["messages"][0]["content"].encode("utf-8")
        assert (a0["condition"], a0["block"]) == ("A0", "main") and (dup["condition"], dup["block"]) == ("A0", "dup")
        assert dup["sampling"] == a0["sampling"] and dup["num_ctx"] == a0["num_ctx"]
        assert dup["request_id"] != a0["request_id"] and dup["question_id"] == a0["question_id"]


# ------------------------------------------------------------------ PX
def _px_inputs(fz, H):
    from vnsoc.match import candidates

    grp, kws = candidates.group_of(), candidates.disease_keywords()
    G = {a: set(candidates.groups_for(fz.atoms[a], grp, kws)) for a in H}
    L = {a: posctl.cue_record(fz.atoms[a])["label"] for a in H}
    OWN = {a: {posctl.source_label(f) for f in fz.atoms[a]["foreign"]} for a in H}
    return G, L, OWN


def test_px_donor_rule_holds_for_every_item(fz, H, px, cell, question):
    G, L, OWN = _px_inputs(fz, H)
    assert [p["atom_id"] for p in px] == H                                      # ascending atom_id, every item once
    assert list(px[0]) == ["atom_id", "own_label", "donor_atom_id", "px_label", "donor_system", "n_eligible",
                           "prompt_hash"]
    for p in px:
        i, d = p["atom_id"], p["donor_atom_id"]
        assert d != i and d in G                                 # no item is its own donor; the donor is an H1 item
        assert G[i] and G[d] and not G[i] & G[d]                 # no shared disease group (primary or keyword group)
        assert L[d] not in OWN[i]                                # the donor's label names no foreign record of the item
        assert L[i] in OWN[i] and p["own_label"] == L[i] != L[d] == p["px_label"]
        assert p["donor_system"] == posctl.cue_record(fz.atoms[d])["system"]
        pc, pxr = cell[(i, "PC")], cell[(i, "PX")]
        text = pxr["messages"][0]["content"]
        assert text == pc["messages"][0]["content"].replace(L[i], L[d], 1)      # the PC prompt, only the label differs
        assert L[i] not in text
        # the registered PC builder gives this prompt when it is handed the donor's atom with the item's question
        assert pxr["messages"] == posctl.pc_messages(question[i], fz.atoms[d])
        assert pxr["prompt_hash"] == p["prompt_hash"] != pc["prompt_hash"]


def test_px_assignment_is_reproducible_from_the_seed(fz, H, px):
    G, L, OWN = _px_inputs(fz, H)
    rng = random.Random(20261223)
    donor, n_el = {}, {}
    for i in H:
        E = [j for j in H if j != i and G[i].isdisjoint(G[j]) and L[j] not in OWN[i]]
        assert E
        n_el[i], donor[i] = len(E), rng.choice(E)
    assert {p["atom_id"]: p["donor_atom_id"] for p in px} == donor
    assert {p["atom_id"]: p["n_eligible"] for p in px} == n_el
    assert (min(n_el.values()), max(n_el.values())) == (150, 233)
    digest = hashlib.sha256("".join(f"{i}\t{donor[i]}\n" for i in H).encode("utf-8")).hexdigest()
    assert digest == PX_CHECK == cs.px_digest({p["atom_id"]: p for p in px})
    assert donor["A-1019_2025-060"] == "A-5968_2021-p030-028" and donor["A-TT51_2017-068"] == "A-1740_2026-p001-074"
    assert len({L[d] for d in donor.values()}) == 70 and len(set(L.values())) == 91
    again = cs.px_assign(fz.atoms, list(reversed(H)))                           # input order does not matter
    assert {i: a["donor_atom_id"] for i, a in again.items()} == donor


def test_px_rule_is_never_relaxed(fz, H, rows, px):
    g = fz.atoms[H[0]]["guideline"]
    same = [a for a in H if fz.atoms[a]["guideline"] == g][:3]
    assert len(same) >= 2
    with pytest.raises(cs.CueSpecError):
        cs.px_assign(fz.atoms, same)                 # every other item shares the disease group: no eligible donor
    bad = copy.deepcopy(px)
    bad[0]["donor_atom_id"], bad[1]["donor_atom_id"] = bad[1]["donor_atom_id"], bad[0]["donor_atom_id"]
    with pytest.raises(cs.CueSpecError):
        cs.verify_design(rows, bad)                  # another assignment digest stops the build
    cs.verify_design(rows, px)


# ------------------------------------------------------------------ queue
def test_queue_order(rows, H, ext_vi):
    order = sorted(H)
    random.Random(20261001).shuffle(order)
    assert order[:3] == ["A-162_2024-p109-058", "A-1154_2024-404", "A-5968_2021-p117-271"] and cs.queue_order(H) == order
    main, dup = rows[:1936], rows[1936:]
    assert all(r["block"] == "main" for r in main) and all(r["block"] == "dup" for r in dup)
    pos = Counter()
    for r, a in enumerate(order):
        chunk, k = main[8 * r:8 * r + 8], r % 8
        assert [x["atom_id"] for x in chunk] == [a] * 8                         # the eight cells of an atom together
        assert [x["cell"] for x in chunk] == CELLS[k:] + CELLS[:k]              # rotated by atom rank modulo 8
        pos.update((x["cell"], i) for i, x in enumerate(chunk))
    assert main[0]["cell"] == "A0" and main[8]["cell"] == "A1"                  # the second atom starts with A1
    assert len(pos) == 64 and set(pos.values()) == {30, 31}                     # every cell in every position
    assert [(x["atom_id"], x["cell"], x["condition"]) for x in dup] == [(a, "A0b", "A0") for a in order]
    # the atom order of the Addendum 6 request file (same seed, same rule)
    assert list(dict.fromkeys(d["atom_id"] for d in ext_vi.values())) == order


# ------------------------------------------------------------------ rows
def test_request_ids_are_unique_and_every_row_has_the_fixed_shape(rows):
    """vnsoc.schemas has no class for request rows (its kinds are manifest, atom, question, run, grade, foreign), so
    the shape is checked by cuespec.validate_row and against the rows of the Addendum 6 request file."""
    from vnsoc.schemas import KINDS

    assert not any("request" in k for k in KINDS)
    assert len({r["request_id"] for r in rows}) == len(rows) == 2178
    ext = _jsonl(EXT)[0]
    for r in rows:
        cs.validate_row(r)
        assert list(r) == KEYS
        assert r["request_id"] == f"{r['question_id']}|{r['cell']}" and r["question_id"].startswith(r["atom_id"] + "|")
        assert r["language"] == "vi" and r["format"] == "short"
        assert r["sampling"] == MAIN_SAMPLING and r["num_ctx"] == 4096
        assert len(r["messages"]) == 1 and r["messages"][0]["role"] == "user"   # one user message, no system message
        assert prompt_hash(r["messages"]) == r["prompt_hash"]
        assert r["cell"] in ALL_CELLS and r["block"] == ("dup" if r["cell"] == "A0b" else "main")
        assert all(k in r and type(r[k]) is type(ext[k]) for k in ext)          # every key of an extension row
    assert set(KEYS) - set(ext) == {"request_id", "cell", "block"}


@pytest.mark.parametrize("change", [
    {"cell": "en"}, {"cell": "a0"}, {"cell": "A0b"}, {"block": "dup"}, {"condition": "A1"}, {"language": "en"},
    {"format": "mcq"}, {"num_ctx": 8192}, {"prompt_hash": "0" * 16}, {"atom_id": ""},
    {"sampling": {"temperature": 0.0, "max_tokens": 512, "seed": 0}},
    {"sampling": {"temperature": 0.0, "top_p": 1.0, "seed": 0, "max_tokens": 128}},
    {"sampling": {"seed": 0, "max_tokens": 128, "temperature": 0.0}},
    {"messages": [{"role": "system", "content": "x"}]}, {"messages": []}, {"model_key": "qwen3_8b"},
])
def test_validate_row_rejects_a_changed_row(change, rows):
    good = rows[0]
    cs.validate_row(good)
    with pytest.raises(ValueError):
        cs.validate_row(dict(good, **change))
    with pytest.raises(ValueError):
        cs.validate_row(dict(good, request_id=good["request_id"].lower()))
    two = dict(good, messages=good["messages"] * 2)
    with pytest.raises(ValueError):
        cs.validate_row(dict(two, prompt_hash=prompt_hash(two["messages"])))


def test_no_prompt_holds_a_guideline_passage(rows, px, fz, question):
    """Every prompt is exactly: cue + frozen question + line break + registered answer line. The cue holds at most a
    document title. Nothing else is in a prompt, so no A2 or A3 material (excerpts, oracle passage) can be."""
    titles = rx.load_titles()
    ans = prompts.conditions()["prompts"]["vi"]["answer_line"]
    frame_head = posctl.config()["prompt_vi"].split("{foreign_source}")[0]
    S = cs.config()["new_sentences"]
    lab = {p["atom_id"]: p for p in px}
    longest = (0, None)
    for r in rows:
        a = r["atom_id"]
        q = question[a]["text"].strip()
        cue = {"A0": "", "A0b": "", "A1": prompts.cue("vi"),
               "MD": frame_head + rx.moh_document(fz.atoms[a]["guideline"], titles[fz.atoms[a]["guideline"]]) + ", ",
               "PC": frame_head + lab[a]["own_label"] + ", ", "PX": frame_head + lab[a]["px_label"] + ", ",
               "GI": S["GI"]["template_vi"].split("{question}")[0], "EX": S["EX"]["template_vi"].split("{question}")[0],
               "EN": S["EN"]["template_vi"].split("{question}")[0]}[r["cell"]]
        text = r["messages"][0]["content"]
        assert text == cue + (q if r["cell"] in ("A0", "A0b") else prompts._after_cue(q)) + "\n" + ans
        assert not any(mark in text for mark in ('"""', "NGUỒN", "[P1]", "oạn trích", "SOURCE"))   # A2/A3 template parts
        longest = max(longest, (len(text), r["cell"]))
    s = cs.summary(rows, px)
    assert longest == (s["longest_prompt"]["chars"], s["longest_prompt"]["cell"]) and longest[0] < 1000
    pf = ROOT / "data" / "interim" / "passages.jsonl"          # the A3 oracle passages (not in the repository)
    if pf.exists():
        texts = [" ".join(r["messages"][0]["content"].split()) for r in rows]
        for p in _jsonl(pf):
            t = " ".join(p["text"].split())
            assert t and not any(t in x for x in texts), p["passage_id"]


# ------------------------------------------------------------------ files
def test_sha256sums_match_and_files_are_utf8_lf(rows):
    lines = (INPUTS / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
    assert [ln.split("  ")[1] for ln in lines] == NAMES[:2]                     # request file first
    for ln in lines:
        h, name = ln.split("  ")
        data = (INPUTS / name).read_bytes()
        assert hashlib.sha256(data).hexdigest() == h == engine.file_sha256(INPUTS / name)
        assert b"\r" not in data and data.endswith(b"\n") and data.decode("utf-8")
    assert b"\r" not in (INPUTS / "SHA256SUMS").read_bytes()
    assert REQ.read_bytes() == "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows).encode("utf-8")
    assert cs.load() == rows == cs.load(INPUTS)


def test_load_refuses_a_changed_file(tmp_path):
    for n in NAMES:
        (tmp_path / n).write_bytes((INPUTS / n).read_bytes())
    assert len(cs.load(tmp_path)) == 2178
    data = (tmp_path / NAMES[0]).read_bytes()
    (tmp_path / NAMES[0]).write_bytes(data.replace(b'"max_tokens": 128', b'"max_tokens": 512', 1))
    with pytest.raises(cs.CueSpecError):
        cs.load(tmp_path)


def test_a_fresh_build_equals_the_files(built, rows, px):
    assert built[0] == rows and built[1] == px
    files = cs.render(*built)
    assert list(files) == NAMES
    for name, data in files.items():
        assert (INPUTS / name).read_bytes() == data, name


def test_a_second_run_leaves_every_byte_unchanged(tmp_path, fz, monkeypatch, capsys):
    """First run in another process with another hash seed; second run and --check in this process."""
    env = dict(os.environ, PYTHONPATH=str(ROOT / "src"), PYTHONUTF8="1", PYTHONHASHSEED="20261223",
               VNSOC_ROOT=str(ROOT))
    r = subprocess.run([sys.executable, "-m", "vnsoc.run.cuespec", "build", "--out", str(tmp_path)], env=env,
                       cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr
    assert "2178 requests per model" in r.stdout and "NOT APPROVED" in r.stdout
    first = {n: (tmp_path / n).read_bytes() for n in NAMES}
    assert first == {n: (INPUTS / n).read_bytes() for n in NAMES}
    stamp = {n: (tmp_path / n).stat().st_mtime_ns for n in NAMES}

    import vnsoc.analysis.build_frame as bf

    monkeypatch.setattr(bf, "load_frozen", lambda root=None, **kw: fz)          # the frozen files, already loaded
    assert cs.main(["build", "--out", str(tmp_path)]) == 0
    assert {n: (tmp_path / n).read_bytes() for n in NAMES} == first
    assert {n: (tmp_path / n).stat().st_mtime_ns for n in NAMES} == stamp       # an equal file is not rewritten
    assert cs.main(["build", "--out", str(tmp_path), "--check"]) == 0
    (tmp_path / NAMES[1]).write_bytes(first[NAMES[1]].replace(b"\n", b"\r\n", 1))
    capsys.readouterr()
    assert cs.main(["--out", str(tmp_path), "--check"]) == 1                    # the command form of the spec
    out = capsys.readouterr().out
    assert "px_cues.jsonl: DIFFERENT" in out and "requests_v1.jsonl: equal" in out
    assert (tmp_path / NAMES[1]).read_bytes() != first[NAMES[1]]                # --check writes nothing


# ------------------------------------------------------------------ the rows fit the registered engine and collector
def test_rows_feed_the_registered_engine_and_collector(rows):
    """Pure functions only: the request body of the main runners and the run-record builder. The answer text below is
    a fixture, not a model output."""
    from vnsoc.run import collect

    first = {}
    for r in rows:
        first.setdefault(r["cell"], r)
    sample = [first[c] for c in ALL_CELLS]
    for mk in MODELS:
        pin = engine.pin(mk)
        reqs = cs.requests_for(sample, mk)
        for q in reqs:
            b = engine.chat_body(q, pin["tag"], 4096, pin.get("think"))
            assert b["model"] == pin["tag"] and b["messages"] == q["messages"] and b["stream"] is False
            # the registered main decoding and nothing else: no penalty override, 128 new tokens
            assert b["options"] == {"temperature": 0.0, "num_predict": 128, "seed": 0, "num_ctx": 4096, "top_p": 1.0}
            assert ("think" in b) == (mk == "qwen3_8b") and b.get("think", False) is False
        todo, state = engine.pending(reqs, [])
        assert todo == reqs and state["done"] == 0
        index = cs.index_for(sample, mk)
        assert list(index) == [q["request_id"] for q in reqs]
        assert [(m["cell"], m["condition"], m["block"]) for m in index.values()] == \
            [(c, "A0" if c == "A0b" else c, "dup" if c == "A0b" else "main") for c in ALL_CELLS]
        raw = [{"request_id": q["request_id"], "outputs": ["ĐÁP ÁN: 5 mg"], "tokens_in": 30, "tokens_out": [7],
                "done_reason": ["stop"], "prompt_hash": q["prompt_hash"]} for q in reqs]
        # cells outside the run-record schema are validated as A1 and renamed by the analysis code (posctl.records)
        as_a1 = {rid: dict(m, condition=m["condition"] if m["condition"] in ("A0", "A1") else "A1")
                 for rid, m in index.items()}
        recs = collect.records(as_a1, raw, "test", "ollama", "2026-12-23")
        assert [x["run_id"] for x in recs] == [q["request_id"] + "#0" for q in reqs]
        assert all(x["model"] == mk and x["max_tokens"] == 128 and x["temperature"] == 0.0 and x["sample_idx"] == 0
                   and x["language"] == "vi" and x["format"] == "short" for x in recs)
        assert [x["prompt_hash"] for x in recs] == [q["prompt_hash"] for q in reqs]
