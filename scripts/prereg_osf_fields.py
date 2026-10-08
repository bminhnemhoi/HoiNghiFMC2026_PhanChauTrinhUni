#!/usr/bin/env python3
"""HG2.9 helper: split prereg/osf_preregistration.md into one text file per OSF Preregistration field, so the author
pastes each file into its box (logs/osf_upload/fields/). Every text field ends with the sentence the registration
promises: "Full registration: attached PDF, SHA-256 <hash of prereg/osf_preregistration.pdf>".

  PYTHONUTF8=1 .venv/Scripts/python scripts/prereg_osf_fields.py
"""
from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PREREG = ROOT / "prereg" / "osf_preregistration.md"
PDF = ROOT / "prereg" / "osf_preregistration.pdf"
OUT = ROOT / "logs" / "osf_upload" / "fields"

# (file name, OSF page, OSF field, section ids taken from the registration, kind)
FIELDS = [
    ("01_research_questions.txt", "Overview", "Research questions or hypotheses", ["1.1"], "text"),
    ("02_foreknowledge.txt", "Overview", "Foreknowledge of data or evidence", ["1.2"], "choice"),
    ("03_foreknowledge_explanation.txt", "Overview", "Explanation of foreknowledge and managing unintended influences",
     ["1.3"], "text"),
    ("04_study_type.txt", "Research Design", "Study type", ["2.1"], "choice+other"),
    ("05_causal_interpretation.txt", "Research Design", "Intention for causal interpretation", ["2.2"], "choice"),
    ("06_blinding.txt", "Research Design", "Blinding of experimental treatments", ["2.3"], "choice"),
    ("07_additional_blinding.txt", "Research Design", "Additional blinding during research or analysis", ["2.4"], "text"),
    ("08_study_design.txt", "Research Design", "Study design", ["2.5"], "text"),
    ("09_randomization.txt", "Research Design", "Randomization", ["2.6"], "text"),
    ("10_data_collection.txt", "Sampling", "Data collection procedures", ["3.1"], "text"),
    ("11_sample_size.txt", "Sampling", "Sample size", ["3.2"], "text"),
    ("12_sample_size_rationale.txt", "Sampling", "Sample size rationale", ["3.3"], "text"),
    ("13_starting_stopping.txt", "Sampling", "Starting and stopping rules", ["3.4"], "text"),
    ("14_manipulated_variables.txt", "Variables", "Manipulated variables", ["4.1"], "text"),
    ("15_measured_variables.txt", "Variables", "Measured variables", ["4.2"], "text"),
    ("16_indices.txt", "Variables", "Indices", ["4.3"], "text"),
    ("17_statistical_models.txt", "Analysis Plan", "Statistical models", ["5.0", "5.1"], "text"),
    ("18_transformations.txt", "Analysis Plan", "Transformations", ["5.2"], "text"),
    ("19_inference_criteria.txt", "Analysis Plan", "Inference criteria", ["5.3"], "text"),
    ("20_inclusion_exclusion.txt", "Analysis Plan", "Data inclusion and exclusion", ["5.4"], "text"),
    ("21_missing_data.txt", "Analysis Plan", "Missing data", ["5.5"], "text"),
    ("22_other_planned_analysis.txt", "Analysis Plan", "Other planned analysis", ["5.6"], "text"),
    ("23_other_context.txt", "Other", "Context and additional information", ["6"], "text"),
]


def sections(text: str) -> dict[str, str]:
    """'1.1' -> body under '### 1.1 …' (to the next ### or ##); '6' -> whole '## 6.' chapter; '0' -> '## 0.'."""
    out: dict[str, str] = {}
    lines = text.splitlines()
    heads = [(i, m.group(1), m.group(2)) for i, l in enumerate(lines)
             for m in [re.match(r"^(#{2,3}) (\d+(?:\.\d+)?)[ .]", l)] if m]
    for k, (i, level, sid) in enumerate(heads):
        end = len(lines)
        for j, lvl2, _ in heads[k + 1:]:
            if len(lvl2) <= len(level):
                end = j
                break
        out[sid] = "\n".join(lines[i + 1:end]).strip()
    return out


def main() -> int:
    if not PDF.exists():
        print("chưa có PDF: chạy scripts/prereg_snapshot.py --pdf")
        return 1
    sha = hashlib.sha256(PDF.read_bytes()).hexdigest()
    tail = f"\n\nFull registration: attached PDF, SHA-256 {sha}"
    sec = sections(PREREG.read_text(encoding="utf-8"))
    OUT.mkdir(parents=True, exist_ok=True)
    meta = sec["0"]
    title = re.search(r"\*\*Title\.\*\* (.+)", meta).group(1).strip()
    desc = meta.split("**Description.**", 1)[1].strip() if "**Description.**" in meta else ""
    desc = re.split(r"\n\*\*[A-Z][a-z]+\.\*\*", desc)[0].strip()
    (OUT / "00_title.txt").write_text(title + "\n", encoding="utf-8")
    (OUT / "00_description.txt").write_text(desc + tail + "\n", encoding="utf-8")
    index = ["# Dán vào OSF theo thứ tự (mẫu OSF Preregistration)", "",
             f"Mã SHA-256 của PDF đính kèm: {sha}", "",
             "| Tệp | Trang OSF | Ô | Cách điền |", "|---|---|---|---|",
             "| 00_title.txt | Metadata | Title | dán |", "| 00_description.txt | Metadata | Description | dán |"]
    for name, page, field, ids, kind in FIELDS:
        body = "\n\n".join(sec[i] for i in ids if i in sec)
        if not body:
            print("THIẾU mục", ids)
            return 1
        (OUT / name).write_text(body + tail + "\n", encoding="utf-8")
        how = {"text": "dán toàn bộ", "choice": "CHỌN đúng phương án ghi ở dòng 'Selected' đầu tệp (ô lựa chọn)",
               "choice+other": "tích các ô ghi ở 'Selected', dán đoạn 'Other' vào ô Other"}[kind]
        index.append(f"| {name} | {page} | {field} | {how} |")
    (OUT / "00_INDEX.md").write_text("\n".join(index) + "\n", encoding="utf-8")
    print(f"{len(FIELDS) + 2} tệp -> {OUT}; PDF sha256 {sha[:16]}…")
    return 0


if __name__ == "__main__":
    sys.exit(main())
