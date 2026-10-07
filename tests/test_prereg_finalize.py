"""HG2.9 helper: markers are removed only for decisions the author accepted (scripts/prereg_finalize.py)."""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("prereg_finalize", ROOT / "scripts" / "prereg_finalize.py")
pf = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pf)

TEXT = ("A. [pending author confirmation, see review/prereg/response.md D20]\n"
        "B. [pending author confirmation, see review/prereg/response.md D20, D23]\n"
        "C. [pending author confirmation, see review/prereg/response.md D30 — the author approved sampling on 27 "
        "September 2026]\n")


def test_marker_ids_and_status():
    assert pf.marker_ids("D20, D23") == ["D20", "D23"]
    assert pf.marker_ids("D30 — the author approved sampling on 27 September 2026") == ["D30"]
    assert pf.status(TEXT) == {"D20": 2, "D23": 1, "D30": 1}


def test_accept_removes_only_fully_accepted_markers():
    new, n = pf.accept(TEXT, {"D20", "D30"})
    assert n == 2
    assert new.splitlines()[0] == "A." and new.splitlines()[2] == "C."
    assert "D20, D23" in new.splitlines()[1]                       # D23 not accepted: marker kept
    new, n = pf.accept(TEXT, None)
    assert n == 3 and "pending" not in new
