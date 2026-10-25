from vnsoc.analysis.grader_validation_main import summarise


def test_summarise_accuracy_strata_confusion_and_label6():
    graded = [{"row": f"r{i}", "atom_id": f"A-{i // 2}", "language": "vi" if i % 2 else "en", "label": lab,
               "needs_llm": False} for i, lab in enumerate([2, 2, 5, 6, 4, 4])]
    ref = {f"r{i}": {"label": lab} for i, lab in enumerate([2, 2, 5, 5, 4, 6])}
    s = summarise(graded, ref, {"A-0": "conflict", "A-1": "drift", "A-2": "other"})
    assert s["all"]["n"] == 6 and s["all"]["k"] == 4 and s["stratum_conflict"]["acc"] == 1.0
    assert s["confusion"]["5->6"] == 1 and s["label6"]["precision"] == 0.0 and s["label6"]["recall"] == 0.0
    assert 0 < s["all"]["lo"] < s["all"]["acc"] < s["all"]["hi"] <= 1
