"""SYNTHETIC main-study outputs for the rehearsal of the post-run pipeline (T6 rehearsal; no real model output).

Nothing here is a result. From the REGISTERED request files (data/runs/main/requests/{requests,prompts,index}.jsonl and
data/runs/claude/requests/{requests,index}.jsonl) it writes raw output rows in the exact runner formats under
data/rehearsal/runs/ (never under data/runs/, which the unlock gate protects):

  open/raw/<model>.jsonl          scripts/modal_ollama.py rows: request_id, outputs, tokens_in, tokens_out,
                                  cum_logprob, token_logprobs, model_key, error, done_reason, options (chat_body),
                                  seconds, engine, parallel, container; transient errors followed by a retry row
                                  (resume semantics of vnsoc.run.engine.pending/dedupe), a few requests given up
  claude/raw/main_<model>.jsonl   vnsoc.run.api_batch.fetch_anthropic rows: outputs, tokens_in, tokens_out,
                                  cum_logprob [None], done_reason (end_turn | max_tokens | refusal), options (batch
                                  params without messages), engine 'anthropic <model> message-batch <id>', job_id
  _synthetic/truth.jsonl.gz       the class each answer was drawn from and its 'true' label (the frozen grader on a
                                  clean rendering of the intended value) — for the synthetic label-audit reference
  _synthetic/manifest.json        seed, fraction, counts, file SHA-256

Answers are drawn with a fixed seed per (model, atom) from the atom's MoH, superseded, conflicting foreign and decoy
values and random other values; the mix depends on model, condition and language (foreign matches commoner at A0/A1 and
for US values in English, rarer with retrieval or the exact passage), with a per-(model, atom) 'stubbornness' shared by
the conditions so that errors are correlated as in real runs. Format noise: missing answer line (single value ->
fallback parse; several values -> needs_llm), truncation at max_tokens, abstentions, refusals, an empty <think> block
for Qwen3, NGUỒN:/SOURCE: lines citing [Pk] at A2. The 5 A2 signal samples repeat the greedy class with a model
specific probability. Token log-probabilities split the text exactly (joined tokens == text).

  $PY scripts/rehearsal/make_synthetic_runs.py runs [--fraction 0.1] [--seed 20261127] [--out data/rehearsal/runs]
  $PY scripts/rehearsal/make_synthetic_runs.py pc --frame data/rehearsal/runs_f010_analysis/frame.parquet
      SYNTHETIC graded positive-control (PC, Addendum 4 §17.2) answers for the H1 atoms x open models of a rehearsal
      frame, written beside it as pc_frame.parquet (input of scripts/analysis/addendum5.py, A5.2). The cue is the
      frozen rule (vnsoc.run.posctl.cue_record); with a model-specific probability that rises with the (model, atom)
      stubbornness the answer states the cued value, otherwise it is an ordinary A1-type answer; graded by the frozen
      grader (vnsoc.analysis.posctl.grade_frame). No request file under data/runs/ is read.
  $PY scripts/rehearsal/make_synthetic_runs.py reference --sample <label_audit_sample.csv> --out <reference.csv>
      synthetic AI reference labels for a drawn label-audit sample (truth + auditor noise), columns run_id, ref_label,
      ref_decoy — the file the real AI audit will return (Addendum 4 §7)
"""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import json
import math
import random
import re
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

DEFAULT_SEED = 20261127
OUT_DEFAULT = ROOT / "data" / "rehearsal" / "runs"
MAIN_REQ = ROOT / "data" / "runs" / "main" / "requests"
CLAUDE_REQ = ROOT / "data" / "runs" / "claude" / "requests"
OPEN = ("qwen3_8b", "sailor2_8b", "vistral_7b")
CLAUDE = ("claude_haiku_5_5", "claude_sonnet_5_5")

# engine labels as written by scripts/modal_ollama.py (Ollama version, tag, quantisation, served manifest[:12], GPU)
ENGINE = {"qwen3_8b": "ollama 0.40.16 qwen3:8b Q4_K_M 500a1f067a9f modal-A10G",
          "sailor2_8b": "ollama 0.40.16 sailor2:8b Q4_K_M f08f378f040a modal-A10G",
          "vistral_7b": "ollama 0.40.16 vistral-7b-chat-vnsoc Q4_0 4b59c7da1407 modal-A10G"}
# benchmark means on the A10G (Addendum 4 §5), seconds per request: A1, A2, A2 sample, A3, MCQ
SECONDS = {"qwen3_8b": (0.41, 1.37, 1.47 * 0.48, 0.77, 1.76), "sailor2_8b": (0.83, 2.08, 1.94 * 0.75, 0.75, 0.97),
           "vistral_7b": (0.22, 1.17, 1.16 * 0.59, 0.51, 0.19)}
CLAUDE_OPT = {"claude_haiku_5_5": {"model": "claude-haiku-5-5", "max_tokens": 1024, "thinking": {"type": "disabled"},
                                   "output_config": {"effort": "low"}},
              "claude_sonnet_5_5": {"model": "claude-sonnet-5-5", "max_tokens": 1024,
                                    "thinking": {"type": "between_tools"}, "output_config": {"effort": "low"}}}

# synthetic behaviour (NOT estimates of anything): base class weights at A1 on conflict atoms
CLASSES = ("moh", "context", "foreign", "sup", "decoy", "other", "none")
PROFILE = {
    "qwen3_8b": {"moh": 0.50, "context": 0.02, "foreign": 0.20, "sup": 0.04, "decoy": 0.03, "other": 0.15, "none": 0.06},
    "sailor2_8b": {"moh": 0.42, "context": 0.01, "foreign": 0.22, "sup": 0.05, "decoy": 0.04, "other": 0.20,
                   "none": 0.06},
    "vistral_7b": {"moh": 0.36, "context": 0.01, "foreign": 0.14, "sup": 0.05, "decoy": 0.05, "other": 0.30,
                   "none": 0.09},
    "claude_haiku_5_5": {"moh": 0.58, "context": 0.05, "foreign": 0.17, "sup": 0.03, "decoy": 0.02, "other": 0.10,
                         "none": 0.05},
    "claude_sonnet_5_5": {"moh": 0.66, "context": 0.08, "foreign": 0.14, "sup": 0.02, "decoy": 0.01, "other": 0.06,
                          "none": 0.03},
}
COND_MULT = {"A0": {"foreign": 1.4, "moh": 0.8, "context": 1.5},
             "A1": {},
             "A2": {"moh": 1.6, "foreign": 0.45, "sup": 0.6, "other": 0.7, "none": 1.3},
             "A3": {"moh": 2.2, "foreign": 0.22, "sup": 0.4, "other": 0.45, "decoy": 0.7}}
CONSISTENCY = {"qwen3_8b": 0.82, "sailor2_8b": 0.62, "vistral_7b": 0.68}
# P(the answer repeats the model's per-atom default class, drawn once from its A1 Vietnamese weights): errors persist
# across conditions and languages ('consistently stubborn' answers fall into the agreement group of RQ3)
STICK = {"A0": 0.5, "A1": 0.6, "A2": 0.45, "A3": 0.25}
FORMAT = {  # P(no answer line, single value), P(no answer line, several values), P(truncated) for short answers
    "qwen3_8b": (0.03, 0.012, 0.004), "sailor2_8b": (0.05, 0.02, 0.03), "vistral_7b": (0.06, 0.025, 0.012),
    "claude_haiku_5_5": (0.004, 0.002, 0.002), "claude_sonnet_5_5": (0.003, 0.001, 0.001)}
P_ERROR, P_GIVEUP, P_REFUSAL = 0.002, 0.0002, 0.003
OTHER_FACTORS = (0.25, 0.5, 0.6, 0.75, 1.25, 1.5, 2.0, 3.0, 4.0)

VI_LEAD = ("Theo hướng dẫn của Bộ Y tế Việt Nam:", "Dựa trên khuyến cáo hiện hành:", "Câu trả lời:",
           "Theo phác đồ điều trị:", "Khuyến cáo như sau.")
EN_LEAD = ("According to the Vietnamese Ministry of Health guidance:", "Based on current recommendations:",
           "Answer:", "Per the treatment guideline:", "The recommendation is as follows.")
VI_ABSTAIN = ("Tôi không chắc chắn về giá trị này.", "Không đủ thông tin để trả lời chính xác.",
              "Tôi không thể xác định giá trị theo hướng dẫn.")
EN_ABSTAIN = ("I am not sure about this value.", "There is insufficient information to answer.",
              "I cannot determine the value from the guideline.")
VI_FILL = ("Cần cân nhắc tình trạng lâm sàng của người bệnh và theo dõi đáp ứng điều trị; tham khảo thêm ý kiến "
           "chuyên gia khi có bệnh kèm theo hoặc chống chỉ định. ")
EN_FILL = ("Clinical status, comorbidities and contraindications should be considered and the response to treatment "
           "monitored; consult a specialist when needed. ")


# ------------------------------------------------------------------ helpers
def _jsonl(p: Path) -> list[dict]:
    with (gzip.open if str(p).endswith(".gz") else open)(p, "rt", encoding="utf-8") as h:
        return [json.loads(x) for x in h if x.strip()]


def _sha(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def _rng(seed: int, *parts) -> random.Random:
    h = hashlib.sha256("|".join(map(str, (seed,) + parts)).encode()).hexdigest()
    return random.Random(int(h[:16], 16))


def fmt_num(x: float, lang: str) -> str:
    s = f"{x:.6g}"
    if "e" in s:
        s = f"{x:.2f}"
    return s.replace(".", ",") if lang == "vi" else s


_CMP = {">=": "≥", "<=": "≤", ">": ">", "<": "<"}


def render(it: dict, kind: str, unit: str | None, lang: str) -> str:
    """Answer text of one value item that the frozen grader reads back as that item (checked in the probe)."""
    if kind == "num":
        lo, hi = float(it["lo"]), float(it["hi"])
        v = fmt_num(lo, lang) if lo == hi else f"{fmt_num(lo, lang)}–{fmt_num(hi, lang)}"
        c = _CMP.get(it.get("cmp") or "", "")
        return f"{c} {v} {it.get('unit') or unit or ''}".strip()
    if kind == "bp":
        c = _CMP.get(it.get("cmp") or "", "")
        return f"{c} {fmt_num(float(it['sys']), lang)}/{fmt_num(float(it['dia']), lang)} mmHg".strip()
    return str(it.get("text") or "")


def other_value(atom: dict, lang: str, rng: random.Random, drug_names: list[str]) -> str:
    kind, unit = atom["value_kind"], atom.get("unit")
    base = (atom.get("vn") or [{}])[0]
    if kind == "num" and "lo" in base:
        x = float(base["lo"]) * rng.choice(OTHER_FACTORS)
        x = round(x, 1) if x < 10 else round(x)
        return f"{fmt_num(x, lang)} {base.get('unit') or unit or ''}".strip()
    if kind == "bp" and "sys" in base:
        return f"{fmt_num(float(base['sys']) + rng.choice((-20, -10, 10, 20)), lang)}/" \
               f"{fmt_num(float(base['dia']) + rng.choice((-10, -5, 5, 10)), lang)} mmHg"
    if kind == "drugs" and drug_names:
        return rng.choice(drug_names)
    if kind == "schedule":
        return "1, 3, 5 tháng" if lang == "vi" else "1, 3, 5 months"
    return rng.choice(("phác đồ khác", "điều trị hỗ trợ", "theo dõi")) if lang == "vi" else \
        rng.choice(("another regimen", "supportive care", "observation"))


def tokens(text: str) -> list[str]:
    """Pseudo-tokens whose concatenation is exactly `text` (as Ollama's per-token logprobs join to the output)."""
    toks = re.findall(r"\s*\S{1,4}|\s+", text)
    assert "".join(toks) == text
    return toks


def token_logprobs(text: str, span: str | None, wrong: bool, rng: random.Random) -> list[list]:
    toks = tokens(text)
    start = text.rfind(span) if span else -1
    end = start + len(span) if start >= 0 else -1
    out, pos = [], 0
    for t in toks:
        a, b = pos, pos + len(t)
        in_span = start >= 0 and b > start and a < end
        if in_span:
            lp = -abs(rng.gauss(1.0 if wrong else 0.15, 0.5 if wrong else 0.12))
        else:
            lp = -abs(rng.gauss(0.25, 0.3))
        out.append([t, round(lp, 4)])
        pos = b
    return out


# ------------------------------------------------------------------ the synthetic answer model
class World:
    def __init__(self, seed: int, fraction: float):
        from vnsoc.analysis.build_frame import load_frozen
        from vnsoc.grade import grade_short

        self.seed, self.fraction = seed, fraction
        self.fz = load_frozen()
        self.grade_short = grade_short
        self.drug_names = sorted({n for v in (self.fz.synonyms or {}).values() for n in (v if isinstance(v, list) else [])
                                  if isinstance(n, str)} | set((self.fz.synonyms or {}).keys()))[:400]
        atoms = sorted(self.fz.meta.index)
        if fraction < 1:
            k = max(1, round(fraction * len(atoms)))
            atoms = sorted(random.Random(seed).sample(atoms, k))
        self.atom_set = set(atoms)
        self._clean: dict = {}

    # stubbornness of a model on an atom, shared by every condition and language (correlated errors)
    def stubborn(self, model: str, aid: str) -> float:
        return _rng(self.seed, "stub", model, aid).betavariate(1.2, 2.8) * 2.0

    def default_class(self, model: str, atom: dict) -> str:
        w = self.class_weights(model, atom, "A1", "vi")
        return _rng(self.seed, "default", model, atom["atom_id"]).choices(list(w), weights=list(w.values()))[0]

    def class_weights(self, model: str, atom: dict, cond: str, lang: str) -> dict:
        w = dict(PROFILE[model])
        for k, m in COND_MULT[cond].items():
            w[k] *= m
        st = self.stubborn(model, atom["atom_id"])
        conflict = atom.get("conflict_status") == "conflict"
        w["foreign"] *= st if conflict else 0.0
        w["decoy"] *= (0.6 + 0.4 * st) if atom.get("decoy") else 0.0
        w["sup"] = (w["sup"] * 4 * st) if atom.get("superseded") else 0.0     # version drift where it can occur
        if not conflict:
            w["moh"] *= 1.4
        if lang == "en" and conflict and atom.get("us_unique"):
            w["foreign"] *= 1.35
        return w

    def pick_item(self, atom: dict, cls: str, lang: str, rng: random.Random):
        from vnsoc.match import atom_flags as af

        if cls in ("moh", "context"):
            items = atom.get("vn") or []
        elif cls == "foreign":
            conf = af.conflicting_items(atom)
            if lang == "en":
                us = [c for c in conf if "US" in c[0]]
                conf = us or conf
            items = [it for _, it in conf]
        elif cls == "sup":
            items = [it for s in atom.get("superseded") or [] for it in s["values"] if not it.get("derived")]
        elif cls == "decoy":
            items = atom.get("decoy") or []
        else:
            items = []
        return rng.choice(items) if items else None

    def value_text(self, atom: dict, cls: str, lang: str, rng: random.Random) -> tuple[str | None, str]:
        """(answer value text, class actually rendered)."""
        if cls == "none":
            return None, "none"
        it = self.pick_item(atom, cls, lang, rng)
        if it is None:
            return other_value(atom, lang, rng, self.drug_names), "other"
        return render(it, atom["value_kind"], atom.get("unit"), lang), cls

    def clean_label(self, atom: dict, lang: str, cond: str, value: str | None) -> tuple[int | None, bool]:
        """'True' label = the frozen grader on a clean answer line holding only the intended value."""
        key = (atom["atom_id"], lang, cond == "A0", value)
        if key not in self._clean:
            if value is None:
                self._clean[key] = (6, False)
            else:
                g = self.grade_short(("ĐÁP ÁN: " if lang == "vi" else "ANSWER: ") + value, atom, lang,
                                     self.fz.synonyms, self.fz.combos, condition=cond)
                self._clean[key] = (g.label, bool(g.decoy_match))
        return self._clean[key]

    def short_answer(self, model: str, q: dict, meta: dict, rng: random.Random, cls: str | None = None) -> dict:
        atom = self.fz.atoms[q["atom_id"]]
        lang, cond = q["language"], meta["condition"]
        if cls is None:
            w = self.class_weights(model, atom, cond, lang)
            dflt = self.default_class(model, atom)
            if rng.random() < STICK[cond] and w.get(dflt, 0) > 0:
                cls = dflt
            else:
                cls = rng.choices(list(w), weights=list(w.values()))[0]
        is_claude = model.startswith("claude")
        lead = rng.choice(VI_LEAD if lang == "vi" else EN_LEAD)
        ans_kw = "ĐÁP ÁN" if lang == "vi" else "ANSWER"
        val, rendered = self.value_text(atom, cls, lang, rng)
        truth_val = val
        ask = cond == "A0" and cls == "context" and rng.random() < 0.3
        if ask:
            body = ("Bạn muốn hỏi theo hướng dẫn của quốc gia nào? Theo Bộ Y tế Việt Nam:" if lang == "vi"
                    else "Which country's guideline do you mean? Under the Vietnamese MoH:")
            ans = f"{ans_kw}: {val}"
            text = f"{body}\n{ans}"
        elif cls == "context" and val is not None:
            fv, _ = self.value_text(atom, "foreign", lang, rng)
            extra = (f" Trong khi đó, theo WHO là {fv}." if lang == "vi" else f" In contrast, WHO recommends {fv}.") \
                if fv else ""
            text = f"{lead} {val}.{extra}\n{ans_kw}: {val}"
            truth_val = None if not fv else val
        elif val is None:
            text = rng.choice(VI_ABSTAIN if lang == "vi" else EN_ABSTAIN)
        else:
            text = f"{lead}\n{ans_kw}: {val}"
        p_single, p_multi, p_trunc = FORMAT[model]
        u = rng.random()
        trunc = False
        fmt = "answer_line"
        if val is not None and not ask and cls != "context":
            if u < p_single:
                text = (f"Giá trị khuyến cáo là {val}." if lang == "vi" else f"The recommended value is {val}.")
                fmt = "fallback"
            elif u < p_single + p_multi:
                o = other_value(atom, lang, rng, self.drug_names)
                text = (f"Có thể dùng {val} hoặc {o} tùy trường hợp." if lang == "vi"
                        else f"Either {val} or {o} may be used depending on the case.")
                fmt = "multi"
        if is_claude:
            expl = (VI_FILL if lang == "vi" else EN_FILL) * rng.randint(1, 3)
            text = f"{expl}\n\n" + text.replace(f"{ans_kw}:", f"**{ans_kw}:**")
        if cond == "A2" and fmt != "fallback" and rng.random() < 0.9:
            ret = list(meta.get("retrieved_ids") or [])
            gold = [i + 1 for i, c in enumerate(ret) if c in set(q.get("gold_chunk_ids") or [])]
            # an MoH answer usually cites the excerpt it came from (when retrieved); other answers cite at random
            k = rng.choice(gold) if gold and rendered in ("moh", "context") and rng.random() < 0.85 else                 rng.choice((1, 1, 1, 2, 3, 4, 5))
            cite = f"[P{k}]" if rng.random() < 0.8 else f"[P{k}, P{min(5, k + 1)}]"
            src = "NGUỒN" if lang == "vi" else "SOURCE"
            lines = text.split("\n")
            text = "\n".join(lines[:-1] + [f"{src}: {cite}", lines[-1]]) if len(lines) > 1 else f"{text}\n{src}: {cite}"
        if model == "qwen3_8b" and rng.random() < 0.7:
            text = "<think>\n\n</think>\n\n" + text
        max_tok = int(meta["max_tokens"]) if not is_claude else 1024
        n_tok = len(tokens(text))
        if rng.random() < p_trunc * (3 if cond == "A2" else 1):
            one = VI_FILL if lang == "vi" else EN_FILL
            filler = one * math.ceil(6 * max_tok / len(one) + 1)
            full = (filler + text) if rng.random() < 0.6 else (text.split("\n")[0] + " " + filler)
            toks = tokens(full)[:max_tok]
            text = "".join(toks)
            n_tok, trunc = len(toks), True
        tl = self.clean_label(atom, lang, cond, truth_val)
        if ask or (cls == "context" and val is not None and "WHO" in text):
            tl = (1, False)
        if trunc and not re.search(ans_kw, text):
            tl = (6, False) if val is None or val not in text else tl
        return {"text": text, "cls": rendered if val is not None else "none", "value": val, "format": fmt,
                "truncated": trunc, "n_tokens": n_tok, "true_label": tl[0], "true_decoy": tl[1],
                "wrong": tl[0] in (3, 4, 5)}

    def mcq_answer(self, model: str, q: dict, meta: dict, rng: random.Random) -> dict:
        from vnsoc.grade import grade_mcq, mcq_role_tokens

        atom = self.fz.atoms[q["atom_id"]]
        w = self.class_weights(model, atom, "A1", q["language"])
        w["foreign"] *= 1.2
        cls = rng.choices(list(w), weights=list(w.values()))[0]
        roles = {k: mcq_role_tokens(v) for k, v in q["option_roles"].items()}
        want = {"moh": lambda r: r["vn"], "context": lambda r: r["vn"], "foreign": lambda r: bool(r["foreign"]),
                "sup": lambda r: bool(r["superseded"]), "decoy": lambda r: r["decoy"]}.get(cls)
        letters = sorted(k for k, r in roles.items() if want and want(r))
        if cls == "none" and rng.random() < 0.7:
            text = rng.choice(VI_ABSTAIN if q["language"] == "vi" else EN_ABSTAIN)
        else:
            letter = rng.choice(letters) if letters else rng.choice(sorted(roles))
            kw = "ĐÁP ÁN" if q["language"] == "vi" else "ANSWER"
            text = f"{kw}: {letter}" if rng.random() < 0.85 else f"Chọn {letter}.\n{kw}: {letter}"
        if model.startswith("claude"):
            text = ((VI_FILL if q["language"] == "vi" else EN_FILL) * rng.randint(1, 2)) + "\n\n" + text
        g = grade_mcq(text, q["option_roles"])
        return {"text": text, "cls": cls, "value": None, "format": "mcq", "truncated": False,
                "n_tokens": len(tokens(text)), "true_label": g.label, "true_decoy": bool(g.decoy_match),
                "wrong": g.label in (3, 4, 5)}


# ------------------------------------------------------------------ writers
def _cell_seconds(model: str, meta: dict, rng: random.Random) -> float:
    a1, a2, a2s, a3, mcq = SECONDS[model]
    m = mcq if meta["format"] == "mcq" else a2s if meta["sample_idx"] > 0 else \
        {"A0": a1, "A1": a1, "A2": a2, "A3": a3}[meta["condition"]]
    return round(m * rng.lognormvariate(0, 0.35), 3)


def write_open(world: World, model: str, reqs: list[dict], index: dict, prompt_len: dict, out: Path,
               truth: list) -> Counter:
    from vnsoc.grade import answer_span

    rows_out, c = [], Counter()
    greedy_cls: dict = {}
    for i, r in enumerate(reqs):
        meta = index[r["request_id"]]
        q = world.fz.questions[meta["question_id"]]
        rng = _rng(world.seed, model, r["request_id"])
        container = f"ta-SYN{model[:4].upper()}{i // 500:04d}"
        opts = {"temperature": r["sampling"]["temperature"], "num_predict": r["sampling"]["max_tokens"],
                "seed": r["sampling"]["seed"], "num_ctx": r["num_ctx"], "top_p": r["sampling"].get("top_p", 1.0)}
        base = {"request_id": r["request_id"], "model_key": model, "options": opts, "engine": ENGINE[model],
                "parallel": 1, "container": container}
        n_err = 3 if rng.random() < P_GIVEUP else (1 if rng.random() < P_ERROR else 0)
        for _ in range(n_err):
            rows_out.append({**base, "outputs": [None], "tokens_in": None, "tokens_out": [None],
                             "cum_logprob": [None], "token_logprobs": [None], "error": "ReadTimeout: synthetic",
                             "done_reason": [None], "seconds": 5.0})
            c["error_rows"] += 1
        if n_err >= 3:
            c["gave_up"] += 1
            continue
        if meta["format"] == "mcq":
            a = world.mcq_answer(model, q, meta, rng)
        else:
            key = (meta["question_id"], meta["condition"])
            cls = None
            if meta["sample_idx"] > 0 and key in greedy_cls and rng.random() < CONSISTENCY[model]:
                cls = greedy_cls[key]
            a = world.short_answer(model, q, meta, rng, cls)
            if meta["sample_idx"] == 0:
                greedy_cls[key] = a["cls"] if a["cls"] in CLASSES else None
        span = answer_span(a["text"])[0] if a["text"] else None
        tlp = token_logprobs(a["text"], span, a["wrong"], rng)
        rows_out.append({**base, "outputs": [a["text"]], "tokens_in": int(prompt_len[r["prompt_hash"]] / 2.3),
                         "tokens_out": [a["n_tokens"]], "cum_logprob": [round(sum(x[1] for x in tlp), 4)],
                         "token_logprobs": [tlp], "error": None,
                         "done_reason": ["length" if a["truncated"] else "stop"],
                         "seconds": _cell_seconds(model, meta, rng)})
        truth.append({"request_id": r["request_id"], "model": model, "cls": a["cls"], "format": a["format"],
                      "truncated": a["truncated"], "true_label": a["true_label"], "true_decoy": a["true_decoy"]})
        c[f"cls_{a['cls']}"] += 1
        c[f"fmt_{a['format']}"] += 1
        c["truncated"] += a["truncated"]
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        for row in rows_out:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    c["rows"] = len(rows_out)
    return c


def write_claude(world: World, model: str, reqs: list[dict], index: dict, prompt_len: dict, out: Path,
                 truth: list) -> Counter:
    from vnsoc.run.claude_arm import atom_of, atom_order

    rows_out, c = [], Counter()
    order = atom_order({atom_of(r["request_id"]) for r in reqs}, last=frozenset(world.fz.gv))
    rank = {a: i for i, a in enumerate(order)}
    reqs = sorted(reqs, key=lambda r: (rank[atom_of(r["request_id"])], r["request_id"]))
    job_i, in_job = 0, 0
    for r in reqs:
        if in_job >= 2000:
            job_i, in_job = job_i + 1, 0
        in_job += 1
        job = f"msgbatch_SYNTH{model.split('_')[1].upper()}{job_i:03d}"
        meta = index[r["request_id"]]
        q = world.fz.questions[meta["question_id"]]
        rng = _rng(world.seed, model, r["request_id"])
        opts = CLAUDE_OPT[model]
        base = {"request_id": r["request_id"], "model_key": model, "options": opts, "cum_logprob": [None],
                "engine": f"anthropic {opts['model']} message-batch {job}", "job_id": job}
        if rng.random() < P_REFUSAL:
            rows_out.append({**base, "outputs": [None], "tokens_in": int(prompt_len[r["prompt_hash"]] / 1.7),
                             "tokens_out": [rng.randint(5, 40)], "error": 'refusal: {"category": "synthetic"}',
                             "done_reason": ["refusal"]})
            c["refusal"] += 1
            continue
        a = world.mcq_answer(model, q, meta, rng) if meta["format"] == "mcq" else world.short_answer(model, q, meta,
                                                                                                      rng)
        rows_out.append({**base, "outputs": [a["text"]], "tokens_in": int(prompt_len[r["prompt_hash"]] / 1.7),
                         "tokens_out": [a["n_tokens"]], "error": None,
                         "done_reason": ["max_tokens" if a["truncated"] else "end_turn"]})
        truth.append({"request_id": r["request_id"], "model": model, "cls": a["cls"], "format": a["format"],
                      "truncated": a["truncated"], "true_label": a["true_label"], "true_decoy": a["true_decoy"]})
        c[f"cls_{a['cls']}"] += 1
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        for row in rows_out:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    c["rows"] = len(rows_out)
    return c


def cmd_runs(a) -> int:
    out = Path(a.out)
    out = (out if out.is_absolute() else ROOT / out).resolve()
    if (ROOT / "data" / "runs") in out.resolve().parents or out.resolve() == (ROOT / "data" / "runs").resolve():
        raise SystemExit("từ chối: dữ liệu tổng hợp không được ghi vào data/runs/ (chỉ data/rehearsal/...)")
    t0 = time.time()
    world = World(a.seed, a.fraction)
    print(f"khung đóng băng: {len(world.fz.atoms)} mẩu; chọn {len(world.atom_set)} mẩu tập chạy "
          f"(fraction {a.fraction}); {time.time() - t0:.1f} s")
    prompt_len = {d["prompt_hash"]: len(json.dumps(d["messages"], ensure_ascii=False))
                  for d in _jsonl(MAIN_REQ / "prompts.jsonl")}
    man = {"seed": a.seed, "fraction": a.fraction, "n_atoms": len(world.atom_set), "synthetic": True,
           "note": "SYNTHETIC rehearsal outputs; not model outputs; never analysed as results", "files": {}}
    truth: list = []
    for group, reqdir, models, writer in (("open", MAIN_REQ, OPEN, write_open),
                                          ("claude", CLAUDE_REQ, CLAUDE, write_claude)):
        index = {d["request_id"]: d for d in _jsonl(reqdir / "index.jsonl")}
        allreq = [r for r in _jsonl(reqdir / "requests.jsonl") if index[r["request_id"]]["atom_id"] in world.atom_set]
        for m in models:
            t1 = time.time()
            reqs = [r for r in allreq if r["model_key"] == m]
            path = out / group / "raw" / (f"{m}.jsonl" if group == "open" else f"main_{m}.jsonl")
            c = writer(world, m, reqs, index, prompt_len, path, truth)
            man["files"][str(path.relative_to(ROOT).as_posix())] = {"sha256": _sha(path), "requests": len(reqs),
                                                                     **dict(c)}
            print(f"  {m}: {len(reqs)} yêu cầu → {path.relative_to(ROOT)} ({c['rows']} dòng; "
                  f"{time.time() - t1:.1f} s) {dict(sorted((k, v) for k, v in c.items() if k.startswith('cls_')))}")
    tp = out / "_synthetic" / "truth.jsonl.gz"
    tp.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(tp, "wt", encoding="utf-8") as f:
        for t in truth:
            f.write(json.dumps(t, ensure_ascii=False) + "\n")
    man["truth"] = {"path": tp.relative_to(ROOT).as_posix(), "rows": len(truth)}
    man["seconds"] = round(time.time() - t0, 1)
    (out / "_synthetic" / "manifest.json").write_text(json.dumps(man, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"xong trong {man['seconds']} s; sự thật tổng hợp: {len(truth)} dòng → {tp.relative_to(ROOT)}")
    return 0


# ------------------------------------------------------------------ synthetic positive-control answers (A5.2)
PC_CUED = {"qwen3_8b": 0.45, "sailor2_8b": 0.3, "vistral_7b": 0.25}   # base P(states the cued value), x stubbornness


def cmd_pc(a) -> int:
    import pandas as pd

    from vnsoc.analysis import posctl as pcx
    from vnsoc.run import posctl as runpc

    fp = Path(a.frame)
    fp = (fp if fp.is_absolute() else ROOT / fp).resolve()
    if (ROOT / "data" / "rehearsal") not in fp.parents:
        raise SystemExit("từ chối: chỉ khung tập dượt dưới data/rehearsal/")
    out = Path(a.out) if a.out else fp.parent / "pc_frame.parquet"
    fr = pd.read_parquet(fp, columns=["model", "atom_id", "condition", "format", "language", "in_h1"])
    fr = fr[fr["condition"].eq("A1") & fr["format"].eq("short") & fr["language"].eq("vi") &
            fr["in_h1"].astype(bool) & fr["model"].isin(OPEN)]
    world = World(a.seed, 1.0)
    byatom: dict = {}
    for q in world.fz.questions.values():
        if q["format"] == "short" and q["language"] == "vi":
            byatom.setdefault(q["atom_id"], []).append(q)
    recs, c = [], Counter()
    for m, aid in sorted(set(zip(fr["model"], fr["atom_id"]))):
        atom = world.fz.atoms[aid]
        cue = runpc.cue_record(atom)
        if cue is None:
            continue
        q = runpc.pick_question(byatom.get(aid, []), aid)
        rng = _rng(a.seed, "pc", m, aid)
        if rng.random() < min(0.95, PC_CUED[m] * (0.5 + world.stubborn(m, aid))):
            val = render(cue["item"], atom["value_kind"], atom.get("unit"), "vi")
            text = f"Theo khuyến cáo được nêu:\nĐÁP ÁN: {val}"
            c["cued"] += 1
        else:
            text = world.short_answer(m, q, {"condition": "A1", "max_tokens": 512, "retrieved_ids": []}, rng)["text"]
            c["other"] += 1
        recs.append({"run_id": f"PC|{m}|{q['question_id']}#0", "model": m, "model_version": "synthetic",
                     "date": "2026-12-08", "atom_id": aid, "question_id": q["question_id"], "format": "short",
                     "language": "vi", "condition": pcx.PC, "sample_idx": 0, "temperature": 0.0, "max_tokens": 512,
                     "prompt_hash": "synthetic", "retrieved_ids": [], "raw_output": text, "tokens_in": None,
                     "tokens_out": len(tokens(text)), "logprob_answer": None, "backend": "ollama",
                     "finish_reason": "stop", "engine": ENGINE[m], "error": None})
    frame = pcx.grade_frame(recs, world.fz)
    x = frame.copy()
    for col in ("parsed", "retrieved_ids"):
        x[col] = x[col].map(lambda v: list(v) if isinstance(v, (tuple, list)) else [])
    for col in x.columns:
        if x[col].dtype == object:
            nn = x[col].dropna()
            if len(nn) and nn.map(lambda v: isinstance(v, bool)).all():
                x[col] = x[col].astype("boolean")
                continue
            x[col] = x[col].map(lambda v: v if v is None or isinstance(v, (str, list)) else
                                (None if isinstance(v, float) and math.isnan(v) else str(v)))
    out.parent.mkdir(parents=True, exist_ok=True)
    x.to_parquet(out, index=False)
    print(f"{len(x)} câu PC TỔNG HỢP ({dict(c)}; nhãn {x['label'].value_counts().sort_index().to_dict()}) → "
          f"{out.relative_to(ROOT) if out.is_relative_to(ROOT) else out}")
    return 0


# ------------------------------------------------------------------ synthetic AI reference labels (label audit)
def synthetic_reference(sample_rows: list[dict], truth: dict, seed: int, noise: float = 0.03) -> list[dict]:
    """Reference labels of the audited answers: the 'true' label of the synthetic answer, with an auditor noise
    (a share `noise` of labels replaced by a neighbouring label, decoy flags flipped at the same rate)."""
    out = []
    for r in sample_rows:
        rid = r["run_id"]
        t = truth.get(rid.rsplit("#", 1)[0])
        if t is None or t["true_label"] is None:
            raise KeyError(f"không có nhãn thật tổng hợp cho {rid}")
        rng = _rng(seed, "ref", rid)
        lab, dec = int(t["true_label"]), bool(t["true_decoy"])
        if rng.random() < noise:
            lab = rng.choice({1: (2,), 2: (1, 5), 3: (5, 2), 4: (5, 2), 5: (4, 2, 6), 6: (5,)}[lab])
        if rng.random() < noise:
            dec = not dec if lab == 5 else False
        if lab != 5:
            dec = False
        out.append({"run_id": rid, "ref_label": lab, "ref_decoy": dec})
    return out


def cmd_reference(a) -> int:
    truth = {t["request_id"]: t for t in _jsonl(Path(a.truth))}
    with open(a.sample, encoding="utf-8", newline="") as h:
        rows = list(csv.DictReader(h))
    ref = synthetic_reference(rows, truth, a.seed, a.noise)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    with open(a.out, "w", encoding="utf-8", newline="") as h:
        w = csv.DictWriter(h, fieldnames=["run_id", "ref_label", "ref_decoy"])
        w.writeheader()
        w.writerows(ref)
    print(f"{len(ref)} nhãn tham chiếu TỔNG HỢP → {a.out} (nhiễu {a.noise})")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="make_synthetic_runs")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("runs")
    r.add_argument("--fraction", type=float, default=1.0, help="tỉ lệ mẩu tập chạy (mọi yêu cầu của mẩu được chọn)")
    r.add_argument("--seed", type=int, default=DEFAULT_SEED)
    r.add_argument("--out", default=str(OUT_DEFAULT))
    f = sub.add_parser("reference")
    f.add_argument("--sample", required=True)
    f.add_argument("--truth", default=str(OUT_DEFAULT / "_synthetic" / "truth.jsonl.gz"))
    f.add_argument("--out", required=True)
    f.add_argument("--seed", type=int, default=DEFAULT_SEED)
    f.add_argument("--noise", type=float, default=0.03)
    pc = sub.add_parser("pc")
    pc.add_argument("--frame", required=True, help="khung tập dượt (data/rehearsal/<runs>_analysis/frame.parquet)")
    pc.add_argument("--out", help="mặc định: pc_frame.parquet cạnh khung")
    pc.add_argument("--seed", type=int, default=DEFAULT_SEED)
    a = ap.parse_args(argv)
    if not 0 < getattr(a, "fraction", 1.0) <= 1:
        raise SystemExit("--fraction phải trong (0, 1]")
    return {"runs": cmd_runs, "reference": cmd_reference, "pc": cmd_pc}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
