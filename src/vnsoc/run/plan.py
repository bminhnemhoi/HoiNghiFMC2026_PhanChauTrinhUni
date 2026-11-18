"""Build the request set and the expected-count run plan for a run matrix (T1.4 pilot; T4.3/T5.x reuse it).

Pilot matrix (proposal §5.7): short answers at A0, A1, A3 x VI/EN for every atom; MCQs (both orders) at A1 for
conflict / superseded atoms; greedy decoding, 128 tokens (configs/conditions.yaml decoding).
Writes: <out>/requests.jsonl (Kaggle runner format), <out>/index.jsonl (request metadata for collect), and the plan
{"<model_key>|<condition>|<language>|<format>": n} used by `vnsoc.check runs`.

  $PY -m vnsoc.run.plan --questions data/interim/pilot_questions.jsonl --atoms data/interim/pilot_atoms.jsonl \
      --passages data/interim/pilot_passages.jsonl --models qwen3_8b cheap_1 --out data/runs/pilot/requests \
      --plan results/run_plan_pilot.json
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from vnsoc.run.api_batch import prompt_hash
from vnsoc.run.prompts import conditions, messages, request_id

PILOT_SHORT = ("A0", "A1", "A3")
PILOT_MCQ = ("A1",)


def _jsonl(p) -> list[dict]:
    return [json.loads(x) for x in Path(p).read_text(encoding="utf-8").splitlines() if x.strip()]


def build(questions: list[dict], atoms: dict[str, dict], passages: dict[str, str], model_keys: list[str],
          short_conds=PILOT_SHORT, mcq_conds=PILOT_MCQ, root=None) -> tuple[list[dict], list[dict], dict]:
    dec = conditions(root)["decoding"]
    reqs, index, plan = [], [], {}
    for q in questions:
        conds = short_conds if q["format"] == "short" else mcq_conds if q["format"] == "mcq" else ()
        for c in conds:
            a = atoms[q["atom_id"]]
            passage = passages.get(q.get("oracle_passage_id") or "") if c == "A3" else None
            if c == "A3" and not passage:
                continue
            msgs = messages(q, c, a, passage, root)
            for mk in model_keys:
                rid = request_id(q["question_id"], c, mk, 0)
                reqs.append({"request_id": rid, "model_key": mk, "messages": msgs,
                             "sampling": {"temperature": dec["temperature"], "max_tokens": dec["max_tokens"]}})
                index.append({"request_id": rid, "question_id": q["question_id"], "atom_id": q["atom_id"],
                              "format": q["format"], "language": q["language"], "condition": c, "model_key": mk,
                              "sample_idx": 0, "temperature": dec["temperature"], "max_tokens": dec["max_tokens"],
                              "prompt_hash": prompt_hash(msgs), "retrieved_ids": []})
                k = f"{mk}|{c}|{q['language']}|{q['format']}"
                plan[k] = plan.get(k, 0) + 1
    return reqs, index, plan


MAIN_SHORT = ("A0", "A1", "A2", "A3")
QUEUE_SEED = 20261001                 # seeded atom order of the main queue (Addendum 4 §4)
MAIN_MCQ = ("A1",)


def load_retrieved(path) -> dict[str, list[str]]:
    """question_id -> top-k chunk ids (data/processed/rag/retrieved_v1.jsonl; the first line is metadata)."""
    out = {}
    for x in Path(path).read_text(encoding="utf-8").splitlines():
        if x.strip():
            d = json.loads(x)
            if not d.get("_meta"):
                out[d["question_id"]] = d["chunk_ids"]
    return out


def build_main(questions: list[dict], atoms: dict[str, dict], passages: dict[str, str],
               retrieved: dict[str, list[str]], chunks: dict[str, dict], model_keys: list[str],
               signal_models: tuple[str, ...] | None = None, last_atoms: frozenset[str] = frozenset(),
               stage: str = "main", root=None) -> tuple[list[dict], list[dict], dict, dict[str, list[dict]]]:
    """Main-study request set (R2.1; prereg §2.5 run matrix after DR6/D60): every short question at A0, A1, A2, A3
    (A3 only with an oracle passage) greedily (sample 0; temperature 0, seed 0), the RQ3 signal samples at A2
    (conditions signal_sampling: n, temperature, top_p; seed `engine.sample_seed`) for the models in `signal_models`,
    every MCQ at A1. Vignettes (A6), A4 and A5 are not run (DR6). Messages are stored once per prompt hash
    (returned `prompts`), requests point to them. Queue order per model (rev-feasibility#7, DR6 overrun plan):
    greedy cells, then signal samples, and the atoms in `last_atoms` (grader-validation atoms, excluded from every
    analysis) at the very end; inside each block requests are grouped by context window (a different num_ctx makes
    Ollama reload the model: one load per window, Addendum 4 §2/§4), then by atom in a seeded random order
    (QUEUE_SEED), question, condition and sample index (the 5 samples of a question are consecutive, so their shared
    prompt is reused). Returns (requests, index, plan counts, prompts)."""
    from vnsoc.run.engine import engine_config, sample_seed

    cond = conditions(root)
    dec, sig = cond["decoding"], cond["signal_sampling"]
    eng = engine_config(root)
    mcq_max = int(eng.get("mcq_max_tokens", dec["max_tokens"]))          # prereg §2.5: MCQ max 384 new tokens
    ctx_default, ctx_by = int(eng.get("num_ctx", 4096)), eng.get("num_ctx_by_condition") or {}
    signal_models = tuple(model_keys) if signal_models is None else signal_models
    prompts: dict[str, list[dict]] = {}
    rows: list[tuple[tuple, dict, dict]] = []
    plan: dict[str, int] = {}
    mk_order = {m: i for i, m in enumerate(model_keys)}
    # Atoms in a fixed random order (review M2 round 2, rev-methods#4): questions_v1 is grouped by document, so a run cut
    # short would lose whole documents; with a seeded shuffle the completed part of any block is a random subset.
    import random as _random

    atom_ids = sorted({q["atom_id"] for q in questions})
    _random.Random(QUEUE_SEED).shuffle(atom_ids)
    atom_rank = {a: i for i, a in enumerate(atom_ids)}
    for qi, q in enumerate(questions):
        fmt = q["format"]
        conds = MAIN_SHORT if fmt == "short" else MAIN_MCQ if fmt == "mcq" else ()
        a = atoms[q["atom_id"]]
        for c in conds:
            passage = passages.get(q.get("oracle_passage_id") or "") if c == "A3" else None
            if c == "A3" and not passage:
                continue
            rids = retrieved.get(q["question_id"]) if c == "A2" else None
            if c == "A2" and not rids:
                raise ValueError(f"thiếu truy xuất A2 cho {q['question_id']}")
            msgs = messages(q, c, a, passage, root, [chunks[i] for i in rids] if rids else None)
            ph = prompt_hash(msgs)
            prompts[ph] = msgs
            for mk in model_keys:
                ks = [0] + (list(range(1, sig["n"] + 1)) if c == sig["condition"] and fmt == "short"
                            and mk in signal_models else [])
                max_new = mcq_max if fmt == "mcq" else dec["max_tokens"]
                for k in ks:
                    if k == 0:
                        sampling = {"temperature": dec["temperature"], "max_tokens": max_new, "seed": dec["seed"]}
                    else:
                        sampling = {"temperature": sig["temperature"], "top_p": sig["top_p"],
                                    "max_tokens": max_new, "seed": sample_seed(q["question_id"], c, k)}
                    rid = request_id(q["question_id"], c, mk, k)
                    req = {"request_id": rid, "model_key": mk, "prompt_hash": ph, "sampling": sampling,
                           "num_ctx": int(ctx_by.get(c, ctx_default)), "stage": stage}
                    meta = {"request_id": rid, "question_id": q["question_id"], "atom_id": q["atom_id"],
                            "format": fmt, "language": q["language"], "condition": c, "model_key": mk,
                            "sample_idx": k, "temperature": sampling["temperature"], "top_p": sampling.get("top_p"),
                            "seed": sampling["seed"], "max_tokens": sampling["max_tokens"], "prompt_hash": ph,
                            "num_ctx": req["num_ctx"], "retrieved_ids": list(rids or [])}
                    key = (mk_order[mk], q["atom_id"] in last_atoms, k > 0, req["num_ctx"], atom_rank[q["atom_id"]], qi,
                           c, k)
                    rows.append((key, req, meta))
                    pk = f"{mk}|{c}|{q['language']}|{'short_sampled' if k > 0 else fmt}"
                    plan[pk] = plan.get(pk, 0) + 1
    rows.sort(key=lambda t: t[0])
    return [r for _, r, _ in rows], [m for _, _, m in rows], dict(sorted(plan.items())), prompts


def load_requests(path, model_key: str | None = None) -> list[dict]:
    """Requests of a request file with their messages resolved from the sibling prompts.jsonl when the request only
    carries a prompt_hash (main-study format)."""
    p = Path(path)
    reqs = [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]
    if model_key:
        reqs = [r for r in reqs if r["model_key"] == model_key]
    if any("messages" not in r for r in reqs):
        pf = p.with_name("prompts.jsonl")
        prompts = {d["prompt_hash"]: d["messages"] for d in _jsonl(pf)}
        for r in reqs:
            if "messages" not in r:
                r["messages"] = prompts[r["prompt_hash"]]
    return reqs


def main_cli(argv=None) -> int:
    """$PY -m vnsoc.run.plan main --models qwen3_8b sailor2_8b vistral_7b --out data/runs/main/requests
    [--claude claude_sonnet_5_5 claude_haiku_5_5 --claude-out data/runs/claude/requests]"""
    from vnsoc.paths import paths as _paths

    ap = argparse.ArgumentParser(prog="run.plan main")
    ap.add_argument("--models", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--plan-check", default="results/run_plan.json", help="kế hoạch đã đăng ký phải khớp (\"\" = bỏ)")
    ap.add_argument("--no-signal", action="store_true", help="không sinh 5 mẫu A2 (nhánh API)")
    ap.add_argument("--stage", default="main")
    a = ap.parse_args(argv)
    P = _paths()
    fz = P.root / "data" / "frozen"
    atoms = {x["atom_id"]: x for x in _jsonl(fz / "atoms_v1.jsonl")}
    qs = _jsonl(fz / "questions_v1.jsonl")
    passages = {x["passage_id"]: x["text"] for x in _jsonl(P.root / "data" / "interim" / "passages.jsonl")}
    rag = P.root / "data" / "processed" / "rag"
    chunks = {c["chunk_id"]: c for c in _jsonl(rag / "chunks.jsonl")}
    retrieved = load_retrieved(rag / "retrieved_v1.jsonl")
    gv = set()
    for f in sorted((P.root / "data" / "interim").glob("grader_validation_atoms*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        d = d.get("strata", d)
        gv |= {i for v in (d.values() if isinstance(d, dict) else [d]) for i in v}
    reqs, index, plan, prompts = build_main(qs, atoms, passages, retrieved, chunks, a.models,
                                            signal_models=() if a.no_signal else None, last_atoms=frozenset(gv),
                                            stage=a.stage)
    if a.plan_check:
        reg = json.loads((P.root / a.plan_check).read_text(encoding="utf-8"))
        reg = {k: v for k, v in reg.items() if k.split("|")[0] in a.models}
        if reg != plan:
            diff = sorted(set(reg.items()) ^ set(plan.items()))[:10]
            raise SystemExit(f"kế hoạch dựng KHÔNG khớp {a.plan_check}: {diff}")
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "prompts.jsonl").write_text("".join(json.dumps({"prompt_hash": h, "messages": m}, ensure_ascii=False) + "\n"
                                               for h, m in sorted(prompts.items())), encoding="utf-8")
    for name, rows in (("requests.jsonl", reqs), ("index.jsonl", index)):
        (out / name).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    (out / "plan.json").write_text(json.dumps(plan, indent=1), encoding="utf-8")
    print(f"{len(reqs)} yêu cầu, {len(prompts)} prompt, {len(plan)} ô → {out} (grader-validation cuối hàng: {len(gv)} mẩu)")
    return 0


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv and argv[0] == "main":
        return main_cli(argv[1:])
    ap = argparse.ArgumentParser(prog="run.plan")
    ap.add_argument("--questions", required=True)
    ap.add_argument("--atoms", required=True)
    ap.add_argument("--passages", required=True)
    ap.add_argument("--models", nargs="+", required=True)
    ap.add_argument("--out", required=True, help="thư mục ghi requests.jsonl + index.jsonl")
    ap.add_argument("--plan", required=True)
    ap.add_argument("--short-conds", nargs="*", default=list(PILOT_SHORT), help="điều kiện cho câu ngắn (mặc định thí điểm)")
    ap.add_argument("--mcq-conds", nargs="*", default=list(PILOT_MCQ), help="điều kiện cho trắc nghiệm ([] = không chạy)")
    ap.add_argument("--atom-ids", help="JSON {nhóm: [atom_id]} hoặc danh sách: chỉ các mẩu này (R1.2a)")
    a = ap.parse_args(argv)
    atoms = {x["atom_id"]: x for x in _jsonl(a.atoms)}
    passages = {x["passage_id"]: x["text"] for x in _jsonl(a.passages)}
    qs = _jsonl(a.questions)
    if a.atom_ids:
        sel = json.loads(Path(a.atom_ids).read_text(encoding="utf-8"))
        sel = sel.get("strata", sel)
        keep = {i for v in (sel.values() if isinstance(sel, dict) else [sel]) for i in v}
        qs = [q for q in qs if q["atom_id"] in keep]
    reqs, index, plan = build(qs, atoms, passages, a.models, tuple(a.short_conds), tuple(a.mcq_conds))
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for name, rows in (("requests.jsonl", reqs), ("index.jsonl", index)):
        (out / name).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    Path(a.plan).parent.mkdir(parents=True, exist_ok=True)
    Path(a.plan).write_text(json.dumps(dict(sorted(plan.items())), indent=1), encoding="utf-8")
    print(f"{len(reqs)} yêu cầu cho {len(a.models)} mô hình; kế hoạch {len(plan)} ô → {a.plan}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
