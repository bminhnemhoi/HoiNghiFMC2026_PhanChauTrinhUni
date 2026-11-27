"""scripts/build_manuscript.py: references.yaml entries -> CSL-JSON for pandoc citeproc (JMIR style)."""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("build_manuscript", ROOT / "scripts" / "build_manuscript.py")
bm = importlib.util.module_from_spec(spec)          # type: ignore[arg-type]
spec.loader.exec_module(bm)                         # type: ignore[union-attr]


def test_authors_keep_initials_and_et_al():
    a = bm.authors("Bui MT, Le HM, Luong TKH, et al.")
    assert a[0] == {"family": "Bui", "given": "M T"} and a[-1] == {"literal": "et al"}
    assert bm.authors("Sea AI Lab (Sailor2 Team)") == [{"literal": "Sea AI Lab (Sailor2 Team)"}]


def test_csl_types():
    j = bm.csl_item({"key": "k", "title": "T", "authors": "Feng J", "year": 2026,
                     "venue": "European Radiology 36(10):7444-7453", "doi": "10.1/x"})
    assert (j["type"], j["container-title"], j["volume"], j["issue"], j["page"]) == \
        ("article-journal", "European Radiology", "36", "10", "7444-7453")
    p = bm.csl_item({"key": "p", "title": "T", "authors": "Feng J", "year": 2026, "venue": "arXiv preprint",
                     "arxiv": "2611.18279", "doi": "10.48550/arXiv.2611.18279"})
    assert p["type"] == "article" and p["number"] == "arXiv:2611.18279"
    w = bm.csl_item({"key": "w", "title": "Card", "authors": "Qwen Team", "year": 2025, "venue": "model card",
                     "url": "https://example.org"})
    assert w["type"] == "webpage"
