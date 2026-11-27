"""Table 3 of the journal manuscript (models), built before the runs from configs/models.yaml (groups local_main,
local_engine.pins and api_claude) and the request plans (data/runs/main/requests/plan.json,
data/runs/claude/requests/plan.json: request sets, not answers). NO model output is read.

Columns: model, role (confirmatory: open models of the main request set; exploratory: the commercial arm), serving and
version pin (Ollama tag and the first 12 hexadecimal characters of the manifest and weight SHA-256; full values in
Multimedia Appendix 4, Table A4.4), quantization, license, training-data cutoff used for the knowable-value rule and its
basis, and the conditions in the request plan. The number of confirmatory models is checked against frozen.n_models.

  PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe scripts/analysis/table3_models.py
      -> results/tables/table3_models.{csv,md} (inserted at the marker <!-- table: results/tables/table3_models.md -->)
"""
from __future__ import annotations

import csv
import json
import sys
from datetime import date
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results" / "tables"
PLANS = {"Confirmatory": ROOT / "data" / "runs" / "main" / "requests" / "plan.json",
         "Exploratory": ROOT / "data" / "runs" / "claude" / "requests" / "plan.json"}
BASIS = {"stated": "stated by the developer", "release_upper_bound": "weights release date; upper bound"}
COND_ORDER = ("A0", "A1", "A2", "A3", "A4", "A5", "A6")


def month_text(s: str) -> str:
    """'2026-06-01' (a stated month stored as its first day) or '2023-12' -> 'June 2026' / 'December 2023';
    a full release date -> '29 April 2025'."""
    parts = [int(x) for x in str(s).split("-")]
    d = date(parts[0], parts[1], parts[2] if len(parts) > 2 else 1)
    return d.strftime("%B %Y") if len(parts) == 2 else f"{d.day} {d.strftime('%B %Y')}"


def cutoff_text(m: dict) -> str:
    basis = m.get("cutoff_basis", "")
    used = str(m.get("cutoff_used", ""))
    shown = month_text(used[:7]) if basis == "stated" else month_text(used)
    return f"{shown} ({BASIS.get(basis, basis or 'not recorded')})"


def conditions_text(keys: list[str], model: str) -> str:
    cells = [k.split("|") for k in keys if k.split("|")[0] == model]
    short = sorted({c for _, c, _, kind in cells if kind == "short"}, key=COND_ORDER.index)
    parts = [f"{short[0]}–{short[-1]}" if short == list(COND_ORDER[COND_ORDER.index(short[0]):
                                                                   COND_ORDER.index(short[-1]) + 1]) and len(short) > 1
             else ", ".join(short)]
    parts.append("A2 samples" if any(kind == "short_sampled" for *_, kind in cells) else "no A2 samples")
    mcq = sorted({c for _, c, _, kind in cells if kind == "mcq"}, key=COND_ORDER.index)
    if mcq:
        parts.append(", ".join(mcq) + " multiple choice")
    langs = sorted({lang for _, _, lang, _ in cells})
    parts.append("Vietnamese and English" if langs == ["en", "vi"] else ", ".join(langs))
    return "; ".join(parts)


def api_name(model_id: str) -> str:
    """'claude-sonnet-5-5' -> 'Claude Sonnet 5.5'."""
    vendor, family, *ver = model_id.split("-")
    return f"{vendor.title()} {family.title()} {'.'.join(ver)}".strip()


def build(root: Path = ROOT) -> list[dict]:
    cfg = yaml.safe_load((root / "configs" / "models.yaml").read_text(encoding="utf-8"))
    pins = cfg["local_engine"]["pins"]
    local = {m["key"]: m for m in cfg["local_main"]}
    api = {m["key"]: m for m in cfg["api_claude"]}
    rows = []
    for role, plan_path in PLANS.items():
        keys = list(json.loads((root / plan_path.relative_to(ROOT)).read_text(encoding="utf-8")))
        for model in sorted({k.split("|")[0] for k in keys}):
            if model in local:
                m, p = local[model], pins[model]
                pin = f"Ollama; tag {p['tag']}; manifest {p['manifest'][:12]}; weights {p['weights'][:12]}"
                if p.get("manifest_alt"):
                    pin += "; cloud rebuild: manifest " + ", ".join(x[:12] for x in p["manifest_alt"]) + \
                           " (same weights and template)"
                rows.append({"key": model, "model": m["name"], "role": role, "serving_and_pin": pin,
                             "quantization": m["quantization"], "license": m["license"],
                             "cutoff_used": cutoff_text(m), "conditions": conditions_text(keys, model)})
            elif model in api:
                m = api[model]
                serving = ("Anthropic Message Batches API" if m.get("batch_discount") else "Anthropic Messages API") + \
                          f"; model {m['model']}"
                rows.append({"key": model, "model": api_name(m["model"]), "role": role, "serving_and_pin": serving, "quantization": "Not applicable",
                             "license": "Proprietary (commercial API)", "cutoff_used": cutoff_text(m),
                             "conditions": conditions_text(keys, model)})
            else:
                raise SystemExit(f"Table 3: model {model} of {plan_path.name} not in configs/models.yaml")
    return rows


def check(rows: list[dict], root: Path = ROOT) -> None:
    reg = json.loads((root / "results" / "numbers.json").read_text(encoding="utf-8"))
    n_conf = sum(r["role"] == "Confirmatory" for r in rows)
    if reg.get("frozen.n_models", {}).get("value") != n_conf:
        raise SystemExit(f"Table 3: {n_conf} confirmatory models != frozen.n_models {reg.get('frozen.n_models')}")


def markdown(rows: list[dict]) -> str:
    head = ["Model", "Role", "Serving and version pin", "Quantization", "License", "Training-data cutoff used (basis)",
            "Conditions in the request plan"]
    out = ["| " + " | ".join(head) + " |", "| " + " | ".join("---" for _ in head) + " |"]
    for r in rows:
        out.append(f"| {r['model']} | {r['role']} | {r['serving_and_pin']} | {r['quantization']} | {r['license']} | "
                   f"{r['cutoff_used']} | {r['conditions']} |")
    out += ["", "Digests are the first 12 hexadecimal characters of the SHA-256 of the Ollama manifest and of the weight "
            "layer; the full values and the versions recorded at run time are in Multimedia Appendix 4 (Table A4.4). The "
            "cutoff used enters the knowable-value rule (Multimedia Appendix 6); a release date is an upper bound on the "
            "training-data cutoff. GGUF: file format for quantized weights."]
    return "\n".join(out) + "\n"


def main() -> int:
    rows = build()
    check(rows)
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "table3_models.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    (OUT / "table3_models.md").write_text(markdown(rows), encoding="utf-8")
    print(f"Table 3: {len(rows)} models -> results/tables/table3_models.{{csv,md}}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
