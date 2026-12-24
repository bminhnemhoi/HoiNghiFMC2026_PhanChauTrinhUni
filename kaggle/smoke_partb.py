"""Part B of the Kaggle smoke test: can llama-cpp-python score candidate strings on the GGUF blob Ollama pulled?

Usage: python smoke_partb.py <private.json> <out.json>     (non-study prompts only; writes counts and statistics)

Checks, per model:
  load   the blob starts with GGUF, has the pinned SHA-256, loads with every layer on the GPU;
  G1     token count of the rendered prompt against Ollama's prompt_eval_count (with and without BOS);
  G2     the tokens Ollama generated, teacher-forced: per-token log-probability against Ollama's own values;
  stub   log-probability of the answer-line stub, with and without a leading space;
  first  next-token log-probabilities after the stub against Ollama raw mode (top 20);
  CAL    30 known-number questions: does the known number rank first among five candidates?

The pure helpers at the top have no dependency on llama_cpp (tests/test_kaggle_smoke.py).
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import sys
import time

NUM_FIRST = re.compile(rb"^ ?[0-9]")
DIGIT_FIRST = re.compile(rb"^[0-9]")


def common_prefix(a: list[int], b: list[int]) -> int:
    n = 0
    for x, y in zip(a, b):
        if x != y:
            break
        n += 1
    return n


def log_softmax(row):
    import numpy as np
    x = np.asarray(row, dtype=np.float64)
    m = x.max()
    return x - (m + math.log(np.exp(x - m).sum()))


def logsumexp(xs: list[float]) -> float:
    m = max(xs)
    return m + math.log(sum(math.exp(x - m) for x in xs))


def forms(value: str) -> list[str]:
    """Surface forms of a number: integers have one; a decimal has the comma and the point form."""
    v = str(value).strip()
    if "," in v or "." in v:
        return sorted({v.replace(".", ","), v.replace(",", ".")})
    return [v]


def rank_of_truth(scores: dict[str, float], truth: str) -> int:
    """1 = the truth has the highest score; ties count against the truth."""
    return 1 + sum(1 for k, s in scores.items() if k != truth and s >= scores[truth])


def quantile(xs: list[float], q: float):
    xs = sorted(xs)
    return None if not xs else xs[min(len(xs) - 1, int(q * (len(xs) - 1) + 0.5))]


class Scorer:
    """Teacher-forced scoring with a full evaluation per string (no reuse of the model's internal cache)."""

    def __init__(self, llm, add_bos: bool):
        self.llm, self.add_bos = llm, add_bos
        self.n_eval, self.t_eval, self.n_tok = 0, 0.0, 0
        self.incremental = False

    def tok(self, text: str) -> list[int]:
        return list(self.llm.tokenize(text.encode("utf-8"), add_bos=self.add_bos, special=True))

    def rows(self, ids: list[int], start: int, extra: int = 0):
        """Log-probability rows predicting ids[start:], plus `extra` rows after the end (1 = the row after the last
        token). Row k predicts position start + k."""
        import numpy as np
        t = time.time()
        self.llm.reset()
        out = None
        if not self.incremental:
            self.llm.eval(ids)
            sc = np.array(self.llm.scores[start - 1:len(ids) - 1 + extra], dtype=np.float64)
            if len(sc) and float(np.abs(sc[0]).sum()) > 0:
                out = sc
            else:
                self.incremental = True          # this build keeps only the last row: evaluate step by step
                self.llm.reset()
        if out is None:
            self.llm.eval(ids[:start])
            got = [np.array(self.llm.scores[self.llm.n_tokens - 1], dtype=np.float64)]
            for tk in ids[start:]:
                self.llm.eval([tk])
                got.append(np.array(self.llm.scores[self.llm.n_tokens - 1], dtype=np.float64))
            out = np.stack(got[:len(ids) - start + extra])
        self.n_eval += 1
        self.t_eval += time.time() - t
        self.n_tok += len(ids)
        return np.stack([log_softmax(r) for r in out])

    def score(self, context: str, cont: str, masks: dict | None = None) -> dict:
        P, T = self.tok(context), self.tok(context + cont)
        j = common_prefix(P, T)
        lp = self.rows(T, j, extra=1)
        per = [float(lp[k, T[j + k]]) for k in range(len(T) - j)]
        d = {"sum": sum(per), "n_tokens": len(per), "merged": j < len(P), "j": j}
        if masks is not None:
            import numpy as np
            d["p_digit_next"] = float(np.exp(lp[len(T) - j][masks["digit"]]).sum())
            if j == len(P):
                p0 = float(np.exp(lp[0][masks["num"]]).sum())
                blank = masks.get("blank")
                if blank is not None and len(T) - j > 1 and blank[T[j]]:   # the space before the number is its own token
                    p0 += float(np.exp(lp[0, T[j]])) * float(np.exp(lp[1][masks["digit"]]).sum())
                d["p_num_first"] = p0
        return d


def piece_table(llm) -> list[bytes]:
    """Bytes of every token with special tokens rendered. LlamaModel.token_to_piece of 0.3.37 returns its whole 32-byte
    buffer (NUL padded; all NUL for a longer piece), so the C function is called and exactly n bytes are kept."""
    import ctypes
    import llama_cpp
    vocab, size = llm._model.vocab, 64
    buf = ctypes.create_string_buffer(size)
    out = []
    for i in range(llm.n_vocab()):
        n = llama_cpp.llama_token_to_piece(vocab, i, buf, size, 0, True)
        if n < 0:                                    # buffer too small: -n is the size needed
            size = -n
            buf = ctypes.create_string_buffer(size)
            n = llama_cpp.llama_token_to_piece(vocab, i, buf, size, 0, True)
        out.append(buf.raw[:max(n, 0)])
    return out


def byte_index(pieces: list[bytes], is_byte: list[bool]) -> dict:
    """{piece bytes: token id}. Empty pieces are left out, and a normal piece wins over the byte-fallback token that
    renders to the same single byte (SentencePiece vocabularies hold both; the tokenizer emits the normal one)."""
    out = {}
    for want in (False, True):
        for i, p in enumerate(pieces):
            if p and is_byte[i] == want:
                out.setdefault(p, i)
    return out


def main(priv_path: str, out_path: str) -> int:
    import numpy as np
    rep = {"ok": False, "stages": {}}
    priv = json.load(open(priv_path, encoding="utf-8"))

    def done(code: int) -> int:
        json.dump(rep, open(out_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        return code

    blob = priv["blob"]
    h = hashlib.sha256()
    with open(blob, "rb") as fh:
        magic = fh.read(4)
        h.update(magic)
        for b in iter(lambda: fh.read(1 << 22), b""):
            h.update(b)
    rep["blob"] = {"gguf_magic": magic == b"GGUF", "sha256_ok": h.hexdigest() == priv["weights"]}
    if not (rep["blob"]["gguf_magic"] and rep["blob"]["sha256_ok"]):
        return done(2)

    import llama_cpp
    from llama_cpp import Llama
    t = time.time()
    llm = Llama(model_path=blob, n_gpu_layers=-1, n_ctx=4096, logits_all=True, seed=0, verbose=True)
    rep["load"] = {"seconds": round(time.time() - t, 1), "version": llama_cpp.__version__,
                   "gpu_offload_supported": bool(llama_cpp.llama_supports_gpu_offload()), "n_vocab": llm.n_vocab(),
                   "n_ctx": llm.n_ctx()}
    try:
        import subprocess
        rep["load"]["gpu_mem"] = subprocess.run(["nvidia-smi", "--query-gpu=index,memory.used", "--format=csv,noheader"],
                                                capture_output=True, text=True, timeout=30).stdout.strip()
    except Exception as e:  # noqa: BLE001
        rep["load"]["gpu_mem"] = str(e)[:100]
    json.dump(rep, open(out_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    smoke = [s for s in priv["smoke"] if s.get("rendered")]
    cal = [c for c in priv["cal"] if c.get("rendered")]
    rep["n_rendered"] = {"smoke": len(smoke), "cal": len(cal)}
    if not smoke:
        rep["stages"]["render"] = "no rendered prompt from Ollama: Part B cannot run"
        return done(3)

    # ---- G1: token count of the rendered prompt against Ollama's prompt_eval_count
    g1 = {}
    for add_bos in (False, True):
        sc = Scorer(llm, add_bos)
        g1[str(add_bos)] = sum(1 for s in smoke if len(sc.tok(s["rendered"])) == s["prompt_eval_count"])
    add_bos = g1["True"] > g1["False"]
    rep["g1"] = {"match_without_bos": g1["False"], "match_with_bos": g1["True"], "n": len(smoke), "add_bos": add_bos,
                 "pass": max(g1.values()) == len(smoke)}
    sc = Scorer(llm, add_bos)

    t = time.time()
    pieces = piece_table(llm)
    is_byte = [bool(llm._model.token_get_attr(i) & llama_cpp.LLAMA_TOKEN_ATTR_BYTE) for i in range(len(pieces))]
    by_bytes = byte_index(pieces, is_byte)
    masks = {"num": np.array([bool(NUM_FIRST.match(p)) for p in pieces]),
             "digit": np.array([bool(DIGIT_FIRST.match(p)) for p in pieces]),
             "blank": np.array([p == b" " for p in pieces])}
    rep["vocab"] = {"seconds": round(time.time() - t, 1), "num_first_pieces": int(masks["num"].sum()),
                    "digit_first_pieces": int(masks["digit"].sum()),
                    "space_digit_pieces": int((masks["num"] & ~masks["digit"]).sum()),
                    "byte_fallback_tokens": int(sum(is_byte))}

    # ---- G2: teacher-force the tokens Ollama generated
    diffs, top_all, top_clear, n_clear, n_pos, by_ids, by_text, skipped = [], 0, 0, 0, 0, 0, 0, 0
    for s in smoke:
        P = sc.tok(s["rendered"])
        gen = [(bytes.fromhex(hx), lp) for hx, lp in s["tokens"] if hx]
        if not gen:
            skipped += 1
            continue
        ec = s.get("eval_count") or 0
        ids = [by_bytes.get(b) for b, _ in gen]
        # an Ollama entry is a streamed chunk: it is one token only when the count agrees with eval_count
        if all(i is not None for i in ids) and len(gen) in (ec, ec - 1):
            F, j, by_ids = P + ids, len(P), by_ids + 1
        else:
            F = sc.tok(s["rendered"] + s["text"])
            j = common_prefix(P, F)
            if len(F) - j != len(gen):
                skipped += 1
                continue
            by_text += 1
        lp = sc.rows(F, j)
        for k, (_b, olp) in enumerate(gen):
            mine = float(lp[k, F[j + k]])
            diffs.append(abs(mine - olp))
            is_top = int(np.argmax(lp[k])) == F[j + k]
            top_all += is_top
            n_pos += 1
            if olp >= math.log(0.6):
                n_clear += 1
                top_clear += is_top
    rep["g2"] = {"answers_by_token_ids": by_ids, "answers_by_text": by_text, "answers_skipped": skipped,
                 "positions": n_pos, "absdiff_median": quantile(diffs, 0.5), "absdiff_p90": quantile(diffs, 0.9),
                 "absdiff_max": max(diffs) if diffs else None,
                 "top1_share": round(top_all / n_pos, 4) if n_pos else None,
                 "top1_share_where_ollama_p_ge_0.6": round(top_clear / n_clear, 4) if n_clear else None,
                 "positions_p_ge_0.6": n_clear, "incremental_eval": sc.incremental}
    json.dump(rep, open(out_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    # ---- stub: which leading whitespace does the model prefer for the answer-line marker?
    stub = priv["stub"]
    rep["stub"] = {}
    for name, lead in (("none", ""), ("space", " ")):
        vals = [sc.score(s["rendered"], lead + stub)["sum"] for s in smoke]
        rep["stub"][name] = {"mean_logprob": sum(vals) / len(vals), "median_logprob": quantile(vals, 0.5)}
    lead = "" if rep["stub"]["none"]["mean_logprob"] >= rep["stub"]["space"]["mean_logprob"] else " "
    rep["stub"]["chosen_lead"] = repr(lead)

    # ---- first step after the stub: llama-cpp-python against Ollama raw mode (top 20)
    d_top, top1_same, n_cmp, missing = [], 0, 0, 0
    for c in cal:
        alts = c.get("ollama_top") or []
        if not alts:
            continue
        P = sc.tok(c["rendered"] + stub)
        lp = sc.rows(P, len(P), extra=1)[0]
        ids = [by_bytes.get(bytes.fromhex(hx)) if hx else None for hx, _ in alts]
        n_cmp += 1
        if ids[0] is not None:
            top1_same += int(np.argmax(lp)) == ids[0]
        for i, (_hx, olp) in zip(ids[:5], alts[:5]):
            if i is None:
                missing += 1
            else:
                d_top.append(abs(float(lp[i]) - olp))
    rep["first_step"] = {"prompts": n_cmp, "top1_same": top1_same, "absdiff_median_top5": quantile(d_top, 0.5),
                         "absdiff_max_top5": max(d_top) if d_top else None, "pieces_not_mapped": missing}

    # ---- CAL: known-number questions
    r_raw, r_term, pnum, merged, n_strings = [], [], [], 0, 0
    for c in cal:
        ctx = c["rendered"] + lead + stub
        s_raw, s_term = {}, {}
        for v in [c["truth"], *c["neighbours"]]:
            a, b = [], []
            for fm in forms(v):
                d = sc.score(ctx, " " + fm, masks)
                n_strings += 1
                merged += d["merged"]
                a.append(d["sum"])
                b.append(d["sum"] + math.log(max(1e-12, 1.0 - d["p_digit_next"])))
                if "p_num_first" in d and v == c["truth"] and len(a) == 1:
                    pnum.append(d["p_num_first"])
            s_raw[str(v)], s_term[str(v)] = logsumexp(a), logsumexp(b)
        r_raw.append(rank_of_truth(s_raw, str(c["truth"])))
        r_term.append(rank_of_truth(s_term, str(c["truth"])))
    rep["cal"] = {"items": len(cal), "strings": n_strings, "truth_first_unterminated": sum(1 for r in r_raw if r == 1),
                  "truth_first_terminated": sum(1 for r in r_term if r == 1), "merged_strings": merged,
                  "p_num_first_median": quantile(pnum, 0.5), "p_num_first_min": min(pnum) if pnum else None,
                  "rank_counts_terminated": {str(k): r_term.count(k) for k in sorted(set(r_term))}}
    rep["speed"] = {"evaluations": sc.n_eval, "seconds_per_evaluation": round(sc.t_eval / max(1, sc.n_eval), 4),
                    "tokens_per_second": round(sc.n_tok / sc.t_eval, 1) if sc.t_eval else None}
    rep["ok"] = True
    return done(0)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
