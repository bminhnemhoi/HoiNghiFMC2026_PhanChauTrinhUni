"""T3.11: clinician labels. No clinician is available (HG3.9, 25/10/2026; DR12), so the table is empty with a note and
clin.available = 0; the paper states the limitation and never describes the AI checks as clinical review.

  $PY -m vnsoc.analysis.clinician_review
"""
from __future__ import annotations

import csv
import sys

from vnsoc.numbers import put
from vnsoc.paths import paths

COLS = ("atom_id", "clinician_confirmed", "moh_lags_evidence", "clinical_harm", "note")


def main(argv=None) -> int:
    P = paths()
    tab = P.root / "results" / "tables" / "clinician_review.csv"
    tab.parent.mkdir(parents=True, exist_ok=True)
    with tab.open("w", encoding="utf-8", newline="") as h:
        w = csv.writer(h)
        w.writerow(COLS)
        w.writerow(["", "", "", "", "Không có bác sĩ (HG3.9, DR12): bảng rỗng; kiểm mẩu xung đột do AI (A/B/trọng tài)"])
    put("clin.available", 0, "0", "không có bác sĩ (HG3.9 25/10/2026; DR12)")
    print(f"clin.available = 0 -> {tab.relative_to(P.root)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
