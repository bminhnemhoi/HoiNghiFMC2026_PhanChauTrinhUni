"""Companions of E1 (vnsoc.analysis.e1_companions and scripts/analysis/e1_companions.py; Addendum 7, section 2.2;
plan S2 part B). Written by an AI agent (Claude) on 24 December 2026; no person has checked these tests.

Every answer frame here is synthetic: either planted by hand in this file (so that the estimand is known by
construction) or drawn by tests/addendum7_frames.py on an invented item set. No row of a model answer is read. Gated
commands run in throw-away roots; the real registry and the real prereg/ folder are never written. One test reads the
frozen atoms and the errata file (no answer) to check the counts that the addendum prints."""
import ast
import dataclasses
import hashlib
import itertools
import json
import re
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

import addendum7_frames as a7
from vnsoc import numbers
from vnsoc.analysis import addendum7_gate as gate
from vnsoc.analysis import build_frame as bf
from vnsoc.analysis import confirmatory as cf
from vnsoc.analysis import e1_companions as ec
from vnsoc.analysis import extension as ax
from vnsoc.analysis import results_main as rm

ROOT = Path(__file__).resolve().parents[1]
DRAFT = ROOT / "review" / "method_upgrade_2026-12-23" / "addendum7_draft_stored.md"
NAME = "e1_companions"
MODULE, DRIVER, _ = (ROOT / f for f in gate.module_files(NAME))
B, SEED = 400, 7                       # resamples and seed of the function-level tests
frozen_data = pytest.mark.skipif(not a7.have_frozen(), reason="cần dữ liệu đóng băng")
C1, C2, C3 = ec.COMPANIONS


# ------------------------------------------------------------------ the invented item set and planted outcomes
@pytest.fixture(scope="module")
def small():
    return a7.small_frozen()           # 60 items, 40 families, 22 guidelines; ids S-000 ...


@pytest.fixture(scope="module")
def groups(small):
    """Which invented items leave, stay or lie outside the H1 set in the synthetic errata file."""
    k = small.meta.loc[sorted(a7.item_ids(small, "h1")), "k_foreign"]
    one, multi = k.index[k.eq(1)].tolist(), k.index[k.gt(1)].tolist()
    assert len(one) >= 20 and len(multi) >= 8
    return SimpleNamespace(leaving=one[:5] + multi[:3], staying=one[5:7] + multi[3:4],
                           outside=next(a for a in small.atoms if a.startswith("S-E-")), one=one, multi=multi)


@pytest.fixture(scope="module")
def errata(groups):
    """Rows of a synthetic errata file: results_main.errata_sets reads atom_id and status_if_corrected."""
    rows = [{"atom_id": a, "status_if_corrected": "concordant"} for a in groups.leaving]
    rows += [{"atom_id": a, "status_if_corrected": "conflict"} for a in groups.staying]
    rows.append({"atom_id": groups.leaving[0], "status_if_corrected": "conflict"})    # two findings: it still leaves
    rows.append({"atom_id": groups.outside, "status_if_corrected": "no_counterpart"})  # not an item of the H1 set
    return rows


@pytest.fixture(scope="module")
def sets(small, errata):
    return ec.companion_sets(small, errata)


@pytest.fixture(scope="module")
def design():
    return ax.design(ROOT)             # configs/extension.yaml: nine core models of five developers


def planted(sets, core, f, dec, graded=None, extra=True) -> pd.DataFrame:
    """An outcomes table with a known outcome. f, dec, graded: arrays (models, items) in the order of `core` and of
    the sets file; the Vietnamese A1 answer of model j to item i has foreign_s = f[j, i] and
    decoy_ks = k_i * dec[j, i]. Rows that E1 does not use carry an outcome of +1: answers without a label
    (graded False), English A1 answers, A0 answers and the answers of a model outside `core`."""
    k = sets["k_foreign"].to_numpy(float)
    graded = np.ones(f.shape, bool) if graded is None else graded
    parts = []
    for j, m in enumerate(core):
        a1 = pd.DataFrame({"model": m, "atom_id": sets["atom_id"].to_numpy(), "condition": "A1", "language": "vi",
                           "conflict_family": sets["conflict_family"].to_numpy(), "graded": graded[j],
                           "foreign_s": np.where(graded[j], f[j], 1.0).astype(float),
                           "decoy_ks": np.where(graded[j], k * dec[j], 0.0).astype(float)})
        parts.append(a1)
        if extra:
            junk = a1.assign(graded=True, foreign_s=1.0, decoy_ks=0.0)
            parts += [junk.assign(language="en"), junk.assign(condition="A0")]
            if j == 0:
                parts.append(junk.assign(model="medgemma_4b"))
    return pd.concat(parts, ignore_index=True).sample(frac=1.0, random_state=11).reset_index(drop=True)


def pattern(sets, core):
    """Outcomes that differ by model (so that the developer-balanced mean is not the mean over models or answers),
    by item, and a few answers without a label."""
    j, i = np.meshgrid(np.arange(len(core)), np.arange(len(sets)), indexing="ij")
    f = ((i + j) % (j + 2) == 0).astype(float)
    dec = (((i * 7 + j) % 11 == 0) & (f == 0)).astype(float)
    graded = (i * 5 + j * 3) % 17 != 0
    return f, dec, graded


def balanced_mean(y, keep, core, developer) -> float:
    """The estimand, written out: the mean over developers of the mean over the developer's models of the model's
    mean over its answers. keep: (models, items), the graded answers of the item set."""
    per = {m: float(y[j][keep[j]].mean()) for j, m in enumerate(core)}
    devs = sorted({developer[m] for m in core})
    return float(np.mean([np.mean([per[m] for m in core if developer[m] == v]) for v in devs]))


def interval(y, keep, core, developer, cluster, n_boot=B, seed=SEED, primary="conservative") -> dict:
    """The registered interval computed here from per-cluster sums, without extension.balanced."""
    devs = sorted({developer[m] for m in core})
    rows = []
    for j, m in enumerate(core):
        w = 1.0 / (len(devs) * sum(developer[x] == developer[m] for x in core)) / keep[j].sum()
        rows += [(cluster[i], w, w * y[j, i]) for i in np.flatnonzero(keep[j])]
    M = pd.DataFrame(rows, columns=["c", "n", "z"]).groupby("c")[["n", "z"]].sum().to_numpy(float)
    return cf.cluster_interval(M, lambda S: S[..., 1] / S[..., 0], null=0.0, n_boot=n_boot, seed=seed, primary=primary)


def in_set(sets, companion) -> np.ndarray:
    return sets["atom_id"].isin(ec.set_ids(sets, companion)).to_numpy()


def by_name(res) -> dict:
    return {r["name"]: r for r in res["rows"]}


def draft() -> str:
    return re.sub(r"\s*\n\s*", " ", DRAFT.read_text(encoding="utf-8"))


def section(text: str, start: str, end: str) -> str:
    return text[text.index(start):text.index(end)]


# ------------------------------------------------------------------ fixed text, names, constants
FIXED = [ec.LABEL, *ec.VERBS, ec.CLAUSE_FORM, *ec.CLAUSE_EXAMPLES, ec.NOT_SUPPORTED, ec.QUALIFY, ec.UNADJUSTED,
         ec.SIZE_LABEL, ec.INTERVAL_RULE, ec.PLACE, ec.CHECK_NOTE, *(c.row for c in ec.COMPANIONS),
         ec.ESTIMANDS.format(**ec.ADDENDUM_COUNTS), ec.ERRATA_RULE.format(**ec.ADDENDUM_COUNTS),
         ec.HANDICAP.format(**ec.ADDENDUM_COUNTS), ec.SAME_ITEMS.format(**ec.ADDENDUM_COUNTS)]


@pytest.mark.parametrize("text", FIXED)
def test_fixed_text_is_in_the_addendum_draft(text):
    assert "\n" not in text and text in draft()


def test_fixed_text_stands_in_the_section_that_fixes_it():
    d = draft()
    s20 = section(d, "### 2.0 Rules for all rows of this section", "### 2.1 ")
    s22 = section(d, "### 2.2 Companions of E1", "### 2.3 ")
    s24 = section(d, "### 2.4 No analysis of this addendum can rescue E1", "## 3. ")
    for text in (ec.LABEL, *ec.VERBS, ec.UNADJUSTED, ec.SIZE_LABEL):
        assert text in s20
    for text in (ec.CLAUSE_FORM, *ec.CLAUSE_EXAMPLES, ec.NOT_SUPPORTED, ec.QUALIFY, ec.INTERVAL_RULE, ec.PLACE,
                 ec.CHECK_NOTE, ec.ESTIMANDS.format(**ec.ADDENDUM_COUNTS), ec.ERRATA_RULE.format(**ec.ADDENDUM_COUNTS),
                 ec.HANDICAP.format(**ec.ADDENDUM_COUNTS)):
        assert text in s22
    assert ec.NOT_SUPPORTED in s24 and "no companion clause is added" in s24
    # the names that the section gives to files, keys and functions
    for name in (f"`{ec.SETS}`", f"`{ec.ERRATA}`", f"`{ec.E1_KEY}`", f"`{ec.B10_KEY}`", f"`{ec.PREFIX}.*`",
                 "`results_main.errata_sets`", "`e1_companions.py`", 'confirmatory.h1_delta(cluster_by="guideline")',
                 "to 0.001"):
        assert name in s22
    assert ("| `e1_companions.py sets` (item sets of the three companions; writes "
            f"`{ec.SETS}`) | frozen atoms, errata file | yes |") in d
    assert "`e1_companions.py extension` (it starts with the check against `h1.b10_delta` on the main frame)" in d


def test_constants_are_those_of_the_registered_code(design):
    assert ec.PRIMARY == cf.PRIMARY_RULE == "conservative"
    assert (cf.N_BOOT, cf.BOOT_SEED) == (10_000, 20261001)
    assert ec.B10_TOL == 0.001
    assert ec.SETS in gate.listed_files() and ec.OUT.startswith("results/extension/")
    assert len(design["core"]) == 9 and "nine" in ec.SIZE_LABEL
    assert [c.number for c in ec.COMPANIONS] == [1, 2, 3]
    assert [c.phrase for c in ec.COMPANIONS] == list(ec.PHRASES)
    assert [c.clusters for c in ec.COMPANIONS] == ["guideline", "family", "family"]
    assert set(ec.RULES) == {"conservative", "t_small", "t_degenerate"} and ec.RULES["conservative"] == "conservative"
    main_cols = {c["name"] for c in a7.fixture("main_frame")["columns"]}
    out_cols = {c["name"] for c in a7.fixture("extension")["outcomes"]["columns"]}
    assert set(ec.MAIN_COLUMNS) <= main_cols and set(ec.OUTCOME_COLUMNS) <= out_cols
    assert set(ec.REGISTERED) <= set(yaml_registered())


def yaml_registered() -> dict:
    import yaml

    return yaml.safe_load((ROOT / "configs" / "registered_inputs.yaml").read_text(encoding="utf-8"))["analysis"]


def test_clause_joins_the_names_in_the_fixed_order():
    a, b, c = ec.PHRASES
    assert (a, b, c) == ("guideline clusters", "one foreign value per item", "the errata applied")
    end = ", the interval included zero."
    want = {(a,): f"With {a}{end}", (b,): f"With {b}{end}", (c,): f"With {c}{end}",
            (a, b): f"With {a} and with {b}{end}", (a, c): f"With {a} and with {c}{end}",
            (b, c): f"With {b} and with {c}{end}", (a, b, c): f"With {a}, with {b} and with {c}{end}"}
    for names, text in want.items():
        for order in itertools.permutations(names):              # the order of the input does not matter
            assert ec.clause_text(order) == text
    assert want[(a, c)] == ec.CLAUSE_EXAMPLES[0] and want[(a, b, c)] == ec.CLAUSE_EXAMPLES[1]
    assert ec.clause_text([]) == ""
    with pytest.raises(ValueError):
        ec.clause_text(["family clusters"])


def test_clause_follows_the_registered_verdict_and_the_lower_limits():
    for flags in itertools.product([True, False], repeat=3):
        rows = [{"name": c.name, "lower_above_zero": up} for c, up in zip(ec.COMPANIONS, flags, strict=True)]
        names = [c.phrase for c, up in zip(ec.COMPANIONS, flags, strict=True) if not up]
        assert ec.companion_clause(rows, True) == (ec.clause_text(names), names)
        assert ec.companion_clause(rows, False) == ("", [])        # E1 not supported: never a clause
    assert ec.companion_clause([{"name": c.name, "lower_above_zero": True} for c in ec.COMPANIONS], True) == ("", [])


def test_reading_uses_the_fixed_verbs():
    assert ec.reading(0.01, 0.2) == "was above zero"
    assert ec.reading(-0.2, -0.01) == "was below zero"
    assert ec.reading(-0.1, 0.1) == ec.reading(0.0, 0.1) == ec.reading(-0.1, 0.0) == "was not distinguishable from zero"


# ------------------------------------------------------------------ item sets
def test_sets_of_the_invented_items(small, groups, errata, sets):
    meta = small.meta
    assert list(sets.columns) == list(ec.SET_COLUMNS) and len(sets) == 60
    assert sets["atom_id"].tolist() == sorted(a7.item_ids(small, "h1"))
    s = sets.set_index("atom_id")
    assert s["guideline"].to_dict() == {a: small.atoms[a]["guideline"] for a in s.index}
    assert s["conflict_family"].to_dict() == {a: small.atoms[a]["conflict_family"] for a in s.index}
    assert s["k_foreign"].to_dict() == meta.loc[s.index, "k_foreign"].astype(int).to_dict()
    # errata: an item leaves when ANY finding gives another status than 'conflict'; an atom outside H1 is no item
    assert set(s.index[s["errata"].eq("leaving")]) == set(groups.leaving)
    assert set(s.index[s["errata"].eq("staying")]) == set(groups.staying)
    assert groups.outside not in s.index
    assert rm.errata_sets(errata)["leaving"] == sorted([*groups.leaving, groups.outside])
    # the three sets
    assert ec.set_ids(sets, C1) == set(s.index)
    assert ec.set_ids(sets, C2) == set(groups.one) == set(meta.index[meta["in_h1"] & meta["k_foreign"].eq(1)])
    assert ec.set_ids(sets, C3) == set(s.index) - set(groups.leaving)
    assert set(groups.staying) <= ec.set_ids(sets, C3)             # the staying items are kept
    # flagged foreign values: in the invented set the nearest foreign value of an item is an MoH value elsewhere
    # exactly when the atom 'S-E-<number>' exists
    want = {a: int(f"S-E-{a[2:]}" in small.atoms) for a in s.index}
    assert s["n_foreign_flagged"].to_dict() == want and 0 < sum(want.values()) < 60
    got = ec.counts(sets)
    assert got == {"n_h1": 60, "n_guidelines": 22, "n_one_value": len(groups.one), "n_errata": 52, "n_leaving": 8,
                   "n_staying": 3, "n_only_flagged": sum(want[a] for a in groups.one), "n_families": 40,
                   "n_families_one_value": s.loc[groups.one, "conflict_family"].nunique(),
                   "n_families_errata": s.loc[sorted(ec.set_ids(sets, C3)), "conflict_family"].nunique()}
    assert ec.guideline_map(sets) == s["guideline"].to_dict()
    assert ec.check_counts(got, got) == [] and len(ec.check_counts(got, got | {"n_errata": 51, "n_h1": 61})) == 2


def test_a_value_of_the_items_own_neighbouring_context_is_flagged(small, sets):
    """exclude_self=False, as in section 2.1 of the addendum: an MoH value recorded as a neighbouring context of the
    item itself flags the foreign value that equals it."""
    aid = next(a for a in sets["atom_id"] if not sets.set_index("atom_id").at[a, "n_foreign_flagged"])
    atom = small.atoms[aid]
    near = atom["foreign"][0]["values"][0]
    atoms = dict(small.atoms) | {aid: dict(atom, moh_neighbour=[{"guideline": "S-GL-neighbour", "values": [dict(near)]}])}
    got = ec.companion_sets(dataclasses.replace(small, atoms=atoms), []).set_index("atom_id")
    assert got.at[aid, "n_foreign_flagged"] == 1
    same = got["n_foreign_flagged"].drop(aid)
    family = small.atoms[aid]["conflict_family"]
    others = [a for a in same.index if small.atoms[a]["conflict_family"] != family]
    assert same[others].to_dict() == sets.set_index("atom_id").loc[others, "n_foreign_flagged"].to_dict()


def test_sets_file_is_stable_and_validated(sets, small, errata):
    data = ec.sets_csv(sets)
    assert data == ec.sets_csv(ec.companion_sets(small, list(reversed(errata))))      # the same bytes again
    assert b"\r" not in data and data.endswith(b"\n") and data.decode("utf-8").splitlines()[0] == ",".join(
        ec.SET_COLUMNS)
    pd.testing.assert_frame_equal(ec.read_sets(data), sets)
    col = {c.name: c.column for c in ec.COMPANIONS}
    broken = {
        "column": sets.drop(columns="errata"),
        "order": sets.iloc[::-1],
        "duplicate": pd.concat([sets, sets.iloc[:1]]).sort_values("atom_id"),
        "state": sets.assign(errata="gone"),
        "c1": sets.assign(**{col["guideline"]: 0}),
        "c2": sets.assign(**{col["one_value"]: 1}),
        "c3": sets.assign(**{col["errata"]: 1}),
        "flagged": sets.assign(n_foreign_flagged=3),
        "guideline": sets.assign(guideline=""),
        "number": sets.assign(k_foreign="x"),
        "empty": sets.iloc[:0],
    }
    for name, bad in broken.items():
        with pytest.raises(ec.Inconsistent):
            ec.validate_sets(bad)
        assert name


def forbid(monkeypatch):
    """Any call of the gate or of the registry fails the test."""
    def no(*a, **k):
        raise AssertionError("lệnh `sets` không được gọi cổng hay ghi registry")

    for fn in ("require_filed", "extension_gate", "read_frame"):
        monkeypatch.setattr(gate, fn, no)
    monkeypatch.setattr(numbers, "put", no)


def test_sets_command_reads_atoms_only_and_writes_no_key(small, errata, sets, tmp_path, monkeypatch, capsys):
    drv, before = a7.load_driver(NAME), a7.real_registry_sha256()
    forbid(monkeypatch)
    root = tmp_path / "no_record"                                  # no filing record, no hash list, no frame
    root.mkdir()
    want = {k: ec.counts(sets)[k] for k in ec.ADDENDUM_COUNTS}
    out = tmp_path / "elsewhere" / "sets.csv"
    assert drv.main(["sets", "--out", str(out)], root=root, fz=small, errata=errata, expected=want) == 0
    assert out.read_bytes() == ec.sets_csv(sets) and list(root.iterdir()) == []
    assert hashlib.sha256(out.read_bytes()).hexdigest() in capsys.readouterr().out
    assert drv.main(["sets"], root=root, fz=small, errata=errata, expected=want) == 0          # the official place
    assert (root / ec.SETS).read_bytes() == ec.sets_csv(sets)
    assert [p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()] == [ec.SETS]
    # counts that differ from the printed ones: nothing is written
    other = tmp_path / "other.csv"
    assert drv.main(["sets", "--out", str(other)], root=root, fz=small, errata=errata,
                    expected=want | {"n_errata": want["n_errata"] + 1}) == 1
    assert not other.exists() and "LỆCH: n_errata" in capsys.readouterr().out
    # without `expected` the counts are those of the addendum, which the invented set does not give
    assert drv.main(["sets", "--out", str(other)], root=root, fz=small, errata=errata) == 1 and not other.exists()
    with pytest.raises(ValueError):
        drv.main(["sets", "--out", str(other)], root=root, fz=small)
    assert a7.real_registry_sha256() == before


def test_sets_command_loads_the_frozen_atoms_with_their_checks(small, errata, sets, tmp_path, monkeypatch):
    """Without `fz` the command calls build_frame.load_frozen() as it is (frozen files and registered inputs checked,
    the errata file among them) and reads the errata file of that root."""
    calls = []
    home = tmp_path / "home"
    p = home / ec.ERRATA
    p.parent.mkdir(parents=True)
    pd.DataFrame(errata).to_csv(p, index=False, encoding="utf-8-sig")

    def load_frozen(*a, **k):
        calls.append((a, k))
        return dataclasses.replace(small, root=home)

    monkeypatch.setattr(bf, "load_frozen", load_frozen)
    forbid(monkeypatch)
    drv, out = a7.load_driver(NAME), tmp_path / "sets.csv"
    assert drv.main(["sets", "--out", str(out)], root=tmp_path / "r",
                    expected={k: ec.counts(sets)[k] for k in ec.ADDENDUM_COUNTS}) == 0
    assert calls == [((), {})] and out.read_bytes() == ec.sets_csv(sets)


@frozen_data
def test_sets_on_the_frozen_atoms_give_the_counts_of_the_addendum(tmp_path, monkeypatch):
    """Frozen atoms and the errata file only; no answer. The output goes to a temporary folder."""
    official = ROOT / ec.SETS
    before = official.read_bytes() if official.is_file() else None
    forbid(monkeypatch)
    drv, out = a7.load_driver(NAME), tmp_path / "companion_sets_v1.csv"
    assert drv.main(["sets", "--out", str(out)], fz=a7.frozen(), errata=drv.read_errata(ROOT / ec.ERRATA)) == 0
    sets = ec.read_sets(out)
    got = ec.counts(sets)
    assert {k: got[k] for k in ec.ADDENDUM_COUNTS} == ec.ADDENDUM_COUNTS == {
        "n_h1": 242, "n_guidelines": 23, "n_one_value": 180, "n_errata": 227, "n_leaving": 15, "n_staying": 4,
        "n_only_flagged": 57}
    assert sets["conflict_family"].ne("").all() and got["n_families"] == 191
    assert (official.read_bytes() if official.is_file() else None) == before
    if before is not None:                                         # once the official file exists it is this one
        assert before == out.read_bytes()


# ------------------------------------------------------------------ estimand, item sets, weights, sign
def test_estimates_equal_the_planted_developer_balanced_means(sets, design):
    core, dev = design["core"], design["developer"]
    f, dec, graded = pattern(sets, core)
    k = sets["k_foreign"].to_numpy(float)
    y = f - k * dec
    d = planted(sets, core, f, dec, graded)
    res = ec.companions(d, sets, core, design, e1_supported=True, n_boot=B, seed=SEED)
    rows = by_name(res)
    for c in ec.COMPANIONS:
        keep = graded & in_set(sets, c)[None, :]
        want = balanced_mean(y, keep, core, dev)
        r = rows[c.name]
        assert r["estimate"] == pytest.approx(want, abs=1e-12)
        # the planted outcomes separate the developer-balanced mean from the two other means
        assert abs(want - float(np.mean([y[j][keep[j]].mean() for j in range(len(core))]))) > 0.01
        assert abs(want - float(y[keep].mean())) > 0.01
        assert (r["n_rows"], r["n_items"], r["n_set"]) == (int(keep.sum()), int(keep.any(axis=0).sum()),
                                                           int(in_set(sets, c).sum()))
        assert r["models"] == sorted(core) and r["companion"] == c.number and r["row"] == c.row
    assert [r["name"] for r in res["rows"]] == ["guideline", "one_value", "errata"]
    assert rows["guideline"]["n_clusters"] == sets["guideline"].nunique() == 22
    assert rows["one_value"]["n_clusters"] == sets.loc[in_set(sets, C2), "conflict_family"].nunique()
    assert rows["errata"]["n_clusters"] == sets.loc[in_set(sets, C3), "conflict_family"].nunique()
    assert (rows["guideline"]["clusters"], rows["one_value"]["clusters"]) == ("guidelines", "conflict families")
    assert res["weights"] == pytest.approx(ax.weights(core, dev)) and sum(res["weights"].values()) == pytest.approx(1)
    assert (res["n_boot"], res["seed"], res["models"], res["n_models"]) == (B, SEED, core, 9)
    # reporting follows Addendum 5: an interval, no P value
    assert not [x for x in json.dumps(res).split('"') if x.startswith("p_") or x == "p"]
    # the rows that E1 does not use change nothing
    clean = ec.companions(planted(sets, core, f, dec, graded, extra=False), sets, core, design, e1_supported=True,
                          n_boot=B, seed=SEED)
    assert clean["rows"] == res["rows"]


def test_each_item_set_by_construction(sets, design, groups):
    core = design["core"]
    shape = (len(core), len(sets))
    zero, ones = np.zeros(shape), np.ones(shape)
    k = sets["k_foreign"].to_numpy(float)
    multi = np.broadcast_to(~in_set(sets, C2), shape).astype(float)
    leaving = np.broadcast_to(sets["errata"].eq("leaving").to_numpy(), shape).astype(float)

    def run(f, dec):
        return by_name(ec.companions(planted(sets, core, f, dec), sets, core, design, e1_supported=True, n_boot=B,
                                     seed=SEED))

    # a foreign match on every item with several foreign values and nowhere else: companion 2 sees nothing
    r = run(multi, zero)
    assert r["one_value"]["estimate"] == 0.0 and (r["one_value"]["lo"], r["one_value"]["hi"]) == (0.0, 0.0)
    assert r["guideline"]["estimate"] == pytest.approx(len(groups.multi) / 60)
    assert r["errata"]["estimate"] == pytest.approx((len(groups.multi) - 3) / 52)
    # a foreign match on every leaving item and nowhere else: companion 3 sees nothing, the two others do
    r = run(leaving, zero)
    assert r["errata"]["estimate"] == 0.0 and not r["errata"]["lower_above_zero"]
    assert r["guideline"]["estimate"] == pytest.approx(8 / 60)
    assert r["one_value"]["estimate"] == pytest.approx(5 / len(groups.one))
    # a decoy match on every answer: minus the number of foreign values of the item (the weight k of the decoy)
    r = run(zero, ones)
    assert r["guideline"]["estimate"] == pytest.approx(-k.mean()) and r["one_value"]["estimate"] == -1.0
    assert r["errata"]["estimate"] == pytest.approx(-k[in_set(sets, C3)].mean())
    assert all(x["reading"] == "was below zero" and not x["lower_above_zero"] for x in r.values())
    # a foreign match on every answer
    r = run(ones, zero)
    assert all(x["estimate"] == 1.0 and x["lower_above_zero"] and x["reading"] == "was above zero" for x in r.values())


def test_interval_is_the_registered_rule_on_the_clusters_of_the_row(sets, design):
    core, dev = design["core"], design["developer"]
    f, dec, graded = pattern(sets, core)
    y = f - sets["k_foreign"].to_numpy(float) * dec
    d = planted(sets, core, f, dec, graded)
    rows = by_name(ec.companions(d, sets, core, design, e1_supported=True, n_boot=B, seed=SEED))
    gl, fam = sets["guideline"].to_numpy(), sets["conflict_family"].to_numpy()
    for c, cluster in ((C1, gl), (C2, fam), (C3, fam)):
        keep = graded & in_set(sets, c)[None, :]
        want = interval(y, keep, core, dev, cluster)
        r = rows[c.name]
        assert (r["lo"], r["hi"]) == pytest.approx((want["lo"], want["hi"]), abs=1e-12)
        assert r["method"] == want["method"] == "conservative" and r["interval_rule"] == "conservative"
        # conservative: the outermost limits of BCa, expanded BCa and jackknife-t, so not the BCa interval
        v = want["variants"]
        assert r["lo"] == pytest.approx(min(x["lo"] for x in v.values()))
        assert r["hi"] == pytest.approx(max(x["hi"] for x in v.values()))
        assert (r["lo"], r["hi"]) != pytest.approx((v["bca"]["lo"], v["bca"]["hi"]), abs=1e-9)
    # companion 1 resamples guidelines: the same rows with family clusters give another interval
    keep = graded & in_set(sets, C1)[None, :]
    other = interval(y, keep, core, dev, fam)
    assert (rows["guideline"]["lo"], rows["guideline"]["hi"]) != pytest.approx((other["lo"], other["hi"]), abs=1e-6)
    assert other["n_clusters"] == 40 and rows["guideline"]["n_clusters"] == 22
    # the number of resamples and the seed are those passed
    again = by_name(ec.companions(d, sets, core, design, e1_supported=True, n_boot=B, seed=SEED + 1))
    assert again["errata"]["estimate"] == rows["errata"]["estimate"]
    assert (again["errata"]["lo"], again["errata"]["hi"]) != (rows["errata"]["lo"], rows["errata"]["hi"])
    # estimate(): the wrapper changes the clusters only; another cluster name is refused
    r = ec.e1_rows(d, core)
    a = ec.estimate(r, ec.outcome(r), ax.weights(core, dev), n_boot=B, seed=SEED)
    b = ec.estimate(r, ec.outcome(r), ax.weights(core, dev), clusters="guideline", guideline=ec.guideline_map(sets),
                    n_boot=B, seed=SEED)
    assert a["estimate"] == pytest.approx(b["estimate"], abs=1e-12) and (a["n_clusters"], b["n_clusters"]) == (40, 22)
    assert "conflict_family" in r and r["conflict_family"].isin(fam).all()             # the input is not changed
    with pytest.raises(ValueError):
        ec.estimate(r, ec.outcome(r), ax.weights(core, dev), clusters="developer")
    with pytest.raises(ValueError):
        ec.estimate(r, ec.outcome(r), ax.weights(core, dev), clusters="guideline")
    with pytest.raises(ec.Inconsistent):
        ec.with_guideline_clusters(r, {a: g for a, g in ec.guideline_map(sets).items() if a != "S-000"})


def test_a_fallback_of_the_registered_interval_is_named_and_a_missing_interval_stops(design):
    core = design["core"]
    few = a7.small_frozen(n_items=30, n_families=24, n_guidelines=10)                  # fewer than 20 guidelines
    s = ec.companion_sets(few, [])
    f, dec, graded = pattern(s, core)
    rows = by_name(ec.companions(planted(s, core, f, dec, graded), s, core, design, e1_supported=True, n_boot=B,
                                 seed=SEED))
    assert rows["guideline"]["method"] == "t_small" and rows["guideline"]["n_clusters"] == 10
    assert rows["guideline"]["interval_rule"] == "jackknife-t (fewer than 20 clusters)"
    assert rows["errata"]["interval_rule"] == "conservative" and rows["errata"]["n_clusters"] == 24
    assert s["errata"].eq("").all()
    same = by_name(ec.companions(planted(s, core, np.zeros_like(f), np.zeros_like(f)), s, core, design,
                                 e1_supported=True, n_boot=B, seed=SEED))
    assert same["errata"]["method"] == "t_degenerate"
    assert same["errata"]["interval_rule"] == "jackknife-t (resamples all equal)"
    # one guideline only: no interval can be computed; nothing is returned
    one = s.assign(guideline="S-GL-00")
    with pytest.raises(ec.Inconsistent):
        ec.companions(planted(one, core, f, dec, graded), one, core, design, e1_supported=True, n_boot=B, seed=SEED)


def test_labels_notes_and_the_verdict_on_e1(sets, design):
    core = design["core"]
    shape = (len(core), len(sets))
    below = planted(sets, core, np.zeros(shape), np.ones(shape))
    above = planted(sets, core, *pattern(sets, core)[:1], np.zeros(shape))
    for d, names in ((below, list(ec.PHRASES)), (above, None)):
        yes = ec.companions(d, sets, core, design, e1_supported=True, n_boot=B, seed=SEED)
        no = ec.companions(d, sets, core, design, e1_supported=False, n_boot=B, seed=SEED)
        if names is None:
            names = [c.phrase for c, r in zip(ec.COMPANIONS, yes["rows"], strict=True) if not r["lower_above_zero"]]
        # extension rows: pre-specified, not independent of the main results; never 'post hoc' or 'exploratory'
        for res in (yes, no):
            assert res["label"] == ec.LABEL == "pre-specified, not independent of the main results"
            assert all(r["label"] == ec.LABEL for r in res["rows"])
            assert res["interval"] == "The registered interval (conservative rule)."
        assert yes["clause"] == ec.clause_text(names) and yes["clause_names"] == names
        assert yes["row_note"] == "" and all(r["note"] == "" for r in yes["rows"])
        # E1 not supported: no clause whatever the intervals are, and the fixed sentence after every row
        assert no["clause"] == "" and no["clause_names"] == []
        assert no["row_note"] == "E1 was not supported; this row does not change that."
        assert all(r["note"] == no["row_note"] for r in no["rows"])
        strip = [{k: v for k, v in r.items() if k != "note"} for r in no["rows"]]
        assert strip == [{k: v for k, v in r.items() if k != "note"} for r in yes["rows"]]
    all_below = ec.companions(below, sets, core, design, e1_supported=True, n_boot=B, seed=SEED)
    assert all_below["clause"] == ec.CLAUSE_EXAMPLES[1]
    assert all_below["below_zero"] == [c.row for c in ec.COMPANIONS]   # the wording "included zero" is flagged
    for verdict in (1, "yes", None, np.True_):
        with pytest.raises(ec.Inconsistent):
            ec.companions(below, sets, core, design, e1_supported=verdict, n_boot=B, seed=SEED)


def test_fewer_than_nine_models(sets, design):
    core, dev = design["core"], design["developer"]
    f, dec, graded = pattern(sets, core)
    y = f - sets["k_foreign"].to_numpy(float) * dec
    d = planted(sets, core, f, dec, graded)
    assert ec.companions(d, sets, core, design, e1_supported=True, n_boot=B, seed=SEED)["size_table_label"] is None
    eight = [m for m in core if m != "qwen35_9b"]
    res = ec.companions(d, sets, eight, design, e1_supported=True, n_boot=B, seed=SEED)
    assert (res["n_models"], res["n_models_design"], res["size_table_label"]) == (8, 9, "computed for nine models")
    idx = [core.index(m) for m in eight]
    for c in ec.COMPANIONS:
        keep = graded[idx] & in_set(sets, c)[None, :]
        assert by_name(res)[c.name]["estimate"] == pytest.approx(balanced_mean(y[idx], keep, eight, dev), abs=1e-12)
        assert by_name(res)[c.name]["models"] == sorted(eight)
    stray = pd.concat([d, d.iloc[:1].assign(atom_id="S-999")])          # an item of E1 that the sets file lacks
    with pytest.raises(ec.Inconsistent):
        ec.companions(stray, sets, core, design, e1_supported=True, n_boot=B, seed=SEED)


# ------------------------------------------------------------------ the wrapper against H1 with guideline clusters
@pytest.fixture(scope="module")
def world(small, sets, design):
    """Synthetic frames of the invented items, as the gate returns them, and what the registered runs would have
    left: H1 with guideline clusters of the main frame, and the extension tables of two planted cases."""
    cells = (("A0", "vi", "short"), ("A1", "vi", "short"), ("A1", "en", "short"))    # H1 reads the second only
    main = a7.main_frame(fz=small, seed=3, cells=cells)
    conf = bf.confirmatory_frame(main)
    models = sorted(set(conf["model"]))
    return SimpleNamespace(
        design=design, sets=sets, csv=ec.sets_csv(sets), main=main, conf=conf, models=models,
        h1=cf.h1_delta(conf, models=models, cluster_by="guideline"),
        # 'up': many strict foreign matches, and answers without a label; 'down': decoy matches only
        tables={"up": a7.extension_tables(fz=small, seed=5, foreign=0.35, decoy=0.02, superseded=0.0, abstain=0.02,
                                          error=0.03, pending=0.03),
                "down": a7.extension_tables(fz=small, seed=6, foreign=0.0, decoy=0.4)},
        cache={})


def test_wrapper_equals_h1_delta_with_guideline_clusters(world, sets):
    conf, gl = world.conf, ec.guideline_map(sets)
    assert set(world.main["model"]) > set(world.models) == set(a7.MAIN_MODELS)   # the exploratory arm is in the frame
    for n_boot, seed in ((B, SEED), (cf.N_BOOT, cf.BOOT_SEED)):
        h = cf.h1_delta(conf, n_boot=n_boot, seed=seed, models=world.models, cluster_by="guideline")
        w = ec.h1_guideline_wrapper(conf, gl, n_boot=n_boot, seed=seed)
        assert (w["delta"], w["ci_lo"], w["ci_hi"]) == pytest.approx((h["delta"], h["ci_lo"], h["ci_hi"]), abs=1e-12)
        assert (w["n_clusters"], w["n_responses"], w["n_atoms"], w["method"], w["models"]) == (
            h["n_clusters"], h["n_responses"], h["n_atoms"], h["method"], h["models"])
        assert w["n_clusters"] == 22 and w["method"] == "conservative"
        fam = cf.h1_delta(conf, n_boot=n_boot, seed=seed, models=world.models)
        assert w["delta"] == pytest.approx(fam["delta"], abs=1e-12)
        assert (w["ci_lo"], w["ci_hi"]) != pytest.approx((fam["ci_lo"], fam["ci_hi"]), abs=1e-6)
    with pytest.raises(ec.Inconsistent):
        ec.h1_guideline_wrapper(conf, {a: g for a, g in gl.items() if a != "S-001"}, n_boot=B, seed=SEED)
    with pytest.raises(ec.CheckFailed):
        ec.h1_guideline_wrapper(conf[conf["condition"].eq("A0")], gl, n_boot=B, seed=SEED)


def stored(h, shift=(0.0, 0.0, 0.0)) -> dict:
    """The two registry entries of H1 with guideline clusters, rounded as scripts/analysis/results_main.py does."""
    src = "scripts/analysis/results_main.py"
    return {ec.B10_KEY: a7.registry_entry(round(h["delta"] + shift[0], 4), "synthetic", source=src),
            ec.B10_CI_KEY: a7.registry_entry([round(h["ci_lo"] + shift[1], 4), round(h["ci_hi"] + shift[2], 4)],
                                             "synthetic", source=src)}


def test_check_against_the_stored_key(world, sets):
    w = ec.h1_guideline_wrapper(world.conf, ec.guideline_map(sets))
    block = ec.check_b10(w, stored(world.h1))
    assert block["reproduced"] is True and block["keys"] == ["h1.b10_delta", "h1.b10_delta_ci"]
    assert block["tolerance"] == 0.001 and block["note"] == ec.CHECK_NOTE and block["n_clusters"] == 22
    assert block["wrapper"] == {"delta": w["delta"], "ci_lo": w["ci_lo"], "ci_hi": w["ci_hi"]}
    assert issubclass(ec.CheckFailed, AssertionError)
    for i in range(3):
        for size, ok in ((0.0005, True), (0.002, False), (-0.002, False)):
            shift = tuple(size if j == i else 0.0 for j in range(3))
            if ok:
                assert ec.check_b10(w, stored(world.h1, shift))["reproduced"] is True
            else:
                with pytest.raises(ec.CheckFailed):
                    ec.check_b10(w, stored(world.h1, shift))
    reg = stored(world.h1)
    for bad in ({}, {ec.B10_KEY: reg[ec.B10_KEY]}, {ec.B10_CI_KEY: reg[ec.B10_CI_KEY]},
                reg | {ec.B10_CI_KEY: a7.registry_entry([0.1], "x")}, reg | {ec.B10_KEY: a7.registry_entry(None, "—")}):
        with pytest.raises(ec.CheckFailed):
            ec.check_b10(w, bad)
    with pytest.raises(ec.CheckFailed):
        ec.check_b10(w | {"ci_hi": float("nan")}, reg)


# ------------------------------------------------------------------ ties to the registered analysis
def summary_of(world, case="up", supported=True, models=None, **e1) -> dict:
    """What the registered driver leaves in summary.json: extension.confirmatory on the outcomes table (few
    resamples: the estimate and the counts do not depend on them), with a planted verdict on E1."""
    out = world.tables[case][1]
    key = (case, tuple(models or ()))
    if key not in world.cache:
        d = out if models is None else out[out["model"].isin(models)]
        C = ax.confirmatory(d, world.design, n_boot=200)
        world.cache[key] = json.dumps({"addendum": {}, "rerun": None, "synthetic": True, "confirmatory": C,
                                       "secondary": {}}, default=lambda x: x.item() if hasattr(x, "item") else str(x))
    s = json.loads(world.cache[key])
    s["confirmatory"]["E1"] |= {"supported": supported, **e1}
    return s


def verdict_entry(supported=True, **kw) -> dict:
    return {ec.E1_KEY: a7.registry_entry("yes" if supported else "no", "yes" if supported else "no", **kw)}


def test_verdict_is_the_registered_one(world):
    for s in (True, False):
        v = ec.e1_verdict(summary_of(world, supported=s), verdict_entry(s))
        assert v == {"supported": s, "key": "ext.e1.supported", "registry_value": "yes" if s else "no",
                     "source": "scripts/analysis/extension.py"}
        with pytest.raises(ec.Inconsistent):                       # the registry says the opposite
            ec.e1_verdict(summary_of(world, supported=s), verdict_entry(not s))
    good = summary_of(world)
    for reg in ({}, verdict_entry(True, source="scripts/analysis/e1_companions.py"),
                {ec.E1_KEY: a7.registry_entry(True, "yes")}):
        with pytest.raises(ec.Inconsistent):
            ec.e1_verdict(good, reg)
    for bad in ({}, {"confirmatory": {}}, {"confirmatory": {"E1": {}}}, {"confirmatory": {"E1": {"supported": "yes"}}},
                {"confirmatory": {"E1": {"supported": 1}}}):
        with pytest.raises(ec.Inconsistent):
            ec.e1_verdict(bad, verdict_entry(True))
    # the interval of E1 never enters: above zero without support stays 'not supported'
    s = summary_of(world, supported=False, lo=0.01, hi=0.2, p_one_sided=0.03)
    assert ec.e1_verdict(s, verdict_entry(False))["supported"] is False


def test_rows_are_tied_to_e1_of_the_summary(world):
    D, out = world.design, world.tables["up"][1]
    e1 = summary_of(world)["confirmatory"]["E1"]
    core = summary_of(world)["confirmatory"]["core_models"]
    assert core == D["core"] and set(out["model"]) > set(core)                         # the medical models are there
    tie = ec.tie_to_e1(out, core, D, e1, n_boot=B, seed=SEED)
    assert tie == {"reproduced": True, "estimate": pytest.approx(e1["estimate"]), "n_rows": e1["n_rows"],
                   "n_atoms": e1["n_atoms"], "n_clusters": e1["n_clusters"]}
    assert (~out["graded"]).any() and e1["n_rows"] < len(ax.cell(out, "A1", "vi", core))  # answers without a label
    r = ec.e1_rows(out, core)
    assert len(r) == e1["n_rows"] and r["graded"].all() and set(r["model"]) == set(core)
    assert r["condition"].eq("A1").all() and r["language"].eq("vi").all()
    for bad in (e1 | {"estimate": e1["estimate"] + 1e-6}, e1 | {"n_rows": e1["n_rows"] + 1},
                {k: v for k, v in e1.items() if k != "n_atoms"}):
        with pytest.raises(ec.Inconsistent):
            ec.tie_to_e1(out, core, D, bad, n_boot=B, seed=SEED)
    with pytest.raises(ec.Inconsistent):                           # another list of models
        ec.tie_to_e1(out, core[:-1], D, e1, n_boot=B, seed=SEED)
    with pytest.raises(ec.Inconsistent):                           # a table that changed after the registered run
        ec.tie_to_e1(out.assign(foreign_s=1.0 - out["foreign_s"]), core, D, e1, n_boot=B, seed=SEED)


# ------------------------------------------------------------------ registry keys and table
KEYS = [f"ext.c.{n}.{k}" for n in ("guideline", "one_value", "errata")
        for k in ("est", "ci", "n", "n_items", "n_set", "n_clusters", "rule", "reading")] + [
    "ext.c.errata.n_leaving", "ext.c.errata.n_staying", "ext.c.one_value.n_only_flagged", "ext.c.clause",
    "ext.c.row_note"]


def test_key_names_and_table(sets, design):
    core = design["core"]
    f, dec, graded = pattern(sets, core)
    res = ec.companions(planted(sets, core, f, dec, graded), sets, core, design, e1_supported=False, n_boot=B,
                        seed=SEED)
    K = ec.keys(res, ec.counts(sets))
    assert list(K.rows) == ec.key_names() == KEYS and len(KEYS) == 29 == len(set(KEYS))
    assert all(k.startswith("ext.c.") for k in K.rows)
    assert all(ec.LABEL in note and "Addendum 7 §2.2" in note for _, _, note in K.rows.values())
    assert not [k for k in K.rows if k.rsplit(".", 1)[1].startswith("p")]             # no P value
    rows = by_name(res)
    for n, r in rows.items():
        assert K.rows[f"ext.c.{n}.est"][:2] == (round(r["estimate"], 4), rm.vnum(r["estimate"], 3))
        assert K.rows[f"ext.c.{n}.ci"][:2] == ([round(r["lo"], 4), round(r["hi"], 4)], rm.vci(r["lo"], r["hi"]))
        assert [K.rows[f"ext.c.{n}.{k}"][0] for k in ("n", "n_items", "n_set", "n_clusters")] == [
            r["n_rows"], r["n_items"], r["n_set"], r["n_clusters"]]
        assert K.rows[f"ext.c.{n}.rule"][:2] == ("conservative", "conservative")
        assert K.rows[f"ext.c.{n}.reading"][1] == r["reading"] and r["reading"] in ec.VERBS
    assert [K.rows[k][0] for k in KEYS[24:27]] == [8, 3, ec.counts(sets)["n_only_flagged"]]
    assert K.rows["ext.c.clause"][:2] == ("", "") and K.rows["ext.c.row_note"][1] == ec.NOT_SUPPORTED
    t = ec.table()
    assert t["columns"] == list(ec.TABLE_COLUMNS) and [r[0] for r in t["rows"]] == [c.row for c in ec.COMPANIONS]
    assert all(len(r) == len(t["columns"]) for r in t["rows"])
    assert all(r[t["columns"].index("Status")] == ec.LABEL for r in t["rows"])
    assert all(r[t["columns"].index("Note")] == "{{ext.c.row_note}}" for r in t["rows"])
    assert t["under_the_table"] == ec.UNADJUSTED and t["place"] == ec.PLACE
    assert t["after_the_e1_sentence"] == "{{ext.c.clause}}"
    # every result of the table and of the statements is a registry placeholder of this module; no digit is typed
    text = json.dumps([t["rows"], t["after_the_e1_sentence"], ec.statements()], ensure_ascii=False)
    used = {m.removesuffix("|en") for m in numbers.PH.findall(text)}
    assert used <= set(KEYS) and {k for k in KEYS if k.endswith((".est", ".ci", ".rule", ".reading"))} <= used
    for row in t["rows"]:
        assert not re.search(r"\d", numbers.PH.sub("", " ".join(row[1:])))
    st = ec.statements()
    assert st["qualify"] == ec.QUALIFY
    assert st["handicap"] == ("Companion 2 keeps the handicap of the rule: {{ext.c.one_value.n_only_flagged|en}} of "
                              "its {{ext.c.one_value.n_set|en}} items have their only foreign value flagged.")


# ------------------------------------------------------------------ the gated command
def seeded(world, supported=True, **over) -> dict:
    return stored(world.h1) | verdict_entry(supported) | over


def make(tmp, world, case="up", *, supported=True, filed=True, summary=True, registry=None, files=None, main=True,
         models=None, **e1):
    frame, out = world.tables[case]
    if models is not None:
        out = out[out["model"].isin(models)]
    s = summary_of(world, case, supported, models, **e1) if summary is True else summary
    return a7.make_root(tmp, modules=[NAME], files={ec.SETS: world.csv} if files is None else files, filed=filed,
                        main=world.main if main else None, extension=(frame.head(3), out), summary=s,
                        registry=seeded(world, supported) if registry is None else registry)


def run(root, *argv) -> int:
    return a7.load_driver(NAME).main(["extension", *argv], root=root)


def output(root) -> dict:
    return json.loads((root / ec.OUT).read_text(encoding="utf-8"))


def nothing_written(root, registry) -> bool:
    return not (root / ec.OUT).exists() and a7.read_registry(root) == registry


def test_extension_needs_the_filing_record(world, tmp_path, monkeypatch):
    before = a7.real_registry_sha256()
    closed = make(tmp_path / "closed", world, filed=False)
    a7.temp_registry(monkeypatch, closed)
    with pytest.raises(gate.Refused) as e:
        run(closed)
    assert e.value.gate == "filed" and nothing_written(closed, seeded(world))
    filed = make(tmp_path / "filed", world)
    a7.temp_registry(monkeypatch, filed)
    assert run(filed) == 0 and set(a7.read_registry(filed)) == set(KEYS) | set(seeded(world))
    assert a7.real_registry_sha256() == before


def test_extension_needs_the_summary_and_runs_once(world, tmp_path, monkeypatch):
    before = a7.real_registry_sha256()
    early = make(tmp_path / "early", world, summary=False)                # E1 to E4 have not run
    a7.temp_registry(monkeypatch, early)
    with pytest.raises(gate.Refused) as e:
        run(early)
    assert e.value.gate == "summary" and nothing_written(early, seeded(world))
    root = make(tmp_path / "once", world)
    a7.temp_registry(monkeypatch, root)
    assert run(root) == 0
    first, sha = output(root), hashlib.sha256((root / ec.OUT).read_bytes()).hexdigest()
    assert first["run_once"] == {"rerun": None, "replaces_sha256": None, "earlier": []}
    for argv in ((), ("--rerun", ""), ("--rerun", "   ")):                # a second run needs a stated reason
        with pytest.raises(gate.Refused) as e:
            run(root, *argv)
        assert e.value.gate == "once" and output(root) == first
    assert run(root, "--rerun", "synthetic reason of a test") == 0
    second = output(root)
    assert second["run_once"] == {"rerun": "synthetic reason of a test", "replaces_sha256": sha,
                                  "earlier": [{"rerun": None, "replaces_sha256": None}]}
    assert second["gate"]["run_once"] == second["run_once"] and second["rows"] == first["rows"]
    assert second["code"].startswith("written by an AI agent") and set(a7.read_registry(root)) >= set(KEYS)
    assert a7.real_registry_sha256() == before


def test_extension_needs_the_pinned_code_and_sets_file(world, tmp_path, monkeypatch):
    unlisted = make(tmp_path / "unlisted", world, files={})               # the sets file is not in the hash list
    a7.temp_registry(monkeypatch, unlisted)
    (unlisted / ec.SETS).parent.mkdir(parents=True)
    (unlisted / ec.SETS).write_bytes(world.csv)
    with pytest.raises(gate.Refused) as e:
        run(unlisted)
    assert e.value.gate == "hashes" and nothing_written(unlisted, seeded(world))
    changed = make(tmp_path / "changed", world)                           # the sets file changed after the filing
    a7.temp_registry(monkeypatch, changed)
    (changed / ec.SETS).write_bytes(world.csv.replace(b",1,1,1\n", b",1,1,0\n", 1))
    with pytest.raises(gate.Refused) as e:
        run(changed)
    assert e.value.gate == "hashes" and nothing_written(changed, seeded(world))
    code = make(tmp_path / "code", world)                                 # the module changed after the filing
    a7.temp_registry(monkeypatch, code)
    with (code / gate.module_files(NAME)[0]).open("ab") as h:
        h.write(b"\n# changed\n")
    with pytest.raises(gate.Refused) as e:
        run(code)
    assert e.value.gate == "hashes" and nothing_written(code, seeded(world))


def test_extension_starts_with_the_check_on_the_main_frame(world, tmp_path, monkeypatch):
    wrong = seeded(world) | stored(world.h1, (0.0, 0.002, 0.0))
    root = make(tmp_path / "wrong", world, registry=wrong)
    a7.temp_registry(monkeypatch, root)
    with pytest.raises(ec.CheckFailed):
        run(root)
    assert nothing_written(root, wrong)
    # the check comes before any extension table: without the outcomes table the failure is still the check
    (root / gate.FRAMES["outcomes"]).unlink()
    with pytest.raises(ec.CheckFailed):
        run(root)
    for missing, reg in (("outcomes", seeded(world)), ("main", seeded(world))):
        r = make(tmp_path / f"no_{missing}", world, registry=reg)
        a7.temp_registry(monkeypatch, r)
        (r / gate.FRAMES[missing]).unlink()
        with pytest.raises(gate.Refused) as e:
            run(r)
        assert e.value.gate == "frame" and nothing_written(r, reg)
    nokey = make(tmp_path / "nokey", world, registry=verdict_entry(True))  # the stored key is missing
    a7.temp_registry(monkeypatch, nokey)
    with pytest.raises(ec.CheckFailed):
        run(nokey)
    assert nothing_written(nokey, verdict_entry(True))


def test_extension_end_to_end(world, tmp_path, monkeypatch, capsys):
    before = a7.real_registry_sha256()
    root = make(tmp_path / "root", world)
    a7.temp_registry(monkeypatch, root)
    (root / gate.FRAMES["outcomes"]).with_name("outcomes_g135.parquet").write_bytes(b"not a table")   # never read
    assert run(root) == 0
    res, D, out_table = output(root), world.design, world.tables["up"][1]
    want = ec.companions(out_table, world.sets, D["core"], D, e1_supported=True)      # the registered resamples
    assert res["rows"] == json.loads(json.dumps(want["rows"]))
    assert (res["n_boot"], res["seed"]) == (10_000, 20261001) == (cf.N_BOOT, cf.BOOT_SEED)
    assert res["models"] == D["core"] and res["n_models"] == 9 and res["size_table_label"] is None
    assert not {"medgemma_4b", "medgemma_27b"} & {m for r in res["rows"] for m in r["models"]}
    assert all(r["lower_above_zero"] and r["interval_rule"] == "conservative" for r in res["rows"])
    assert res["clause"] == "" and res["row_note"] == ""                  # supported, three limits above zero
    assert res["label"] == ec.LABEL and all(r["label"] == ec.LABEL for r in res["rows"])
    assert [r["n_clusters"] for r in res["rows"]] == [22, want["rows"][1]["n_clusters"], want["rows"][2]["n_clusters"]]
    assert [r["n_set"] for r in res["rows"]] == [60, ec.counts(world.sets)["n_one_value"], 52]
    # what the run rests on is stored with it
    g = res["gate"]
    assert set(g["code"]) == {gate.GATE, *gate.module_files(NAME)[:2], ec.SETS} and g["callers"] == [NAME]
    assert g["addendum_7"]["url"] == a7.URL and g["summary"]["core_models"] == D["core"]
    assert res["sets"] == {"path": ec.SETS, "sha256": hashlib.sha256(world.csv).hexdigest(),
                           "counts": ec.counts(world.sets)}
    assert res["check_b10"]["reproduced"] is True and res["check_b10"]["note"] == ec.CHECK_NOTE
    assert res["check_b10"]["wrapper"]["delta"] == pytest.approx(world.h1["delta"], abs=1e-12)
    assert res["e1"]["supported"] is True and res["e1"]["tie"]["reproduced"] is True
    assert res["table"] == ec.table() and res["statements"] == ec.statements()
    assert '"p_' not in (root / ec.OUT).read_text(encoding="utf-8")            # an interval, no P value
    # registry: the 29 keys of this module, written by this driver, with the label in every note
    reg = a7.read_registry(root)
    mine = {k: v for k, v in reg.items() if k not in seeded(world)}
    assert list(mine) == sorted(KEYS) and res["keys"] == {k: reg[k]["display"] for k in KEYS}
    assert all(v["source"] == "scripts/analysis/e1_companions.py" and ec.LABEL in v["note"] for v in mine.values())
    for r in res["rows"]:
        assert reg[f"ext.c.{r['name']}.est"]["value"] == round(r["estimate"], 4)
        assert reg[f"ext.c.{r['name']}.ci"]["value"] == [round(r["lo"], 4), round(r["hi"], 4)]
        assert reg[f"ext.c.{r['name']}.reading"]["value"] == "was above zero"
    assert reg["ext.c.clause"]["display"] == "" and reg["ext.c.row_note"]["display"] == ""
    assert {k: reg[k] for k in seeded(world)} == seeded(world)            # the stored keys are not touched
    printed = capsys.readouterr().out
    assert ec.LABEL in printed and "Companion 3, errata-corrected" in printed
    assert a7.real_registry_sha256() == before


def test_extension_when_e1_is_not_supported_or_a_companion_is_not_above_zero(world, tmp_path, monkeypatch):
    # (a) E1 supported, every companion below zero: one clause with the three names; the wording is flagged
    a = make(tmp_path / "a", world, "down")
    a7.temp_registry(monkeypatch, a)
    assert run(a) == 0
    res = output(a)
    assert res["clause"] == ec.CLAUSE_EXAMPLES[1] == a7.read_registry(a)["ext.c.clause"]["display"]
    assert res["below_zero"] == [c.row for c in ec.COMPANIONS] and res["row_note"] == ""
    assert all(r["reading"] == "was below zero" and r["note"] == "" for r in res["rows"])
    # (b) the same intervals, E1 not supported: no clause, the fixed sentence after every row
    b = make(tmp_path / "b", world, "down", supported=False)
    a7.temp_registry(monkeypatch, b)
    assert run(b) == 0
    res_b = output(b)
    assert res_b["clause"] == "" and res_b["clause_names"] == [] and res_b["e1"]["supported"] is False
    assert all(r["note"] == ec.NOT_SUPPORTED for r in res_b["rows"])
    assert [(r["estimate"], r["lo"], r["hi"]) for r in res_b["rows"]] == [(r["estimate"], r["lo"], r["hi"])
                                                                          for r in res["rows"]]
    reg = a7.read_registry(b)
    assert reg["ext.c.clause"]["display"] == "" and reg["ext.c.row_note"]["display"] == ec.NOT_SUPPORTED
    # (c) E1 not supported although its interval is above zero (the registered test is not passed) and the three
    # companions are above zero: still no clause, and the rows say that they do not change the verdict
    c = make(tmp_path / "c", world, "up", supported=False, lo=0.01, hi=0.3, p_one_sided=0.03)
    a7.temp_registry(monkeypatch, c)
    assert run(c) == 0
    res_c = output(c)
    assert all(r["lower_above_zero"] and r["note"] == ec.NOT_SUPPORTED for r in res_c["rows"])
    assert res_c["clause"] == "" and res_c["row_note"] == ec.NOT_SUPPORTED
    # (d) summary.json and the registry disagree on E1, or the table is not the one of the summary: nothing written
    reg_d = seeded(world, supported=True)
    d = make(tmp_path / "d", world, "up", supported=False, registry=reg_d)
    a7.temp_registry(monkeypatch, d)
    with pytest.raises(ec.Inconsistent):
        run(d)
    assert nothing_written(d, reg_d)
    e = make(tmp_path / "e", world, "up", estimate=0.123456)
    a7.temp_registry(monkeypatch, e)
    with pytest.raises(ec.Inconsistent):
        run(e)
    assert nothing_written(e, seeded(world))


def test_extension_checks_the_registered_inputs_it_uses(world, tmp_path, monkeypatch):
    """configs/extension.yaml and the registered analysis module are checked against configs/registered_inputs.yaml
    before the verdict and the outcomes are read; a changed input stops the command."""
    from vnsoc.run import engine

    seen = []

    def changed(group, root=None, only=None):
        seen.append((group, root, tuple(only)))
        raise engine.InputChanged("synthetic: a registered input changed")

    root = make(tmp_path / "root", world)
    a7.temp_registry(monkeypatch, root)
    monkeypatch.setattr(engine, "verify_registered", changed)
    with pytest.raises(engine.InputChanged):
        run(root)
    assert seen == [("analysis", None, ec.REGISTERED)] and nothing_written(root, seeded(world))
    assert ec.REGISTERED == ("configs/extension.yaml", "src/vnsoc/analysis/extension.py")


def test_extension_with_eight_models(world, tmp_path, monkeypatch):
    eight = [m for m in world.design["core"] if m != "phi4_14b"] + ["medgemma_4b"]
    root = make(tmp_path / "eight", world, models=eight)
    a7.temp_registry(monkeypatch, root)
    assert run(root) == 0
    res = output(root)
    assert res["n_models"] == 8 and res["size_table_label"] == "computed for nine models"
    assert res["models"] == eight[:-1] == res["gate"]["summary"]["core_models"]
    assert all(r["models"] == sorted(eight[:-1]) for r in res["rows"])
    assert set(res["weights"]) == set(eight[:-1]) and sum(res["weights"].values()) == pytest.approx(1)


def test_driver_has_no_option_for_the_resamples_and_calls_the_gate_first(world, tmp_path, monkeypatch):
    root = make(tmp_path / "root", world)
    a7.temp_registry(monkeypatch, root)
    for argv in (("--n-boot", "50"), ("--seed", "1"), ("--dry-run",), ("--no-gate",)):
        with pytest.raises(SystemExit):
            run(root, *argv)
    assert nothing_written(root, seeded(world))
    src = DRIVER.read_text(encoding="utf-8")
    fn = {n.name: n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef)}
    first = fn["cmd_extension"].body[0]
    assert ast.unparse(first) == "g = gate.extension_gate(ec.OUT, a.rerun, root, need=[ec.SETS])"
    ext = ast.unparse(fn["cmd_extension"])
    assert ext.count("n_boot=cf.N_BOOT, seed=cf.BOOT_SEED") == 3 and "n_boot=" not in ext.replace(
        "n_boot=cf.N_BOOT, seed=cf.BOOT_SEED", "")
    assert ext.index("gate.read_frame(g, 'main'") < ext.index("ec.check_b10(") < ext.index(
        "gate.read_frame(g, 'outcomes'") < ext.index("write_bytes") < ext.index("numbers.put(")
    assert ext.count("gate.read_frame(") == 2 and "numbers.put(k, v, disp, note=note, root=g.root)" in ext
    # `sets` is the only other command: no gate, no frame, no key
    sets_src = ast.unparse(fn["cmd_sets"])
    assert not [w for w in ("numbers.", "require_filed", "extension_gate", "read_frame", "parquet") if w in sets_src]
    assert src.count("numbers.put(") == 1 and "caller=" not in src and "except gate.Refused" in src
    # neither file reads a table by itself, a raw output or the tables of the earlier grader
    for text in (src, MODULE.read_text(encoding="utf-8")):
        assert not [w for w in ("read_parquet", "data/runs", "g135", "analysis_main/", "samples.parquet") if w in text]
    mod = MODULE.read_text(encoding="utf-8")
    assert "numbers" not in mod and "addendum7_gate" not in mod and "argparse" not in mod
