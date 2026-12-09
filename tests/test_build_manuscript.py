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


def test_parse_venue_forms():
    pv = bm.parse_venue
    j = pv("European Radiology 36(10):7444-7453")
    assert (j["container"], j["volume"], j["issue"], j["page"], j["journal_like"]) == \
        ("European Radiology", "36", "10", "7444-7453", True)
    assert pv("Journal of Statistical Software 67(1)")["issue"] == "1" and \
        pv("Journal of Statistical Software 67(1)").get("page") is None
    assert pv("JMIR Formative Research 10:e95867-e95867")["page"] == "e95867"
    assert pv("Diabetes Care 48(Supplement_1):S207-S238")["page"] == "S207-S238"
    assert pv("Journal of the Royal Statistical Society Series B: Statistical Methodology 69(3):369-390")["container"] \
        == "Journal of the Royal Statistical Society Series B: Statistical Methodology"
    g = pv("Journal of Medical Systems 50(1):172 (Comment); PMID 43130811; PMC13833999")
    assert (g["container"], g["volume"], g["issue"], g["page"], g["pmid"], g["pmcid"], g["notes"]) == \
        ("Journal of Medical Systems", "50", "1", "172", "43130811", "PMC13833999", ["Comment"])
    a = pv("Journal of Yeungnam Medical Science 43:80 (Epub 30 November 2026); PMID 43107807")
    assert (a["container"], a["volume"], a["page"], a["epub"]) == ("Journal of Yeungnam Medical Science", "43", "80",
                                                                  [2026, 11, 30])
    t = pv("Academic Radiology (online ahead of print, 20 November 2026); PMID 43064601")
    assert (t["container"], t["journal_like"], t["epub"]) == ("Academic Radiology", False, [2026, 11, 20])
    k = pv("Survey Methodology 24(2):193-201 (Statistics Canada catalogue no. 12-001-X19980024356)")
    assert (k["container"], k["volume"], k["issue"], k["page"]) == ("Survey Methodology", "24", "2", "193-201")
    assert pv("BMJ Health &amp; Care Informatics 33(1):e102207")["container"] == "BMJ Health & Care Informatics"
    c = pv("Findings of the Association for Computational Linguistics: ACL 2026:37053-37081")
    assert (c["conference"], c["container"], c["page"]) == \
        (True, "Findings of the Association for Computational Linguistics: ACL 2026", "37053-37081")
    p = pv("Proceedings of the 62nd Annual Meeting of the Association for Computational Linguistics "
           "(Volume 4: Student Research Workshop):356-364")
    assert p["conference"] and p["page"] == "356-364" and p["container"].endswith("Student Research Workshop)")
    assert not pv("Proceedings of the National Academy of Sciences 121(3):e1")["conference"]
    w = pv("Hugging Face model card, Viet-Mistral/Vistral-7B-Chat (accessed 27 September 2026)")
    assert (w["container"], w["accessed"], w["journal_like"]) == \
        ("Hugging Face model card, Viet-Mistral/Vistral-7B-Chat", [2026, 9, 27], False)
    assert pv("Qwen blog (29 April 2025)")["date"] == [2025, 4, 29]


def test_published_version_wins_over_arxiv_and_conference_type():
    j = bm.csl_item({"key": "d", "title": "T", "authors": "Dunn R, Wasserman L, Ramdas A", "year": 2023,
                     "venue": "Journal of the American Statistical Association 118(544):2491-2502",
                     "doi": "10.1080/01621459.2022.2060112", "arxiv": "1809.07441", "journal_abbrev": "J Am Stat Assoc"})
    assert (j["type"], j["volume"], j["issue"], j["page"], j["container-title-short"]) == \
        ("article-journal", "118", "544", "2491-2502", "J Am Stat Assoc") and "number" not in j
    c = bm.csl_item({"key": "f", "title": "T", "authors": "Feng S", "year": 2024, "arxiv": "2406.15948",
                     "venue": "Proceedings of the 2024 Conference on Empirical Methods in Natural Language "
                              "Processing:4125-4150", "doi": "10.18653/v1/2024.emnlp-main.239"})
    assert (c["type"], c["page"]) == ("paper-conference", "4125-4150")
    assert c["container-title"] == "Proceedings of the 2024 Conference on Empirical Methods in Natural Language Processing"
    m = bm.csl_item({"key": "m", "title": "T", "authors": "Nahid KH", "year": 2026, "doi": "10.64898/x",
                     "venue": "medRxiv preprint (chưa bình duyệt)"})
    assert (m["type"], m["publisher"]) == ("article", "medRxiv")
    y = bm.csl_item({"key": "y", "title": "T", "authors": "Yu Y", "year": 2026, "doi": "10.20944/x",
                     "venue": "Preprints.org (bản thảo chưa bình duyệt)"})
    assert (y["type"], y["publisher"]) == ("article", "Preprints.org")


def test_no_doi_journal_articles_and_webpage_access_dates():
    h = bm.csl_item({"key": "h", "title": "T", "authors": "Holm S", "year": 1979,
                     "venue": "Scandinavian Journal of Statistics 6(2):65-70", "url": "https://www.jstor.org/stable/1"})
    assert (h["type"], h["container-title"], h["volume"], h["issue"], h["page"]) == \
        ("article-journal", "Scandinavian Journal of Statistics", "6", "2", "65-70") and "URL" not in h
    w = bm.csl_item({"key": "w", "title": "Card", "authors": "Qwen Team", "year": 2025, "accessed": "2026-09-27",
                     "venue": "Qwen blog (29 April 2025)", "url": "https://example.org"})
    assert (w["type"], w["container-title"], w["accessed"], w["issued"]) == \
        ("webpage", "Qwen blog", {"date-parts": [[2026, 9, 27]]}, {"date-parts": [[2025, 4, 29]]})
    n = bm.csl_item({"key": "n", "title": "Slides", "authors": "AASLD", "year": 2025, "accessed": "[access date needed]",
                     "venue": "AASLD educational slide set", "url": "https://example.org"})
    assert "accessed" not in n and n["container-title"].endswith("[access date needed]")


def test_ama_author_truncation():
    six = "A A, B B, C C, D D, E E, F F"
    assert len(bm.ama_authors(six)) == 6
    seven = bm.ama_authors(six + ", G G")
    assert [x.get("family") or x.get("literal") for x in seven] == ["A", "B", "C", "et al"]
    assert bm.ama_authors("A A, B B, C C, et al.")[-1] == {"literal": "et al"}


def test_moh_decision_is_a_webpage_with_verbatim_venue():
    mod = bm
    r = {"key": "moh2026hbv", "title": "T [English]", "authors": "Ministry of Health of Vietnam", "year": 2026,
         "venue": "Decision 1740/QĐ-BYT, issued 16 June 2026", "url": "https://kcb.vn/x.pdf", "accessed": "2026-09-26",
         "kind": "moh_decision"}
    it = mod.csl_item(r)
    assert it["type"] == "webpage" and it["container-title"] == r["venue"] and "volume" not in it
    assert it["URL"] == r["url"] and it["accessed"] == {"date-parts": [[2026, 9, 26]]}
    assert mod.csl_item({**r, "accessed": None})["container-title"].endswith("[access date needed]")
