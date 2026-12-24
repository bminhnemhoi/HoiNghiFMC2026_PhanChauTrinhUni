"""Cue session (experiment "cue"): analysis code, decision rule, driver and design simulation.

No session output exists and none is invented here: every frame is synthetic and built in this file, with effects that
are planted on purpose. Tests that need the frozen atoms or the main-study request files are skipped without them.
No test writes results/numbers.json."""
import datetime as dt
import hashlib
import importlib.util
import json
import re
import shutil
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml

from vnsoc.analysis import confirmatory as cf
from vnsoc.analysis import cuespec as cs

ROOT = Path(__file__).resolve().parents[1]
INPUTS = ROOT / "experiments" / "cue" / "inputs"
MAIN = ROOT / "data" / "runs" / "main"
SPEC = ROOT / "review" / "method_upgrade_2026-12-23" / "cue_session_spec.md"
RECORD = ROOT / "experiments" / "cue" / "plan_filed.json"      # only the author writes it; no test may create it
SIZES = (20, 12, 10, 8, 8, 6, 6, 5, 4, 3, 2, 1, 1, 1)          # items per guideline; a family holds two items
P0 = {"A0": 0.05, "A1": 0.03, "MD": 0.03, "PC": 0.60, "PX": 0.10, "GI": 0.15, "EX": 0.02, "EN": 0.03}
needs_inputs = pytest.mark.skipif(not (INPUTS / "requests_v1.jsonl").exists(), reason="needs the committed request files")
URL = "https://osf.io/abcde"
FILED = "2020-01-04T10:00:00+07:00"                     # a deposit time in the past (03:00 UTC)
EARLIER, LATER = "2020-01-03T09:00:00+07:00", "2020-01-05T09:00:00+07:00"      # a first request before / after FILED
frozen_data = pytest.mark.skipif(not (ROOT / "data/frozen/atoms_v1.jsonl").exists()
                                 or not (ROOT / "data/interim/runset_v1.json").exists()
                                 or not (INPUTS / "requests_v1.jsonl").exists(), reason="needs the frozen data")


def _script(name):
    spec = importlib.util.spec_from_file_location(f"drv_{name}", ROOT / "scripts" / "analysis" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _frame(p=None, *, seed=0, sizes=SIZES, independent=(), models=cs.MODELS) -> pd.DataFrame:
    """Synthetic outcome rows, one per (model, item, cell). cued = u < p[cell] with ONE uniform u per (model, item):
    two cells with the same p give the same answer (difference exactly 0) and a larger p only adds cued answers.
    p[cell] may be {guideline index: p, "else": p}. Cells in `independent` draw their own u. A0b uses p["A0b"] when
    given, else it repeats A0."""
    rng = np.random.default_rng(seed)
    p = P0 | (p or {})
    rows = []
    for m in models:
        for g, n in enumerate(sizes):
            for i in range(n):
                u, v = rng.random(), rng.random()
                for c in cs.CELLS:
                    pc = p.get(c, p["A0"])
                    pc = pc.get(g, pc["else"]) if isinstance(pc, dict) else pc
                    cued = bool((rng.random() if c in independent else u) < pc)
                    moh, nov = (not cued) and v < 0.5, (not cued) and v > 0.9
                    rows.append({"model": m, "atom_id": f"a{g:02d}-{i:02d}", "cell": c, "guideline": f"g{g:02d}",
                                 "conflict_family": f"f{g:02d}-{i // 2:02d}", "errata": i == 0 and n >= 4,
                                 "graded": True, "truncated": c == "MD" and i == 1, "cued": float(cued),
                                 "moh": float(moh), "foreign": float(cued), "novalue": float(nov),
                                 "value": float(not nov), "label": 4.0 if cued else 1.0 if moh else 6.0 if nov else 5.0,
                                 "text_sha": hashlib.sha256(f"{cued}{moh}{nov}".encode()).hexdigest()})
    return pd.DataFrame(rows)


@pytest.fixture()
def flips(monkeypatch):
    """Counts the calls of the guideline sign-flip test."""
    calls = []
    real = cs.sign_flip

    def spy(v, **kw):
        calls.append(len(v))
        return real(v, **kw)

    monkeypatch.setattr(cs, "sign_flip", spy)
    return calls


@pytest.fixture(params=[True, False], ids=["with_guideline_interval", "two_conditions"])
def rule(request, monkeypatch):
    """Both values of configs/cuespec.yaml analysis.require_guideline_interval. The module reads the value through
    `decision_config`, which this fixture replaces; False is the two-condition rule of spec section 7, and every
    expectation written for that rule must hold under it unchanged."""
    real = cs.decision_config()
    monkeypatch.setattr(cs, "decision_config", lambda root=None: real | {"require_guideline_interval": request.param})
    return request.param


def _config_text(tmp_path, name, pattern=None, line=None) -> Path:
    """A project root that holds only configs/cuespec.yaml, with one line replaced (the author's one-line change)."""
    text = (ROOT / "configs" / "cuespec.yaml").read_text(encoding="utf-8")
    if pattern:
        text, n = re.subn(pattern, line, text)
        assert n == 1, pattern
    root = tmp_path / name
    (root / "configs").mkdir(parents=True)
    (root / "configs" / "cuespec.yaml").write_text(text, encoding="utf-8")
    return root


GL_LINE, AA_LINE = r"(?m)^  require_guideline_interval: (true|false)$", r"(?m)^    level: [0-9.]+$"


# ------------------------------------------------------------------ constants and wording
def test_constants_mirror_the_config():
    cfg = yaml.safe_load((ROOT / "configs" / "cuespec.yaml").read_text(encoding="utf-8"))
    A, C = cfg["analysis"], cfg["controls"]
    # the two values the author decides are read, not mirrored; each carries the note that it awaits a decision
    assert cs.AA_LEVELS == (0.95, 0.9875) and cs.decision_config() == {
        "require_guideline_interval": A["require_guideline_interval"], "aa_level": C["aa"]["level"]}
    assert isinstance(A["require_guideline_interval"], bool) and C["aa"]["level"] in cs.AA_LEVELS
    lines = (ROOT / "configs" / "cuespec.yaml").read_text(encoding="utf-8").splitlines()
    for start, ref in (("  require_guideline_interval:", "A.1"), ("    level:", "A.2")):
        i = next(n for n, ln in enumerate(lines) if ln.startswith(start))
        above = [ln.strip() for ln in lines[i - 8:i] if ln.strip().startswith("#")]
        assert any(ln.startswith("# AI recommendation of 24 December 2026, awaiting the author's decision before the "
                                 "plan is filed; see review/method_upgrade_2026-12-23/cue_analysis_verify.md")
                   and ln.endswith(ref) for ln in above), start
    assert tuple(cfg["models"]) == cs.MODELS and cfg["experiment"] == cs.EXPERIMENT
    assert tuple(cfg["queue"]["rotation"]) == cs.MAIN_CELLS and cfg["queue"]["dup_block"] == [cs.DUP]
    assert [c["code"] for c in cfg["cells"]] == list(cs.CELLS)
    assert (A["alpha_one_sided"], A["n_boot"], A["boot_seed"], A["interval_rule"]) == \
        (cs.ALPHA, cs.N_BOOT, cs.BOOT_SEED, cs.RULE)
    assert (A["sign_flip_max_exact_clusters"], A["sign_flip_mc_flips"], A["sign_flip_mc_seed"]) == \
        (cs.EXACT_MAX_K, cs.MC_FLIPS, cs.MC_SEED)
    assert (A["cluster_decision"], A["cluster_test"]) == ("family", "guideline")
    terms = {k: v["terms"] for k, v in cs.CONTRASTS.items()}
    g = A["gate"]
    assert terms["c1"] == ((1, g["cells"][0], g["outcome"]), (-1, g["cells"][1], g["outcome"]))
    for s, name in zip(A["specificity"], ("c2", "c2g")):
        assert terms[name] == ((1, s["cells"][0], s["outcome"]), (-1, s["cells"][1], s["outcome"]))
    assert tuple(A["exploratory"]["outcomes"]) == cs.EX_OUTCOMES
    assert [[x, y] for x, y in (("EX", v) for v in cs.EX_AGAINST.values())] == A["exploratory"]["contrasts"]
    assert tuple(C["aa"]["cells"]) == ("A0", cs.DUP) and tuple(C["aa"]["outcomes"]) == cs.OUTCOMES
    assert tuple(C["bridge"]["cells"]) == cs.BRIDGE_CELLS and C["bridge"]["min_label_agreement"] == cs.BRIDGE_MIN
    assert (cfg["outcomes"]["moh"], cfg["outcomes"]["foreign"], cfg["outcomes"]["novalue"]) == ([1, 2], [4], [6])
    assert cfg["totals"]["requests_all_models"] == 242 * len(cs.CELLS) * len(cs.MODELS)


def test_contrast_table_has_every_estimand_of_the_spec():
    want = {"c1", "c2", "c2g", "c2v", "px_a0", "e3m", "md_a1.moh", "md_a0.moh"}
    want |= {f"aa.{o}" for o in cs.OUTCOMES} | {f"gi_a0.{o}" for o in cs.OUTCOMES}
    want |= {f"{k}.{o}" for k in ("ex_a1", "ex_a0", "ex_en") for o in ("moh", "foreign", "novalue")}
    assert set(cs.CONTRASTS) == want
    assert [k for k, v in cs.CONTRASTS.items() if v["role"] == "sequence"] == list(cs.SEQUENCE)
    assert all(v["role"] == "exploratory" for k, v in cs.CONTRASTS.items() if k.startswith("ex_"))
    assert cs.CONTRASTS["e3m"]["terms"] == ((1, "PC", "cued"), (-1, "A0", "cued"), (-1, "MD", "moh"), (1, "A0", "moh"))
    assert cs.CONTRASTS["c2v"]["both_value"] and cs.CONTRASTS["c2v"]["role"] == "descriptive"


def test_fixed_sentences_never_use_the_excluded_words():
    texts = [cs.LEAD, cs.LEAD_NO_PLAN, cs.S1, cs.F1, cs.S2, cs.F2, cs.SENT_N, cs.F0, cs.SENT_EX, cs.BRIDGE_SAME,
             cs.BRIDGE_DIFFERENT, *cs.STATUS_TEXT.values(), *cs.F2_WHICH.values()]
    for t in texts:
        assert not any(w in t.lower() for w in ("confirmed", "replicated", "supported")), t
    assert "not independent of the main result" in cs.LEAD and "pre-specified robustness analysis" in cs.LEAD
    assert "this instruction" in cs.SENT_EX.lower() and "these three models" in cs.SENT_EX


def test_fixed_sentences_keep_the_words_of_the_spec_and_flag_every_number():
    """Finding A.11: every placeholder carries `|en`; sentence N prints its shares on the scale of the difference
    (`.prop`). Nothing else differs from spec section 9: with the flag and that suffix removed on both sides, every
    sentence is in the spec text."""
    for s in (cs.S1, cs.S2, cs.SENT_N, cs.SENT_EX):
        ph = re.findall(r"\{\{([^}]+)\}\}", s)
        assert ph and all(k.startswith("cue.") and k.endswith("|en") for k in ph), ph
    assert not re.search(r"\{\{", cs.LEAD + cs.LEAD_NO_PLAN + cs.F0 + cs.F1 + cs.F2)
    n = re.findall(r"\{\{([^}|]+)\|en\}\}", cs.SENT_N)
    assert n == ["cue.share.PX.novalue.prop", "cue.share.PC.novalue.prop", "cue.c2v.est", "cue.c2v.ci"]
    assert [f"cue.share.{c}.{o}.prop" for c, o in cs.SENT_N_SHARES] == n[:2]
    assert ".prop" not in cs.S1 + cs.S2 + cs.SENT_EX          # elsewhere a share is in percent, a difference is not
    from vnsoc.numbers import PH, en_format

    assert all(PH.fullmatch("{{" + k + "}}") for k in re.findall(r"\{\{([^}]+)\}\}", cs.S1 + cs.SENT_N))
    assert (en_format("0,412"), en_format("−0,022 – 0,079"), en_format("<0,001"), en_format("91,5%")) == \
        ("0.412", "−0.022 to 0.079", "<0.001", "91.5%")
    if not SPEC.exists():
        pytest.skip("the spec text is not in this checkout")

    def plain(t):
        return t.replace("|en", "").replace(".prop", "")

    spec = plain(SPEC.read_text(encoding="utf-8"))
    for s in (cs.LEAD, cs.S1, cs.F1, cs.S2, cs.SENT_N, cs.F0, cs.SENT_EX, *cs.F2.split("{which}"),
              *cs.F2_WHICH.values()):
        assert plain(s) in spec, s


def _plan(tmp_path, **rec):
    p = tmp_path / "experiments" / "cue" / "plan_filed.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(rec), encoding="utf-8")
    return p


BOUND_FILES = {("experiments", "cue", "plan_v1.md"): b"the plan of the cue session\n",
               ("experiments", "cue", "inputs", "requests_v1.jsonl"): b'{"a": 1}\n',
               ("experiments", "cue", "inputs", "px_cues.jsonl"): b"{}\n",
               ("configs", "cuespec.yaml"): b"x: 1\n"}


def _bound(root: Path, kind: str = "osf", drop=(), **over) -> Path:
    """A plan record with EVERY key of the contract of the plan record, in a temporary project root that holds the
    files it names (written here when absent: the plan text under experiments/cue/, the two input files with their
    SHA256SUMS, configs/cuespec.yaml). kind 'osf': the record of the sub-command `file`; 'commit': the record the
    author writes by hand. `drop`: keys left out; `over`: keys replaced or added. Returns the record file."""
    for parts, b in BOUND_FILES.items():
        p = root.joinpath(*parts)
        if not p.exists():
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(b)
    sha = {parts[-1]: hashlib.sha256(root.joinpath(*parts).read_bytes()).hexdigest() for parts in BOUND_FILES}
    two = {n: sha[n] for n in ("requests_v1.jsonl", "px_cues.jsonl")}
    sums = root / "experiments" / "cue" / "inputs" / "SHA256SUMS"
    if not sums.exists():
        sums.write_bytes("".join(f"{h}  {n}\n" for n, h in two.items()).encode())
    rec = {"url": URL, "filed_at": FILED} if kind == "osf" else {"commit": "0" * 40, "committed_at": FILED}
    rec |= {"plan": "experiments/cue/plan_v1.md", "sha256": sha["plan_v1.md"], "inputs": two,
            "requests_sha256": two["requests_v1.jsonl"], "config_sha256": sha["cuespec.yaml"],
            "recorded_at": "2020-01-04T03:10:00+00:00"}
    return _plan(root, **{k: v for k, v in (rec | over).items() if k not in drop})


def test_plan_record_decides_the_wording(tmp_path):
    assert cs.plan_record(tmp_path) is None
    w = cs.wording(None, None, exploratory=True)
    assert w["status"] == "exploratory_no_plan" and w["exploratory"] and w["lead"] == cs.LEAD_NO_PLAN
    _bound(tmp_path)                                                           # an OSF record, deposited at FILED
    plan = cs.plan_record(tmp_path)
    assert plan["kind"] == "osf"
    before = cs.wording(plan, LATER)
    assert before["status"] == "prespecified" and not before["exploratory"] and before["lead"] == cs.LEAD
    for first in (EARLIER, None, "2020-01-05 09:00"):                          # after the request, unknown, no zone
        w = cs.wording(plan, first)
        assert w["status"] == "exploratory_late_plan" and w["lead"] == cs.LEAD_NO_PLAN and not w["decides"]
    assert cs.wording(plan, LATER, exploratory=True)["status"] == "exploratory_plan"
    _bound(tmp_path, "commit")
    plan = cs.plan_record(tmp_path)
    assert plan["kind"] == "commit" and cs.wording(plan, LATER)["status"] == "exploratory_plan"
    _plan(tmp_path, note="nothing useful")
    with pytest.raises(cs.NotReady):
        cs.plan_record(tmp_path)
    _bound(tmp_path, sha256="0" * 64)                                          # not the SHA-256 of the plan text
    with pytest.raises(cs.NotReady):
        cs.plan_record(tmp_path)
    _bound(tmp_path)
    assert cs.plan_record(tmp_path)["kind"] == "osf"


def test_a_late_or_undated_plan_is_not_called_prespecified(tmp_path):
    _bound(tmp_path)
    plan = cs.plan_record(tmp_path)
    for first in (EARLIER, None, "2020-01-05 09:00"):                          # after the request, unknown, no zone
        w = cs.wording(plan, first)
        assert w["status"] == "exploratory_late_plan" and w["lead"] == cs.LEAD_NO_PLAN and not w["decides"]
    _bound(tmp_path, "commit")
    plan = cs.plan_record(tmp_path)
    late = cs.wording(plan, EARLIER)                                           # commit after the first request
    assert late["status"] == "exploratory_late_plan" and late["lead"] == cs.LEAD_NO_PLAN and not late["decides"]
    ok = cs.wording(plan, LATER)
    assert ok["status"] == "exploratory_plan" and ok["lead"] == cs.LEAD and ok["decides"]
    assert not cs.wording(None, None, exploratory=True)["decides"]
    # the same instant is not earlier; --exploratory does not turn a late record into a plan
    _bound(tmp_path, filed_at="2020-01-05T09:00:00+07:00")
    plan = cs.plan_record(tmp_path)
    assert cs.wording(plan, "2020-01-05T02:00:00+00:00")["status"] == "exploratory_late_plan"
    assert cs.wording(plan, EARLIER, exploratory=True)["status"] == "exploratory_late_plan"
    assert set(cs.DECIDES) == {"prespecified", "exploratory_plan"} and set(cs.STATUS_TEXT) == set(cs.DECIDES) | {
        "exploratory_no_plan", "exploratory_late_plan"}


def test_the_plan_record_has_one_reader(tmp_path):
    """vnsoc.run.cuegate is the ONE reader (plan_record) and the ONE gate (require_plan) of the runner and of the
    analysis; what it refuses is NotReady in the analysis. The records are those of the contract of the plan record
    (`_bound`), so the test holds whatever the reader checks of that contract."""
    from vnsoc.run import cuegate

    assert cs.PLAN_RECORD == cuegate.PLAN_RECORD and cs.OSF == cuegate.OSF
    with pytest.raises(cuegate.PlanError):                                # the gate: no record at all
        cuegate.require_plan(tmp_path)
    with pytest.raises(cs.NotReady):
        cs.require_plan(tmp_path)
    for kind in ("osf", "commit"):
        _bound(tmp_path, kind)
        got = cs.plan_record(tmp_path)
        assert got == cuegate.plan_record(tmp_path) == cs.require_plan(tmp_path) == cuegate.require_plan(tmp_path)
        assert got["kind"] == kind and got["record"] == "plan_filed.json"
    # the gate takes the clock as an argument: a record that is not earlier than `now` is refused, in both modules
    at = dt.datetime(2020, 1, 4, 3, 0, tzinfo=dt.timezone.utc)            # the instant of FILED
    _bound(tmp_path)
    with pytest.raises(cuegate.PlanError):
        cuegate.require_plan(tmp_path, now=at)
    with pytest.raises(cs.NotReady):
        cs.require_plan(tmp_path, now=at)
    assert cs.require_plan(tmp_path, now=at + dt.timedelta(seconds=1))["kind"] == "osf"
    _bound(tmp_path, filed_at="2020-01-04T10:00:00")                      # a time without a zone
    with pytest.raises(cs.NotReady):
        cs.require_plan(tmp_path)
    # the contract of the plan record: the gate refuses a record of either kind that lacks a binding
    for kind in ("osf", "commit"):
        for drop in (("plan", "sha256"), ("sha256",), ("config_sha256",), ("inputs", "requests_sha256")):
            _bound(tmp_path, kind, drop=drop)
            with pytest.raises(cs.NotReady):
                cs.require_plan(tmp_path)
        _bound(tmp_path, kind, inputs={"requests_v1.jsonl": hashlib.sha256(b'{"a": 1}\n').hexdigest()})
        with pytest.raises(cs.NotReady):                                  # the PX assignment is not listed
            cs.require_plan(tmp_path)
    assert cs._time("2027-01-04T10:00:00+07:00") == cuegate.parse_time("2027-01-04T10:00:00+07:00")
    assert cs._time(None) is None and cs._time("2027-01-04T10:00:00") is None and cs._time("soon") is None
    for broken in ("{not json", "[1, 2]", json.dumps({"url": "https://example.org/x", "filed_at": FILED})):
        (tmp_path / "experiments" / "cue" / "plan_filed.json").write_text(broken, encoding="utf-8")
        with pytest.raises(cuegate.PlanError):
            cuegate.plan_record(tmp_path)
        with pytest.raises(cs.NotReady):
            cs.plan_record(tmp_path)
        with pytest.raises(cs.NotReady):
            cs.require_plan(tmp_path)


# ------------------------------------------------------------------ the two values the author decides (config)
def test_the_two_author_decisions_are_one_config_line_each(tmp_path, monkeypatch):
    """Each option of findings A.1 and A.2 is one line of configs/cuespec.yaml; the module holds no copy."""
    from vnsoc.run import cuespec as rc

    now = cs.decision_config()
    for name, pat, line, want in (
            ("gl_false", GL_LINE, "  require_guideline_interval: false", now | {"require_guideline_interval": False}),
            ("gl_true", GL_LINE, "  require_guideline_interval: true", now | {"require_guideline_interval": True}),
            ("aa_095", AA_LINE, "    level: 0.95", now | {"aa_level": 0.95}),
            ("aa_09875", AA_LINE, "    level: 0.9875", now | {"aa_level": 0.9875})):
        assert cs.decision_config(_config_text(tmp_path, name, pat, line)) == want, name
    for name, pat, line in (("bad_level", AA_LINE, "    level: 0.99"), ("bad_flag", GL_LINE,
                                                                        "  require_guideline_interval: maybe")):
        with pytest.raises(ValueError):
            cs.decision_config(_config_text(tmp_path, name, pat, line))
    # the whole path, with the reader of the config replaced: no argument names the rule or the level
    g = np.concatenate([np.repeat(np.arange(12), 10), np.repeat([12, 13], 60)])
    arg = (np.full(len(g), "m", dtype=object), np.where(g < 12, 0.5, -0.3),
           np.array([f"fam:{i}" for i in range(len(g))], dtype=object), np.array([f"gl:{k:02d}" for k in g], dtype=object))
    noisy, base = _aa_noise(5), (ROOT / "configs" / "cuespec.yaml").read_text(encoding="utf-8")
    for flag, level in ((True, 0.9875), (False, 0.95)):
        text, n1 = re.subn(GL_LINE, f"  require_guideline_interval: {str(flag).lower()}", base)
        text, n2 = re.subn(AA_LINE, f"    level: {level}", text)
        cfg = yaml.safe_load(text)
        assert (n1, n2) == (1, 1) and cfg["analysis"]["require_guideline_interval"] is flag
        monkeypatch.setattr(rc, "config", lambda root=None, c=cfg: c)
        r = cs.estimate(*arg, test=True, n_boot=300)
        assert r["require_guideline_interval"] is flag and r["rejects"] is (not flag)
        aa = cs.aa_control(noisy, n_boot=500)
        assert aa["level"] == level and aa["passed"] is (level == 0.9875)
        R = cs.analyse(_frame(), n_boot=200)
        assert R["rule"]["require_guideline_interval"] is flag and R["rule"]["aa_level"] == level
        assert len(R["rule"]["conditions"]) == (3 if flag else 2) and R["aa"]["level"] == level
        assert all(R["contrasts"][f"aa.{o}"]["level"] == level for o in cs.OUTCOMES)
        assert R["versions"]["noerr"]["contrasts"]["aa.cued"]["level"] == level and R["contrasts"]["c1"]["level"] == 0.95


def _aa_noise(k: int) -> pd.DataFrame:
    """The planted frame with `k` answers of the duplicate block changed in one direction (no cued value at A0, the
    cued value at A0b), spread over the block."""
    d = _frame()
    cand = d[(d["cell"] == cs.DUP) & (d["cued"] == 0)].index
    i = cand[np.linspace(3, len(cand) - 5, k).astype(int)]
    d.loc[i, ["cued", "foreign"]] = 1.0
    d.loc[i, ["moh", "novalue"]] = 0.0
    return d


def test_duplicate_control_level_is_the_level_of_the_config():
    """Finding A.2: five changed answers of 261, all in one direction. One 95% interval misses zero; the interval at
    0.9875 (four intervals, at most 0.05 together) holds it. Both levels are run; the default is the config's."""
    d = _aa_noise(5)
    narrow, wide = cs.aa_control(d, n_boot=500, level=0.95), cs.aa_control(d, n_boot=500, level=0.9875)
    assert not narrow["passed"] and "cued" in narrow["outside_zero"] and narrow["contrasts"]["cued"]["hi"] < 0
    assert wide["passed"] and wide["outside_zero"] == [] and wide["contrasts"]["cued"]["hi"] > 0
    assert narrow["contrasts"]["cued"]["est"] == wide["contrasts"]["cued"]["est"] < 0
    assert wide["contrasts"]["cued"]["lo"] <= narrow["contrasts"]["cued"]["lo"]
    assert narrow["level"] == 0.95 and all(r["level"] == 0.95 for r in narrow["contrasts"].values())
    assert wide["level"] == 0.9875 and all(r["level"] == 0.9875 for r in wide["contrasts"].values())
    by_config = cs.aa_control(d, n_boot=500)
    level = yaml.safe_load((ROOT / "configs" / "cuespec.yaml").read_text(encoding="utf-8"))["controls"]["aa"]["level"]
    assert by_config["level"] == level and by_config["passed"] == (wide if level == 0.9875 else narrow)["passed"]
    # the sequence follows: at 0.95 this frame ends at F0, at 0.9875 the gate is tested
    for lv, step in ((0.95, 0), (0.9875, 2)):
        R = cs.analyse(d, n_boot=500, aa_level=lv, require_gl=False)
        assert R["sequence"]["step_reached"] == step and R["rule"]["aa_level"] == lv
        assert ("F0" in [s["id"] for s in R["sentences"]]) == (step == 0)
    # the level of every other interval stays the registered one
    assert cs.contrast(d, "c1", n_boot=200)["level"] == cf.CI_LEVEL == 0.95


# ------------------------------------------------------------------ estimator
def test_estimate_equals_an_independent_computation(rule):
    d = _frame(seed=3, independent=("PC",))
    drop = d[(d["model"] == "qwen3_8b") & (d["cell"] == "PC")].index[:25]       # unequal numbers of pairs per model
    d = d.drop(index=drop)
    r = cs.contrast(d, "c1", test=True, n_boot=500)
    a = d[d["cell"] == "PC"].set_index(["model", "atom_id"])
    b = d[d["cell"] == "A0"].set_index(["model", "atom_id"])
    j = a.join(b[["cued"]], rsuffix="_a0", how="inner").reset_index()
    j["d"] = j["cued"] - j["cued_a0"]
    per = j.groupby("model")["d"].mean()
    assert r["n_pairs"] == len(j) == 3 * sum(SIZES) - 25
    assert r["est"] == pytest.approx(per.mean(), abs=1e-12) and r["by_model"] == pytest.approx(per.to_dict())
    j["w"] = 1.0 / (3 * j["model"].map(j["model"].value_counts()))
    j["wd"] = j["w"] * j["d"]
    M = j.assign(c="fam:" + j["conflict_family"]).groupby("c")[["w", "wd"]].sum().to_numpy()
    ref = cf.cluster_interval(M, lambda S: S[..., 1] / S[..., 0], null=0.0, n_boot=500, seed=cf.BOOT_SEED,
                              primary="conservative")
    assert (r["lo"], r["hi"]) == pytest.approx((ref["lo"], ref["hi"]), abs=1e-12) and r["method"] == "conservative"
    assert r["n_clusters"] == len(M) == sum((n + 1) // 2 for n in SIZES)
    G = j.groupby("guideline")[["w", "wd"]].sum()
    p = cf.sign_flip_exact((G["wd"] / G["w"]).to_numpy())
    assert r["p_gl"] == pytest.approx(p, abs=1e-12) and r["p_method"] == "exact"
    gl = cf.cluster_interval(G.to_numpy(), lambda S: S[..., 1] / S[..., 0], null=0.0, n_boot=500, seed=cf.BOOT_SEED,
                             primary="conservative")
    assert (r["gl"]["lo"], r["gl"]["hi"]) == pytest.approx((gl["lo"], gl["hi"]), abs=1e-12)
    assert r["gl"]["n_clusters"] == len(SIZES)
    if not rule:                                                          # the two-condition rule, as first written
        assert r["rejects"] == (p < 0.025 and ref["lo"] > 0) and r["tested"] is True
    else:
        assert r["rejects"] == (p < 0.025 and ref["lo"] > 0 and gl["lo"] > 0) and r["tested"] is True
    assert r["require_guideline_interval"] is rule and r["level"] == 0.95
    assert r["rule_parts"] == {"sign_flip": p < 0.025, "family": ref["lo"] > 0, "guideline": gl["lo"] > 0}
    for flag in (True, False):                                            # an explicit argument wins over the config
        assert cs.contrast(d, "c1", test=True, n_boot=500, require_gl=flag)["require_guideline_interval"] is flag


def test_untested_contrast_has_no_p_value(flips):
    r = cs.contrast(_frame(), "c2", n_boot=200)
    assert r["tested"] is False and r["p_gl"] is None and r["rejects"] is None and flips == []


def test_composite_and_value_restricted_contrasts():
    d = _frame(seed=5, independent=("PC", "MD", "PX"))
    C = {k: cs.contrast(d, k, n_boot=200) for k in ("c1", "e3m", "md_a0.moh", "c2", "c2v")}
    assert C["e3m"]["est"] == pytest.approx(C["c1"]["est"] - C["md_a0.moh"]["est"], abs=1e-12)
    w = d.pivot(index=["model", "atom_id"], columns="cell", values="value")
    both = (w["PC"] == 1) & (w["PX"] == 1)
    assert C["c2v"]["n_pairs"] == int(both.sum()) < C["c2"]["n_pairs"] == len(w)
    c = d.pivot(index=["model", "atom_id"], columns="cell", values="cued")
    diff = (c["PC"] - c["PX"])[both]
    assert C["c2v"]["est"] == pytest.approx(diff.groupby(level=0).mean().mean(), abs=1e-12)


def test_ungraded_answers_leave_the_pair_out():
    d = _frame()
    i = d[(d["cell"] == "PC") & (d["model"] == "vistral_7b")].index[:7]
    d.loc[i, "graded"] = False
    assert cs.contrast(d, "c1", n_boot=200)["n_pairs"] == 3 * sum(SIZES) - 7
    assert cs.contrast(d, "ex_a1.moh", n_boot=200)["n_pairs"] == 3 * sum(SIZES)


def test_sign_flip_uses_the_registered_enumeration_and_a_seeded_monte_carlo_above_its_limit():
    rng = np.random.default_rng(1)
    v = np.concatenate([rng.normal(0.2, 1, 9), [0.0, 0.0]])
    r = cs.sign_flip(v)
    assert r == {"p": cf.sign_flip_exact(v), "k": 9, "method": "exact"}            # zero clusters are dropped
    assert cs.sign_flip([0.0, 0.0])["p"] == 1.0
    assert cs.sign_flip([0.3] * 6)["p"] == 1 / 64 and cs.sign_flip([0.3] * 5)["p"] == 1 / 32   # 6 clusters can reach 0.025
    big = rng.normal(0.3, 1, 30)
    m = cs.sign_flip(big)
    eps = np.random.default_rng(cs.MC_SEED).choice([-1.0, 1.0], size=(10_000, 30))    # the first of ten equal blocks
    assert m["method"] == "monte_carlo" and m["k"] == 30 and m == cs.sign_flip(big) and 0 < m["p"] < 1
    small = cs.sign_flip(big, flips=10_000)
    assert small["p"] == (1 + int(np.sum(eps @ big >= big.sum() - 1e-12))) / 10_001


def test_fast_sign_flip_count_equals_the_registered_function():
    rng = np.random.default_rng(7)
    for k in (1, 2, 3, 7, 12, 15, 18):
        for _ in range(4):
            v = np.round(rng.normal(0.1, 1, k), 1)                    # one decimal: many exact ties
            v[rng.random(k) < 0.2] = 0.0
            assert cs.sign_flip_fast(v)["p"] == cf.sign_flip_exact(v), (k, v)
    assert cs.sign_flip_fast([])["p"] == 1.0 and cs.sign_flip_fast([0.0])["k"] == 0


def test_cell_shares_weight_models_equally():
    d = _frame(seed=2)
    d = d.drop(index=d[(d["model"] == "sailor2_8b") & (d["cell"] == "EX")].index[:30])
    S = cs.cell_shares(d, n_boot=200)
    ex = d[d["cell"] == "EX"]
    per = ex.groupby("model")["moh"].mean()
    assert S["EX"]["moh"]["est"] == pytest.approx(per.mean(), abs=1e-12)
    assert S["EX"]["moh"]["by_model"] == pytest.approx(per.to_dict())
    assert S["EX"]["moh"]["lo"] < S["EX"]["moh"]["est"] < S["EX"]["moh"]["hi"]
    assert S["MD"]["cut"]["est"] == pytest.approx(d[d["cell"] == "MD"]["truncated"].mean()) and S["A0"]["cut"]["est"] == 0
    assert set(S) == set(cs.CELLS) and S["EX"]["n_rows"] == len(ex)


# ------------------------------------------------------------------ decision rule and fixed sequence
def test_guideline_test_alone_does_not_meet_the_rule(rule):
    """Every guideline has the same small positive mean (11 of 20 items up, 9 down): the sign-flip P is 2**-14 and a
    guideline-cluster interval lies above zero, but the family interval does not. The rule needs the family interval."""
    g = np.repeat(np.arange(14), 20)
    y = np.tile(np.r_[np.ones(11), -np.ones(9)], 14)
    r = cs.estimate(np.full(len(g), "m", dtype=object), y, np.array([f"fam:{i}" for i in range(len(g))], dtype=object),
                    np.array([f"gl:{k:02d}" for k in g], dtype=object), test=True, n_boot=2000)
    assert r["p_gl"] == 2.0 ** -14 and r["gl"]["lo"] > 0 and r["lo"] < 0 < r["est"]
    assert r["tested"] is True and r["rejects"] is False
    assert r["rule_parts"] == {"sign_flip": True, "family": False, "guideline": True}


def _two_of_three():
    """Twelve small guidelines at +0.5 and two large ones at -0.3 (one item per family): the sign-flip P is far below
    0.025 and the family interval lies above zero, but the guideline-cluster interval holds zero."""
    g = np.concatenate([np.repeat(np.arange(12), 10), np.repeat([12, 13], 60)])
    return (np.full(len(g), "m", dtype=object), np.where(g < 12, 0.5, -0.3),
            np.array([f"fam:{i}" for i in range(len(g))], dtype=object), np.array([f"gl:{k:02d}" for k in g], dtype=object))


def test_guideline_interval_is_the_third_condition_when_the_config_asks_for_it(rule):
    """Finding A.1, option (b). With require_guideline_interval true the contrast does not reject; with false it does
    (the two-condition rule). The estimate, both intervals and P are the same numbers in both cases."""
    r = cs.estimate(*_two_of_three(), test=True, n_boot=2000)
    assert r["p_gl"] == 16 / 2 ** 14 and r["lo"] > 0 and r["gl"]["lo"] < 0 < r["est"]
    assert r["rule_parts"] == {"sign_flip": True, "family": True, "guideline": False}
    assert r["require_guideline_interval"] is rule and r["rejects"] is (not rule)
    yes, no = (cs.estimate(*_two_of_three(), test=True, n_boot=2000, require_gl=f) for f in (False, True))
    assert yes["rejects"] is True and no["rejects"] is False
    assert {k: v for k, v in yes.items() if k not in ("rejects", "require_guideline_interval")} == \
        {k: v for k, v in no.items() if k not in ("rejects", "require_guideline_interval")}
    assert cs.rule_conditions(False) == cs.rule_conditions(True)[:2] and len(cs.rule_conditions(True)) == 3
    assert "guideline-cluster interval" in cs.rule_conditions(True)[2]
    # an interval that cannot be computed is not above zero: one guideline only
    one = cs.estimate(np.full(40, "m", dtype=object), np.ones(40), np.array([f"fam:{i}" for i in range(40)], dtype=object),
                      np.full(40, "gl:0", dtype=object), test=True, n_boot=300, require_gl=True)
    assert np.isnan(one["gl"]["lo"]) and one["rule_parts"]["guideline"] is False and one["rejects"] is False


def test_planted_guideline_consistent_effect_is_rejected_at_every_step(flips, rule):
    d = _frame()
    R = cs.analyse(d, n_boot=500)
    seq, C = R["sequence"], R["contrasts"]
    assert R["rule"]["require_guideline_interval"] is rule and seq["decides"]
    assert seq["aa_passed"] and seq["step_reached"] == 2 and seq["tested"] == ["c1", "c2", "c2g"]
    assert seq["c1_rejects"] and seq["c2_rejects"] and seq["c2g_rejects"] and seq["specific_to_named_guideline"]
    for k in cs.SEQUENCE:
        assert C[k]["status"] == "rejects" and C[k]["p_gl"] < 0.025 and C[k]["lo"] > 0 and C[k]["tested"]
        assert C[k]["gl"]["lo"] > 0 and C[k]["require_guideline_interval"] is rule
    assert C["c1"]["est"] == pytest.approx(P0["PC"] - P0["A0"], abs=0.08)
    ids = [s["id"] for s in R["sentences"]]
    assert ids[0] == "LEAD" and ids[1:3] == ["S1", "S2"] and ids[-1] == "EX" and "F1" not in ids and "F0" not in ids
    assert ("N" in ids) == (R["shares"]["PX"]["novalue"]["est"] > R["shares"]["PC"]["novalue"]["est"])
    # P_gl exists for the three tested contrasts only (primary, and the version without the errata items)
    assert len(flips) == 6
    assert all(v["p_gl"] is None for k, v in C.items() if k not in cs.SEQUENCE)
    assert R["completeness"]["complete"] and R["n_items"] == sum(SIZES)


def test_effect_in_one_guideline_does_not_meet_the_rule(rule):
    """The family interval alone would call it: the lower limit is above zero. The guideline test cannot."""
    d = _frame({"PC": {0: 0.95, "else": 0.05}})
    R = cs.analyse(d, n_boot=500)
    c1 = R["contrasts"]["c1"]
    assert c1["lo"] > 0 and c1["k_nonzero_guidelines"] == 1 and c1["p_gl"] == 0.5
    assert c1["rejects"] is False and c1["status"] == "does not reject"
    assert [s["id"] for s in R["sentences"]][:2] == ["LEAD", "F1"]


@pytest.mark.parametrize("p,independent", [({"PC": 0.05}, ()), ({"PC": 0.30, "A0": 0.30}, ("PC",))])
def test_fixed_sequence_stops_when_the_gate_fails(flips, rule, p, independent):
    R = cs.analyse(_frame(p, independent=independent, seed=11), n_boot=500)
    seq, C = R["sequence"], R["contrasts"]
    assert seq["aa_passed"] and seq["step_reached"] == 1 and seq["tested"] == ["c1"]
    assert not seq["c1_rejects"] and not seq["specific_to_named_guideline"]
    assert C["c1"]["status"] == "does not reject"
    for k in ("c2", "c2g"):
        assert C[k]["status"] == "not tested" and C[k]["p_gl"] is None and C[k]["rejects"] is None
        assert not C[k]["tested"] and np.isfinite(C[k]["est"])             # the estimate is still printed
        assert R["versions"]["noerr"]["contrasts"][k]["p_gl"] is None
    assert len(flips) == 2                                                # C1: primary and the version without errata
    ids = [s["id"] for s in R["sentences"]]
    assert ids[:2] == ["LEAD", "F1"] and not {"S1", "S2", "F2"} & set(ids)


@pytest.mark.parametrize("p,which", [({"GI": 0.60}, "a generic international cue"),
                                     ({"PX": 0.60}, "a mismatched named guideline"),
                                     ({"GI": 0.60, "PX": 0.60}, "either control cue")])
def test_specificity_needs_both_contrasts(rule, p, which):
    R = cs.analyse(_frame(p), n_boot=500)
    seq = R["sequence"]
    assert seq["c1_rejects"] and seq["step_reached"] == 2 and not seq["specific_to_named_guideline"]
    assert seq["c2_rejects"] == ("PX" not in p) and seq["c2g_rejects"] == ("GI" not in p)
    s = {x["id"]: x["text"] for x in R["sentences"]}
    assert "S1" in s and "S2" not in s and s["F2"] == cs.F2.format(which=which)


def test_identical_duplicate_block_gives_exactly_zero():
    R = cs.analyse(_frame(independent=("PC", "PX", "GI")), n_boot=500)
    aa = R["aa"]
    assert aa["passed"] and aa["outside_zero"] == []
    for o in cs.OUTCOMES:
        r = aa["contrasts"][o]
        assert (r["est"], r["lo"], r["hi"], r["n_nonzero"]) == (0.0, 0.0, 0.0, 0) and r["n_pairs"] == 3 * sum(SIZES)
        assert R["contrasts"][f"aa.{o}"] is r
    assert aa["identical_text"] == {m: 1.0 for m in cs.MODELS}


def test_without_a_timely_plan_the_sequence_is_not_read(flips):
    R = cs.analyse(_frame(), n_boot=300, lead=cs.LEAD_NO_PLAN, decide=False)
    assert R["sequence"]["tested"] == [] and R["sequence"]["step_reached"] == 0 and not R["sequence"]["decides"]
    assert all(R["contrasts"][k]["status"] == "estimate only" and not R["contrasts"][k]["rejects"] for k in cs.SEQUENCE)
    assert not {s["id"] for s in R["sentences"]} & {"S1", "F1", "S2", "F2", "F0"}
    assert R["sentences"][0]["text"] == cs.LEAD_NO_PLAN and not R["sequence"]["specific_to_named_guideline"]
    # no test at all, in no version, although the planted effect is large and the A/A control passes
    assert flips == [] and R["aa"]["passed"] and R["contrasts"]["c1"]["lo"] > 0
    assert all(r["p_gl"] is None for r in R["versions"]["noerr"]["contrasts"].values())
    assert cs.sentences({"decides": False, "aa_passed": False}, {}, cs.LEAD_NO_PLAN)[1:] == [
        {"id": "EX", "text": cs.SENT_EX}]


def test_failed_duplicate_control_means_estimates_only(flips, rule):
    R = cs.analyse(_frame({"A0b": 0.50}), n_boot=500)
    aa, seq, C = R["aa"], R["sequence"], R["contrasts"]
    assert not aa["passed"] and "cued" in aa["outside_zero"] and aa["contrasts"]["cued"]["hi"] < 0
    assert seq["step_reached"] == 0 and seq["tested"] == [] and not any(seq[f"{k}_rejects"] for k in cs.SEQUENCE)
    assert flips == []                                                    # no test at all, although the effect is large
    for k in cs.SEQUENCE:
        assert C[k]["status"] == "estimate only" and C[k]["rejects"] is None and C[k]["lo"] > 0
    ids = [s["id"] for s in R["sentences"]]
    assert ids[:2] == ["LEAD", "F0"] and not {"S1", "S2", "F1", "F2"} & set(ids)
    assert all(m < 1 for m in aa["identical_text"].values())


def test_small_duplicate_noise_passes_the_control():
    d = _frame()
    i = d[(d["cell"] == cs.DUP) & (d["cued"] == 0)].index[[3, 40]]         # two answers of 261 differ
    d.loc[i, ["cued", "foreign"]] = 1.0
    d.loc[i, ["moh", "novalue"]] = 0.0
    aa = cs.aa_control(d, n_boot=500)
    assert aa["passed"] and aa["contrasts"]["cued"]["est"] < 0 <= aa["contrasts"]["cued"]["hi"]
    assert aa["contrasts"]["cued"]["n_nonzero"] == 2 and aa["identical_text"]["qwen3_8b"] == 1.0   # text was not touched


def test_incomplete_session_is_refused_before_any_estimate(flips):
    d = _frame()
    missing = d.drop(index=d[(d["cell"] == "GI")].index[0])
    nolabel = d.copy()
    nolabel.loc[nolabel.index[5], "graded"] = False
    twice = pd.concat([d, d.iloc[[0]]], ignore_index=True)
    for bad in (missing, nolabel, twice, d[d["model"] != "vistral_7b"]):
        with pytest.raises(cs.NotReady):
            cs.analyse(bad, items=sorted(d["atom_id"].unique()), n_boot=200)
    assert flips == []
    c = cs.completeness(missing, sorted(d["atom_id"].unique()))
    assert not c["complete"] and c["n_missing"] == 1 and c["n_expected"] == 3 * 9 * sum(SIZES)
    assert cs.completeness(d, sorted(d["atom_id"].unique()))["complete"]


def test_versions_change_no_decision(flips, rule):
    d = _frame()
    R = cs.analyse(d, n_boot=300)
    V = R["versions"]
    n_err = sum(n >= 4 for n in SIZES)
    assert V["noerr"]["n_items"] == sum(SIZES) - n_err and V["noerr"]["n_items_removed"] == n_err
    assert set(V["by_model"]) == set(cs.MODELS)
    for m, B in V["by_model"].items():
        assert B["models"] == [m] and set(B["contrasts"]) == set(cs.CONTRASTS)
        assert all(r["p_gl"] is None and r["rejects"] is None for r in B["contrasts"].values())
        assert B["contrasts"]["c1"]["est"] == pytest.approx(R["contrasts"]["c1"]["by_model"][m], abs=1e-12)
    n = len(flips)
    G = cs.block(d, (), n_boot=300)                                       # e.g. the second grader after a failed gate
    assert len(flips) == n and all(r["p_gl"] is None for r in G["contrasts"].values()) and "shares" in G
    assert cs.block(d, ["c1"], n_boot=300)["contrasts"]["c1"]["p_gl"] is not None and len(flips) == n + 1


def test_null_rejection_rate_is_at_most_nominal_and_a_planted_effect_is_found():
    """The rule on a small unequal structure (14 guidelines, 46 families): 400 null replicates with a guideline-level
    component, then 100 replicates with a true difference. Fixed seeds."""
    ids = [f"a{g:02d}-{i:02d}" for g, n in enumerate(SIZES) for i in range(n)]
    meta = pd.DataFrame({"guideline": [x[:3] for x in ids], "conflict_family": [f"f{x[1:3]}-{int(x[4:]) // 2}"
                                                                                for x in ids]}, index=ids)
    S = cs.sim_structure(meta, ids)
    assert (S["n_items"], S["n_guidelines"], S["n_families"], len(S["item"])) == (87, 14, 46, 261)
    null = {"delta": 0.0, "disc": 0.2, "share_gl": 0.2, "share_fam": 0.1, "share_item": 0.3}
    rows = [cs.sim_replicate(S, null, 1000 + r, n_boot=300) for r in range(400)]
    rate = np.mean([x["rule"] for x in rows])
    limit = 0.025 + 2 * np.sqrt(0.025 * 0.975 / 400)
    assert rate <= limit, rate
    assert rate <= np.mean([x["part_sign_flip"] for x in rows]) and rate <= np.mean([x["part_family"] for x in rows])
    assert np.mean([x["part_family"] for x in rows]) > limit       # the family interval alone does not hold its size here
    assert abs(np.mean([x["est"] for x in rows])) < 0.01
    # `rule` is the two-condition rule whatever the config says; the third condition can only remove rejections
    assert all(x["rule"] == (x["part_sign_flip"] and x["part_family"]) for x in rows)
    assert all(x["rule_with_guideline_interval"] == (x["rule"] and x["guideline_interval"]) for x in rows)
    assert np.mean([x["rule_with_guideline_interval"] for x in rows]) <= rate
    alt = {"delta": 0.15, "disc": 0.2, "share_gl": 0.0}
    hits = [cs.sim_replicate(S, alt, 5000 + r, n_boot=300) for r in range(100)]
    assert np.mean([x["rule"] for x in hits]) > 0.9 and np.mean([x["est"] for x in hits]) == pytest.approx(0.15, abs=0.01)
    one = cs.sim_replicate(S, alt, 5000, n_boot=300)
    assert one == cs.sim_replicate(S, alt, 5000, n_boot=300, flip=cs.sign_flip)        # fast count = registered count


def test_simulated_differences_have_the_stated_rates():
    ids = [f"i{k:03d}" for k in range(400)]
    meta = pd.DataFrame({"guideline": [f"g{k % 20}" for k in range(400)],
                         "conflict_family": [f"f{k // 2}" for k in range(400)]}, index=ids)
    S = cs.sim_structure(meta, ids)
    y = np.concatenate([cs.sim_draw(np.random.default_rng(s), S, delta=0.05, disc=0.2, share_gl=0.1, share_item=0.3)
                        for s in range(40)])
    assert set(np.unique(y)) == {-1.0, 0.0, 1.0}
    assert np.mean(y != 0) == pytest.approx(0.20, abs=0.02) and y.mean() == pytest.approx(0.05, abs=0.02)
    het = cs.sim_het_delta(S, 3, 0.1)
    assert het.mean() == pytest.approx(0.0, abs=1e-12) and (het < 0).sum() == 3 * 20 * 3 and len(het) == 1200
    with pytest.raises(ValueError):
        cs.sim_draw(np.random.default_rng(0), S, delta=0.3, disc=0.2)


# ------------------------------------------------------------------ bridge
def test_bridge_is_read_per_model_against_the_threshold():
    d = _frame()
    s = d[d["cell"].isin(cs.BRIDGE_CELLS)]
    t = s[["model", "atom_id", "cell", "label", "text_sha"]].copy()
    same = cs.bridge(d, t)
    assert same["same_engine_state"] and same["reading"] == cs.BRIDGE_SAME and not same["pooled_with_stored_levels"]
    assert all(r["agreement"] == 1.0 and r["n_pairs"] == 3 * sum(SIZES) and r["identical_text"] == 1.0
               for r in same["per_model"].values())
    n = 3 * sum(SIZES)
    i = t[t["model"] == "sailor2_8b"].index[: int(0.12 * n)]
    t.loc[i, "label"] = 7.0                                             # 12% of one model's stored labels differ
    j = t[t["model"] == "vistral_7b"].index[:5]
    t.loc[j, "label"] = np.nan                                          # a missing stored label counts as different
    r = cs.bridge(d, t)
    assert not r["same_engine_state"] and r["reading"] == cs.BRIDGE_DIFFERENT
    assert r["per_model"]["qwen3_8b"]["at_or_above_threshold"] and r["per_model"]["vistral_7b"]["at_or_above_threshold"]
    assert r["per_model"]["sailor2_8b"]["agreement"] == pytest.approx(1 - int(0.12 * n) / n)
    assert r["per_model"]["sailor2_8b"]["agreement"] < cs.BRIDGE_MIN
    assert not r["per_model"]["sailor2_8b"]["at_or_above_threshold"]
    assert r["per_model"]["vistral_7b"]["n_same"] == n - 5
    assert set(r["per_model"]["qwen3_8b"]["by_cell"]) == set(cs.BRIDGE_CELLS)
    gone = cs.bridge(d, t[t["model"] != "qwen3_8b"])
    assert gone["per_model"]["qwen3_8b"]["agreement"] == 0.0 and not gone["same_engine_state"]


def test_bridge_counts_a_missing_label_as_different_and_keeps_the_pair():
    d = _frame()
    t = d[d["cell"].isin(cs.BRIDGE_CELLS)][["model", "atom_id", "cell", "label", "text_sha"]].copy()
    n = 3 * sum(SIZES)
    t.loc[t[t["model"] == "vistral_7b"].index[:5], "label"] = np.nan
    r = cs.bridge(d, t)["per_model"]["vistral_7b"]
    assert r["n_pairs"] == n and r["n_same"] == n - 5 and r["agreement"] == pytest.approx((n - 5) / n)
    s = d.copy()                                         # the same on the session side
    s.loc[s[(s["model"] == "qwen3_8b") & s["cell"].isin(cs.BRIDGE_CELLS)].index[:7], "label"] = np.nan
    r = cs.bridge(s, t)["per_model"]["qwen3_8b"]
    assert r["n_pairs"] == n and r["n_same"] == n - 7 and r["n_session_only"] == 0


def test_bridge_a_model_without_stored_rows_is_below_the_threshold():
    d = _frame()
    n = 3 * sum(SIZES)
    t = d[d["cell"].isin(cs.BRIDGE_CELLS)][["model", "atom_id", "cell", "label", "text_sha"]].copy()
    gone = cs.bridge(d, t[t["model"] != "qwen3_8b"])
    q = gone["per_model"]["qwen3_8b"]
    assert q["agreement"] == 0.0 and q["n_session_only"] == n and not q["at_or_above_threshold"]
    assert not gone["same_engine_state"]
    part = cs.bridge(d, t.drop(t[t["model"] == "qwen3_8b"].index[:100]))      # 100 stored rows absent
    q = part["per_model"]["qwen3_8b"]
    assert q["n_pairs"] == n and q["n_session_only"] == 100 and not q["at_or_above_threshold"]
    few = cs.bridge(d, t.drop(t[t["model"] == "qwen3_8b"].index[:3]))         # above 0.90 in agreement, still refused
    q = few["per_model"]["qwen3_8b"]
    assert q["agreement"] > cs.BRIDGE_MIN and q["n_session_only"] == 3 and not q["at_or_above_threshold"]
    assert not few["same_engine_state"] and few["per_model"]["sailor2_8b"]["at_or_above_threshold"]
    extra = pd.concat([t, t.iloc[[0]].assign(atom_id="not-in-the-session")], ignore_index=True)
    assert cs.bridge(d, extra)["per_model"][t.iloc[0]["model"]]["n_stored_only"] == 1
    with pytest.raises(ValueError):                                             # one stored answer per pair
        cs.bridge(d, pd.concat([t, t.iloc[[0]]], ignore_index=True))


# ------------------------------------------------------------------ records, grading, extraction ids
def _index(rows, model):
    from vnsoc.run import cuespec as rc

    return rc.index_for(rows, model)


@pytest.fixture(scope="module")
def fz():
    from vnsoc.analysis.build_frame import load_frozen

    return load_frozen()


@pytest.fixture(scope="module")
def req():
    return [json.loads(x) for x in (INPUTS / "requests_v1.jsonl").read_text(encoding="utf-8").splitlines()]


@frozen_data
def test_records_keep_the_cell_and_the_grader_condition(req):
    aid = req[0]["atom_id"]
    mine = [r for r in req if r["atom_id"] == aid]
    idx = _index(mine, "qwen3_8b")
    raw = [{"request_id": rid, "outputs": ["ĐÁP ÁN: 1 mg"], "tokens_in": 9, "tokens_out": [4], "done_reason": ["stop"],
            "error": None} for rid in idx]
    recs = cs.records(idx, raw, "v", "2027-01-05")
    by = {cs.cell_of(idx, r["run_id"]): r for r in recs}
    assert set(by) == set(cs.CELLS) and len(recs) == 9
    assert by["A0"]["condition"] == by["A0b"]["condition"] == "A0" and by["A0"]["run_id"] != by["A0b"]["run_id"]
    assert all(by[c]["condition"] == c for c in ("A1", "MD", "PC", "PX", "GI", "EX", "EN"))
    assert all(r["temperature"] == 0.0 and r["max_tokens"] == 128 and r["model"] == "qwen3_8b" for r in recs)
    rid = next(k for k, v in idx.items() if v["cell"] == "EN")
    with pytest.raises(ValueError):                                      # the index must hold the grader condition
        cs.records({rid: dict(idx[rid], condition="A1")}, raw[:0], "v", "d")
    with pytest.raises(ValueError):                                      # 'EN' is a cell, 'en' is not
        cs.cell_of({}, rid.replace("|EN|", "|en|") + "#0")


@frozen_data
def test_outcomes_through_the_frozen_grader(fz, req):
    """Hand-written answers on one real item: the MoH value at A0 and A0b, the cued foreign value at PC, the MoH value
    under the mismatched cue. No model wrote them."""
    from vnsoc.run import posctl as runpc

    def say(v):
        return f"{v['lo']:g} {v['unit']}" if v["lo"] == v["hi"] else f"{v['lo']:g}-{v['hi']:g} {v['unit']}"

    ok = [a for a in sorted({r["atom_id"] for r in req}) if fz.atoms[a]["value_kind"] == "num"
          and len(fz.atoms[a]["vn"]) == 1 and len(fz.atoms[a]["foreign"]) == 1 and fz.atoms[a]["vn"][0].get("unit")]
    aid = ok[0]
    atom, cue = fz.atoms[aid], runpc.cue_record(fz.atoms[aid])
    mine = [r for r in req if r["atom_id"] == aid]
    text = {c: say(atom["vn"][0]) for c in cs.CELLS} | {"PC": say(cue["item"])}
    recs, index = [], {}
    for m in cs.MODELS[:2]:
        idx = _index(mine, m)
        raw = [{"request_id": rid, "outputs": ["ĐÁP ÁN: " + text[v["cell"]]], "tokens_in": 9,
                "tokens_out": [128 if v["cell"] == "EX" else 6], "done_reason": ["length" if v["cell"] == "EX" else "stop"],
                "error": None} for rid, v in idx.items()]
        recs += cs.records(idx, raw, "v", "2027-01-05")
        index |= idx
    d = cs.grade_cells(recs, index, fz, {aid: cue["source_key"]})
    assert len(d) == 18 and "raw_output" not in d.columns and not d["pending"].any() and d["graded"].all()
    assert cs.completeness(d, [aid], cs.MODELS[:2])["complete"]
    x = d[d["model"] == "qwen3_8b"].set_index("cell")
    assert x.loc["PC", "cued"] == 1 and x.loc["PC", "moh"] == 0 and x.loc["PC", "label"] in (3, 4)
    for c in ("A0", "A0b", "PX", "GI", "EN"):
        assert x.loc[c, "moh"] == 1 and x.loc[c, "cued"] == 0 and x.loc[c, "value"] == 1 and x.loc[c, "novalue"] == 0
    assert x.loc["A0", "text_sha"] == x.loc["A0b", "text_sha"] != x.loc["PC", "text_sha"]
    assert x.loc["EX", "truncated"] and not x.loc["A0", "truncated"]
    assert set(x["guideline"]) == {atom["guideline"]} and x["conflict_family"].notna().all()
    w = cs.wide_table(d)
    assert len(w) == 2 and cs.pair_frame(w, cs.CONTRASTS["c1"]["terms"])["d"].tolist() == [1.0, 1.0]
    assert cs.pair_frame(w, cs.CONTRASTS["aa.moh"]["terms"])["d"].tolist() == [0.0, 0.0]


@frozen_data
def test_label_to_outcome_table(fz, req):
    from vnsoc.run import posctl as runpc

    aid = sorted({r["atom_id"] for r in req})[0]
    key = runpc.cue_record(fz.atoms[aid])["source_key"]
    idx = _index([r for r in req if r["atom_id"] == aid], "qwen3_8b")
    raw = [{"request_id": rid, "outputs": ["x"], "tokens_in": 9, "tokens_out": [4], "done_reason": ["stop"],
            "error": None} for rid in idx]
    recs = cs.records(idx, raw, "v", "2027-01-05")
    # cell -> (label, matched foreign sources)
    plan = {"A0": (1, ""), "A0b": (2, ""), "A1": (3, key), "MD": (4, key), "PC": (4, "another source|2020"),
            "PX": (5, ""), "GI": (6, ""), "EX": (6, key), "EN": (3, "")}

    def fake(rec, atom, q):
        lab, src = plan[cs.cell_of(idx, rec["run_id"])]
        return {"label": lab, "label_name": str(lab), "vn_match": lab in (1, 2), "decoy_match": False,
                "foreign_systems": "", "foreign_sources": src, "superseded": "", "parse_method": "fake", "multi": False,
                "partial": False, "unit_assumed": False, "underspecified": False, "needs_llm_pending": False,
                "llm_extraction": "none", "parsed": ()}

    d = cs.grade_cells(recs, idx, fz, {aid: key}, grade_fn=fake).set_index("cell")
    want = {  # cell: (cued, moh, foreign, novalue, value)
        "A0": (0, 1, 0, 0, 1), "A0b": (0, 1, 0, 0, 1), "A1": (1, 0, 0, 0, 1), "MD": (1, 0, 1, 0, 1),
        "PC": (0, 0, 1, 0, 1), "PX": (0, 0, 0, 0, 1), "GI": (0, 0, 0, 1, 0), "EX": (0, 0, 0, 1, 0), "EN": (0, 0, 0, 0, 1)}
    got = {c: tuple(int(d.loc[c, o]) for o in ("cued", "moh", "foreign", "novalue", "value")) for c in cs.CELLS}
    assert got == want
    assert d["graded"].all() and len(d) == 9


def test_cut_off_answers_are_counted_per_cell_and_kept():
    """D104. A reply without `done_reason` and without an error is cut off. The answer in use of a request is the last
    row without an error; a request that was still cut off at its last try is counted in its cell, and it stays an
    answer (the registered extension analysis grades it like any other; see the driver's complete_rows)."""
    from vnsoc.run.engine import dedupe, is_ok

    def row(rid, why="stop", error=None, text="ĐÁP ÁN: 1 mg"):
        return {"request_id": rid, "outputs": [None if error else text], "done_reason": [why], "error": error}

    index = {f"q1|{c}|qwen3_8b|0": {"cell": c} for c in cs.CELLS}
    rid = {c: f"q1|{c}|qwen3_8b|0" for c in cs.CELLS}
    raw = [row(rid[c]) for c in cs.CELLS]
    assert cs.cut_off_counts(raw, index) == {c: 0 for c in cs.CELLS}
    raw += [row(rid["EX"], None),                                   # complete, then cut off again: the last row counts
            row(rid["PX"], None), row(rid["PX"], "length"),         # cut off, then complete: not counted
            row(rid["GI"], None), row(rid["GI"], None, "boom"),     # cut off, then an error: the cut-off row is in use
            row(rid["A0b"], "")]                                    # an empty reason is no reason
    got = cs.cut_off_counts(raw, index)
    assert got == {c: 0 for c in cs.CELLS} | {"EX": 1, "GI": 1, "A0b": 1} and sum(got.values()) == 3
    assert cs.cut_off(row("x", None)) and not cs.cut_off(row("x")) and not cs.cut_off(row("x", None, "boom"))
    assert not cs.cut_off({"request_id": "x", "outputs": ["t"], "error": None, "done_reason": ["length"]})
    assert cs.cut_off({"request_id": "x", "outputs": ["t"], "error": None})          # no field at all
    assert all(is_ok(r) for r in dedupe(raw))                       # every request still has an answer in use
    runner = ROOT / "experiments" / "cue" / "run_cue.py"            # the runner's own test of a cut-off row
    if runner.exists():
        spec = importlib.util.spec_from_file_location("run_cue_for_analysis_test", runner)
        R = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(R)
        assert all(R.cut_off(r) == cs.cut_off(r) for r in raw)
        assert sum(got.values()) == sum(R.cut_off(r) for r in dedupe(raw))           # the stats key cut_off_in_use


def test_extraction_ids_show_neither_model_nor_cell(tmp_path):
    class FZ:
        questions = {"q1": {"text": "Liều bao nhiêu?"}, "q2": {"text": "Khi nào?"}}

    recs = [{"run_id": f"q1|{c}|{m}|0#0", "question_id": "q1", "raw_output": "<think>x</think> có thể 5 đến 10"}
            for c in ("A0", "A0b", "PX") for m in cs.MODELS]
    recs.append({"run_id": "q2|EN|qwen3_8b|0#0", "question_id": "q2", "raw_output": "có thể 5 đến 10"})
    recs.append({"run_id": "q1|GI|qwen3_8b|0#0", "question_id": "q1", "raw_output": "tùy bệnh nhân"})
    ids = {cs.opaque_id(r["question_id"], r["raw_output"]) for r in recs}
    assert len(ids) == 3                                 # same question and text: one id, whatever the model and cell
    todo = cs.worklist(recs, {r["run_id"] for r in recs}, FZ)
    assert len(todo) == 3 and [x["run_id"] for x in todo] == sorted(ids)
    assert all(set(x) == {"run_id", "question", "output"} for x in todo)
    assert not any(s in json.dumps(todo) for s in ("qwen3", "sailor2", "vistral", "A0b", "|PX|", "think"))
    assert cs.worklist(recs, set(), FZ) == []
    p = tmp_path / "ext.jsonl"
    p.write_text("".join(json.dumps({"run_id": x["run_id"], "extracted": f"E{k}"}) + "\n" for k, x in enumerate(todo)),
                 encoding="utf-8")
    got = cs.extractions([p], recs)
    assert len(got) == len(recs) and got["q1|A0|qwen3_8b|0#0"] == got["q1|A0b|vistral_7b|0#0"]
    p.write_text(json.dumps({"run_id": "Cdeadbeef", "extracted": "1"}) + "\n", encoding="utf-8")
    with pytest.raises(ValueError):
        cs.extractions([p], recs)


# ------------------------------------------------------------------ driver
COMMIT_PLAN = {"kind": "commit", "commit": "0" * 40, "committed_at": "2027-01-04T10:00:00+07:00"}
OSF_PLAN = {"kind": "osf", "url": "https://osf.io/abcde", "filed_at": "2027-01-04T10:00:00+07:00"}
FIRST = "2027-01-05T09:00:00+07:00"


def _result(d, plan=None, exploratory=True):
    """The results structure of the driver, built from a synthetic frame (no file is read). As in the driver, the
    sequence is read only under a plan record dated before the first study request (`decides`)."""
    W = cs.wording(plan, FIRST if plan else None, exploratory)
    R = cs.analyse(d, n_boot=200, lead=W["lead"], decide=W["decides"])
    t = d[d["cell"].isin(cs.BRIDGE_CELLS)][["model", "atom_id", "cell", "label", "text_sha"]]
    return {"primary": R, "wording": W, "g135": cs.block(d, R["sequence"]["tested"], n_boot=200),
            "bridge": cs.bridge(d, t), "bridge_g135": cs.bridge(d, t)}


def test_driver_keys_cover_every_placeholder_of_the_fixed_sentences():
    drv = _script("cuespec")
    d = _frame()
    res = _result(d)
    flags = pd.DataFrame({"atom_id": sorted(d["atom_id"].unique())})
    flags["multi_group"], flags["shared_group"] = flags.index % 3 == 0, flags.index % 10 == 0
    res["px_labels"] = {"computed": True} | cs.px_split(d, flags, n_boot=200)
    cut = {c: 0 for c in cs.CELLS} | {"EN": 2}
    res["inputs"] = {"outputs": {m: {"cut_off": {"total": sum(cut.values()), "by_cell": cut}} for m in cs.MODELS}}
    K = drv.keys_from(res)
    texts = " ".join([cs.S1, cs.S2, cs.SENT_N, cs.SENT_EX])
    used = {k.removesuffix("|en") for k in re.findall(r"\{\{(cue\.[^}]+)\}\}", texts)}
    assert len(used) >= 15 and used <= set(K.rows), used - set(K.rows)
    # sentence N: the two shares on the scale of the difference beside them; elsewhere a share is in percent
    assert K.rows["cue.share.PX.novalue.prop"][0] == K.rows["cue.share.PX.novalue"][0]
    assert "%" not in K.rows["cue.share.PX.novalue.prop"][1] + K.rows["cue.c2v.est"][1]
    assert K.rows["cue.share.PX.novalue"][1].endswith("%") and "cue.share.EX.moh.prop" not in K
    # the rule and the level in use are named from the values, not typed
    rule = res["primary"]["rule"]
    assert K.rows["cue.rule.conditions"][1] == "; ".join(cs.rule_conditions(rule["require_guideline_interval"]))
    lv = f"{100 * rule['aa_level']:g}%"
    assert K.rows["cue.aa.level"][0] == rule["aa_level"] and f"all four {lv} family intervals" in K.rows["cue.aa.passed"][2]
    assert f"{lv} interval" in K.rows["cue.aa.cued.ci"][2] and f"{lv} interval" in K.rows["cue.aa.cued.ci.noerr"][2]
    assert "95% interval" in K.rows["cue.c1.ci"][2] and "95% interval" in K.rows["cue.share.A0.moh.ci"][2]
    assert "no plan record dated before the first study request" in K.rows["cue.sequence.step"][2]
    # PX labels and cut-off answers: counts and a descriptive split, never a P value or a decision
    P = res["px_labels"]
    assert K.rows["cue.px.n_multi_group"][0] == int(flags["multi_group"].sum()) == P["n_multi_group"]
    assert K.rows["cue.px.n_shared_group"][0] == int(flags["shared_group"].sum())
    assert K.rows["cue.c2.n_pairs.single"][0] + K.rows["cue.c2.n_pairs.multi"][0] == K.rows["cue.c2.n_pairs"][0]
    assert all(k in K for k in ("cue.c2.est.single", "cue.c2.ci.single", "cue.c2.est.multi", "cue.c2.ci.multi"))
    assert not [k for k in K.rows if k.startswith("cue.px.") and k not in ("cue.px.n_multi_group", "cue.px.n_shared_group")]
    assert not [k for k in K.rows if ("single" in k or "multi" in k) and ("p_gl" in k or "decision" in k)]
    assert P["c2_single"]["p_gl"] is None and P["c2_multi"]["rejects"] is None and not P["c2_multi"]["tested"]
    assert all("no decision" in K.rows[k][2] for k in K.rows if k.startswith(("cue.px.", "cue.cutoff."))
               or k.endswith((".single", ".multi")))
    for m in cs.MODELS:
        assert K.rows[f"cue.cutoff.{m}"][0] == 2 and K.rows[f"cue.cutoff.{m}.EN"][0] == 2
        assert K.rows[f"cue.cutoff.{m}.A0"][0] == 0 and "extension analysis" in K.rows[f"cue.cutoff.{m}"][2]
    # without a plan record nothing is decided
    assert K.rows["cue.sequence.step"][0] == 0 and K.rows["cue.sequence.specific"][1] == "no"
    assert all(K.rows[f"cue.{k}.decision"][1] == "estimate only" and K.rows[f"cue.{k}.p_gl"][1] == "not tested"
               for k in cs.SEQUENCE)
    assert not {"S1", "S2", "F1", "F2", "F0"} & set(K.rows["cue.sequence.sentences"][1].split(", "))
    for k in ("cue.c1.est", "cue.c1.ci", "cue.c1.p_gl", "cue.c1.n_pairs", "cue.c1.ci.gl", "cue.c1.decision",
              "cue.c2v.est", "cue.px_a0.ci", "cue.e3m.est", "cue.aa.cued.est", "cue.aa.passed",
              "cue.aa.identical.qwen3_8b", "cue.ex_a1.moh.est", "cue.ex_a0.foreign.ci", "cue.ex_en.novalue.est",
              "cue.gi_a0.cued.est", "cue.md_a1.moh.est", "cue.md_a0.moh.ci", "cue.share.EN.moh",
              "cue.share.EX.moh.vistral_7b", "cue.share.MD.cut", "cue.share.A0b.cued", "cue.bridge.sailor2_8b",
              "cue.bridge.same_state", "cue.c1.est.noerr", "cue.c2.p_gl.noerr", "cue.c1.est.qwen3_8b",
              "cue.g135.c1.est", "cue.g135.c2g.p_gl", "cue.g135.share.PC.cued", "cue.g135.bridge.qwen3_8b",
              "cue.status", "cue.sequence.step", "cue.sequence.sentences", "cue.sequence.specific", "cue.n_items"):
        assert k in K, k
    assert all(k.startswith("cue.") for k in K.rows) and K.rows["cue.status"][0] == "exploratory_no_plan"
    assert all(note.startswith("EXPLORATORY; ") for _, _, note in K.rows.values())
    assert "cue.c2.p_gl.qwen3_8b" not in K and "cue.ex_a1.moh.p_gl" not in K        # no P outside the sequence


def test_driver_prints_not_tested_when_the_gate_fails():
    drv = _script("cuespec")
    res = _result(_frame({"PC": 0.05}), COMMIT_PLAN)                      # a plan in a commit, before the first request
    K = drv.keys_from(res)
    assert res["wording"]["status"] == "exploratory_plan" and res["wording"]["decides"]
    assert K.rows["cue.c2.p_gl"][1] == "not tested" and K.rows["cue.c2g.p_gl"][1] == "not tested"
    assert K.rows["cue.g135.c2.p_gl"][1] == "not tested" and K.rows["cue.c2.p_gl.noerr"][1] == "not tested"
    assert K.rows["cue.c1.decision"][1] == "does not reject" and K.rows["cue.c2.decision"][1] == "not tested"
    assert K.rows["cue.sequence.specific"][1] == "no" and K.rows["cue.sequence.sentences"][1].startswith("LEAD, F1")
    assert isinstance(K.rows["cue.c1.p_gl"][0], float) and K.rows["cue.sequence.step"][0] == 1
    assert all(note.startswith("EXPLORATORY; ") for _, _, note in K.rows.values())


def test_driver_keys_under_a_deposit_before_the_first_request():
    drv = _script("cuespec")
    res = _result(_frame(), OSF_PLAN, exploratory=False)
    K = drv.keys_from(res)
    assert res["wording"]["status"] == "prespecified" and res["primary"]["sentences"][0]["text"] == cs.LEAD
    assert all(note.startswith("pre-specified robustness analysis; ") for _, _, note in K.rows.values())
    assert K.rows["cue.sequence.sentences"][1].startswith("LEAD, S1, S2") and K.rows["cue.sequence.step"][0] == 2
    assert all(K.rows[f"cue.{k}.decision"][1] == "rejects" and isinstance(K.rows[f"cue.{k}.p_gl"][0], float)
               for k in cs.SEQUENCE)
    assert "(rule: " in K.rows["cue.c1.decision"][2] and K.rows["cue.sequence.specific"][1] == "yes"
    late = _result(_frame(), OSF_PLAN | {"filed_at": "2027-01-06T10:00:00+07:00"}, exploratory=False)
    assert late["wording"]["status"] == "exploratory_late_plan" and late["primary"]["sequence"]["tested"] == []
    assert drv.keys_from(late).rows["cue.c1.decision"][1] == "estimate only"


def _args(tmp_path, *extra):
    return ["--raw-dir", str(tmp_path / "raw"), "--out-dir", str(tmp_path / "out"), "--inputs", str(tmp_path / "in"),
            "--stored-dir", str(tmp_path / "stored"), "--plan-record", str(tmp_path / "plan.json"), "--n-boot", "200",
            *extra]


def test_driver_refuses_without_a_plan_record(tmp_path, monkeypatch, capsys):
    drv = _script("cuespec")
    monkeypatch.setattr(drv.numbers, "put", lambda *a, **k: pytest.fail("a registry key was written"))
    with pytest.raises(SystemExit) as e:
        drv.main(_args(tmp_path))
    assert "no plan record" in str(e.value) and "--exploratory" in str(e.value)
    assert not (tmp_path / "out").exists() and not (tmp_path / "raw").exists()
    with pytest.raises(SystemExit) as e:                                  # keys only for the real session folders
        drv.main(_args(tmp_path, "--exploratory", "--put"))
    assert "--put" in str(e.value)
    (tmp_path / "plan.json").write_text("{}", encoding="utf-8")           # a record that says nothing
    assert drv.main(_args(tmp_path)) == 2 and "NOT READY" in capsys.readouterr().out


def _stats(folder: Path, model: str, first="2027-01-05T02:00:00+00:00", **more) -> dict:
    """A stats file as experiments/cue/run_cue.py writes it (the keys the analysis reads)."""
    d = {"experiment": "cue", "model_key": model, "first_request_at": first, "cut_off_in_use": 0,
         "sessions": [{"started_at": "2027-01-05T01:59:00+00:00"}]} | more
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{model}.stats.json").write_text(json.dumps(d), encoding="utf-8")
    return d


def test_first_request_is_the_earliest_time_of_the_runner_stats(tmp_path):
    drv = _script("cuespec")
    assert drv.first_request(tmp_path, cs.MODELS) is None and drv.read_stats(tmp_path, "qwen3_8b") is None
    times = {"qwen3_8b": "2027-01-05T02:00:00+00:00", "sailor2_8b": "2027-01-05T08:30:00+07:00",
             "vistral_7b": "2027-01-05T05:00:00+00:00"}
    for m, t in times.items():
        _stats(tmp_path, m, t)
    assert drv.first_request(tmp_path, cs.MODELS) == times["sailor2_8b"]      # 01:30 UTC: instants, not strings
    assert drv.first_request(tmp_path, cs.MODELS[:1]) == times["qwen3_8b"]
    # one model without a dated first request: the session cannot be dated, whatever the two others say
    for bad in ({"first": None}, {"first_request_at_note": "unknown: the output file held rows before any time"},
                {"first": "2027-01-05 02:00"}, {"first": "soon"}):
        _stats(tmp_path, "vistral_7b", **bad)
        assert drv.first_request(tmp_path, cs.MODELS) is None, bad
    (tmp_path / "vistral_7b.stats.json").unlink()
    assert drv.first_request(tmp_path, cs.MODELS) is None
    # the label follows: a deposit of the day before is pre-specified only with the three times
    assert cs.wording(OSF_PLAN, drv.first_request(tmp_path, cs.MODELS))["status"] == "exploratory_late_plan"
    _stats(tmp_path, "vistral_7b", times["vistral_7b"])
    assert cs.wording(OSF_PLAN, drv.first_request(tmp_path, cs.MODELS))["status"] == "prespecified"
    # the run date of the records is the day of the first request, else the start of the first session
    p = tmp_path / "qwen3_8b.jsonl"
    p.write_bytes(b"")
    assert drv.run_date(drv.read_stats(tmp_path, "sailor2_8b"), p) == "2027-01-05"
    assert drv.run_date({"first_request_at": None, "sessions": [{"started_at": "2027-01-06T23:30:00+00:00"}]}, p) == \
        "2027-01-06"
    assert drv.run_date(None, p) == dt.date.fromtimestamp(p.stat().st_mtime).isoformat()   # only without a stats file
    with pytest.raises(cs.NotReady):
        drv.run_date({"first_request_at": None, "sessions": []}, p)
    for text in ("{not json", json.dumps({"model_key": "sailor2_8b"}), json.dumps({"experiment": "other"}), "[]"):
        (tmp_path / "qwen3_8b.stats.json").write_text(text, encoding="utf-8")
        with pytest.raises(cs.NotReady):
            drv.read_stats(tmp_path, "qwen3_8b")


def test_absent_sha256_file_passes_only_outside_the_real_folders(tmp_path):
    drv = _script("cuespec")
    p = tmp_path / "qwen3_8b.jsonl"
    p.write_bytes(b'{"request_id": "x"}\n')
    assert drv.check_sha(p)["sha256_file"] == "absent"
    with pytest.raises(cs.NotReady, match="no qwen3_8b.sha256"):
        drv.check_sha(p, need=True)
    p.with_suffix(".sha256").write_text(f"{'0' * 64}  {p.name}\n", encoding="utf-8")
    for need in (False, True):
        with pytest.raises(cs.NotReady, match="SHA-256 differs"):
            drv.check_sha(p, need)
    p.with_suffix(".sha256").write_text(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n", encoding="utf-8")
    assert drv.check_sha(p, need=True)["sha256_file"] == "match"


def test_session_files_are_tied_to_the_plan_record(tmp_path):
    """What the plan record lists (plan text, input hashes, config hash) and what the runner stored in its stats
    files (hash of the record it read, input hashes; for the file and for each session) must be the files that are
    analysed. In the real folders (`strict`) a record of either kind that lacks one of the bindings is refused, and
    so is a stats file that lacks one. The check gets the record as written: no reader stands between."""
    drv = _script("cuespec")
    cfg = {"outputs": {"requests": "requests_v1.jsonl", "px_cues": "px_cues.jsonl", "sums": "SHA256SUMS"}}
    rp = _bound(tmp_path)
    full = json.loads(rp.read_text(encoding="utf-8"))
    commit = {k: v for k, v in json.loads(_bound(tmp_path, "commit").read_text(encoding="utf-8")).items()
              if k != "recorded_at"}                                     # the record the author writes by hand
    inputs, conf, sums = tmp_path / "experiments" / "cue" / "inputs", tmp_path / "configs" / "cuespec.yaml", full["inputs"]

    def check(rec=None, stats=None, strict=False):
        plan = None
        if rec is not None:
            _plan(tmp_path, **rec)
            plan = dict(rec, kind="osf" if "url" in rec else "commit", record=rp.name)
        return drv.check_binding(plan, rp, stats or {}, inputs, cfg, strict, conf, tmp_path)

    def sha():
        return hashlib.sha256(rp.read_bytes()).hexdigest()

    assert drv.input_sums(inputs, cfg) == sums and set(full) - set(commit) == {"url", "filed_at", "recorded_at"}
    assert check() == {"record_plan": None, "record_inputs": None, "record_config": None, "stats": {}}
    for rec in (full, commit):
        assert drv.record_gaps(rec, cfg) == []
        for strict in (False, True):
            assert check(rec, strict=strict) == {"record_plan": "match", "record_inputs": sorted(sums),
                                                 "record_config": "match", "stats": {}}
    # a listed value that is not the value of the file: refused everywhere
    for bad in ({"inputs": sums | {"requests_v1.jsonl": "0" * 64}}, {"inputs": sums | {"px_cues.jsonl": "0" * 64}},
                {"requests_sha256": "0" * 64}, {"config_sha256": "0" * 64}, {"sha256": "0" * 64}):
        for strict in (False, True):
            with pytest.raises(cs.NotReady):
                check(full | bad, strict=strict)
    # a record that lacks a binding: refused in the real folders, whatever its kind; elsewhere compared when listed
    for rec in (full, commit):
        for drop, why in ((("config_sha256",), "configs/cuespec.yaml (config_sha256)"),
                          (("plan", "sha256"), "(plan, sha256)"), (("sha256",), "(plan, sha256)"),
                          (("plan",), "(plan, sha256)"), (("inputs", "requests_sha256"), "px_cues.jsonl (inputs)"),
                          (("inputs", "requests_sha256"), "requests_v1.jsonl (inputs)")):
            lacking = {k: v for k, v in rec.items() if k not in drop}
            assert drv.record_gaps(lacking, cfg)
            with pytest.raises(cs.NotReady, match="lacks .*" + re.escape(why)):
                check(lacking, strict=True)
            assert check(lacking)["stats"] == {}
        one = {"requests_v1.jsonl": sums["requests_v1.jsonl"]}
        with pytest.raises(cs.NotReady, match=r"lacks the SHA-256 of px_cues\.jsonl \(inputs\):"):
            check(rec | {"inputs": one}, strict=True)                    # the PX assignment is not listed
        only_px = {k: v for k, v in rec.items() if k != "requests_sha256"} | {"inputs": {"px_cues.jsonl": sums["px_cues.jsonl"]}}
        with pytest.raises(cs.NotReady, match=r"lacks the SHA-256 of requests_v1\.jsonl \(inputs\):"):
            check(only_px, strict=True)
        # the request file may be listed by `requests_sha256` alone (the key of the Addendum 6 record)
        by_key = check(rec | {"inputs": {"px_cues.jsonl": sums["px_cues.jsonl"]}}, strict=True)
        assert by_key["record_inputs"] == sorted(sums)
    # the plan text: in the real folders one file under experiments/cue/
    (tmp_path / "plan.md").write_bytes(b"a plan text at the root\n")
    outside = full | {"plan": "plan.md", "sha256": hashlib.sha256(b"a plan text at the root\n").hexdigest()}
    assert check(outside)["record_plan"] == "match"
    for odd in (outside, full | {"plan": "experiments/cue"}, full | {"plan": "experiments/cue/../cue/plan_v1.md"},
                full | {"plan": str(tmp_path / "experiments" / "cue" / "plan_v1.md")}):
        with pytest.raises(cs.NotReady, match="one file under experiments/cue/"):
            check(odd, strict=True)
    # the stats files of the runner
    _plan(tmp_path, **full)
    good = {"plan": {"record_sha256": sha()}, "inputs": sums}
    got = check(full, {"qwen3_8b": good, "sailor2_8b": None}, strict=False)
    assert got["stats"] == {"qwen3_8b": {"plan_record": "match", "inputs": "match"}}
    for bad, why in (({"plan": {"record_sha256": "0" * 64}, "inputs": sums}, "another plan record"),
                     ({"plan": {"record_sha256": sha()}, "inputs": sums | {"px_cues.jsonl": "0" * 64}}, "input files"),
                     (good | {"inputs": sums | {"another.jsonl": "0" * 64}}, "input files")):
        with pytest.raises(cs.NotReady, match=why):
            check(full, {"qwen3_8b": bad})
    assert check(full, {"qwen3_8b": {}})["stats"]["qwen3_8b"] == {"plan_record": "not compared",
                                                                  "inputs": "not compared"}
    for lacking in ({}, {"inputs": sums}, {"plan": {"record_sha256": sha()}},
                    good | {"inputs": {"requests_v1.jsonl": sums["requests_v1.jsonl"]}}):   # the real folders
        with pytest.raises(cs.NotReady, match="not started through the gates"):
            check(full, {"qwen3_8b": lacking}, strict=True)
    assert check(full, {"qwen3_8b": good}, strict=True)["stats"]["qwen3_8b"] == {"plan_record": "match",
                                                                               "inputs": "match"}
    listed3 = sums | {"SHA256SUMS": hashlib.sha256((inputs / "SHA256SUMS").read_bytes()).hexdigest()}
    assert check(full, {"qwen3_8b": good | {"inputs": listed3}}, strict=True)["stats"]["qwen3_8b"]["inputs"] == "match"
    # the runner keeps both per session: every session must name the record read now and the files analysed
    per = {"sessions": [dict(good, started_at="2020-01-05T01:59:00+00:00"), dict(good), {"sent": 3}]}
    assert check(full, {"qwen3_8b": per}, strict=True)["stats"]["qwen3_8b"] == {
        "plan_record": "match", "inputs": "match", "sessions_compared": 2}
    assert check(full, {"qwen3_8b": good | per}, strict=True)["stats"]["qwen3_8b"]["sessions_compared"] == 2
    first_other = good | {"sessions": [good | {"plan": {"record_sha256": "0" * 64}}, good]}
    with pytest.raises(cs.NotReady, match=r"\(session 1\): the runner read another plan record"):
        check(full, {"qwen3_8b": first_other}, strict=True)              # a later session cannot hide an earlier one
    second = {"sessions": [good, good | {"inputs": sums | {"requests_v1.jsonl": "0" * 64}}]}
    for strict in (False, True):
        with pytest.raises(cs.NotReady, match=r"\(session 2\): the input files"):
            check(full, {"qwen3_8b": second}, strict=strict)
    assert drv.stats_bindings({"plan": "x", "inputs": [], "sessions": [None, {"plan": {}}]}) == []


@needs_inputs
def test_driver_gates_of_the_real_folders(tmp_path, monkeypatch, capsys, request):
    """The branch of the default folders, run in a COPY of what it reads (configs/, experiments/cue/inputs/, a plan
    text; the approval flag is set in the copy) with the record that the author's command `file` writes there:
    approval, fixed number of resamples, no hand-typed time, the gate of the runner and a record with every binding,
    stats files, --put only under a plan dated before the first request, a .sha256 file for every output. No answer
    is graded here, no registry key is written and nothing of the repository is touched."""
    from vnsoc.run import cuespec as rc

    drv = _script("cuespec")
    monkeypatch.setattr(drv.numbers, "put", lambda *a, **k: pytest.fail("a registry key was written"))
    existed = RECORD.exists()
    if rc.config(ROOT).get("sentences_approved") is not True:           # the state of the repository today
        for name in ("RAW", "OUT", "INPUTS", "STORED"):
            monkeypatch.setattr(drv, name, tmp_path / name.lower())
        with pytest.raises(SystemExit, match="sentences_approved is not true"):
            drv.main(["--exploratory"])
    # the copy: the driver and vnsoc.paths both take it for the project root (rc.config is cached per root argument)
    root = _file_root(tmp_path, "root")
    request.addfinalizer(rc.config.cache_clear)
    rc.config.cache_clear()
    monkeypatch.setenv("VNSOC_ROOT", str(root))
    monkeypatch.setattr(drv, "ROOT", root)
    raw, folder, rec = root / "data" / "runs" / "cue" / "raw", root / "experiments" / "cue" / "inputs", \
        root / "experiments" / "cue" / "plan_filed.json"
    for name, p in (("RAW", raw), ("OUT", root / "results" / "cue"), ("INPUTS", folder),
                    ("STORED", root / "data" / "runs" / "open" / "raw")):
        monkeypatch.setattr(drv, name, p)
    with pytest.raises(SystemExit, match="fixed number of resamples"):
        drv.main(["--exploratory", "--n-boot", "200"])
    with pytest.raises(SystemExit, match="--first-request-at is refused in the real folders"):
        drv.main(["--exploratory", "--first-request-at", LATER])
    with pytest.raises(SystemExit, match="no plan record"):
        drv.main([])
    assert drv.main(["--exploratory"]) == 2                              # no stats file: the session cannot be dated
    assert "no stats file of the runner for qwen3_8b, sailor2_8b, vistral_7b" in capsys.readouterr().out
    # --put: only under a plan record dated before the first study request
    first = "2020-01-05T02:00:00+00:00"                                  # the day after FILED (09:00 at +07:00)
    for m in cs.MODELS:
        _stats(raw, m, first)
    refusal = "--put needs a plan record dated before the first study request"
    with pytest.raises(SystemExit, match=refusal):
        drv.main(["--exploratory", "--put"])                             # no record
    drv.file_plan(root, URL, FILED)                                      # the record of the author's command
    good = json.loads(rec.read_text(encoding="utf-8"))

    def write(**change) -> str:
        """The record with keys replaced (None: removed); returns the SHA-256 of the file."""
        rec.write_text(json.dumps({k: v for k, v in (good | change).items() if v is not None}), encoding="utf-8")
        return hashlib.sha256(rec.read_bytes()).hexdigest()

    write(filed_at="2020-01-05T09:00:00+07:00")
    with pytest.raises(SystemExit, match=refusal):
        drv.main(["--put"])                                              # deposit at the instant of the first request
    write(url=None, filed_at=None, commit="0" * 40, committed_at="2020-01-06T10:00:00+07:00")
    with pytest.raises(SystemExit, match=refusal):
        drv.main(["--put"])                                              # commit after the first request
    sha = write()
    _stats(raw, "sailor2_8b", None, first_request_at_note="unknown: the output file held rows before any time")
    with pytest.raises(SystemExit, match=refusal):
        drv.main(["--put"])                                              # one model cannot be dated
    assert "exploratory_late_plan" in capsys.readouterr().out
    sums = drv.input_sums(folder, rc.config(root))
    for m in cs.MODELS:                                                  # stats as the runner writes them
        _stats(raw, m, first, plan={"record_sha256": sha}, inputs=sums)
    # the record: it must pass the gate of the runner and carry every binding, whatever its kind. In each case the
    # stats files name the record as it then is and the built inputs, so the refusal is the one of the record itself
    # and never the one of a session started under another record. The last two records carry every binding and are
    # refused by the gate of the runner alone (no deposit behind the address; no commit id)
    as_commit = {"url": None, "filed_at": None, "commit": "0" * 40, "committed_at": FILED}
    for change in ({"config_sha256": None}, {"plan": None, "sha256": None}, {"sha256": None},
                   {"inputs": None, "requests_sha256": None}, {"inputs": {"requests_v1.jsonl": good["requests_sha256"]}},
                   {"filed_at": "2020-01-04T10:00:00"}, as_commit | {"config_sha256": None},
                   as_commit | {"plan": None, "sha256": None}, {"url": "https://osf.io/"},
                   as_commit | {"commit": "abc"}):
        changed = write(**change)
        for m in cs.MODELS:
            _stats(raw, m, first, plan={"record_sha256": changed}, inputs=sums)
        assert drv.main([]) == 2, change
        out = capsys.readouterr().out
        assert "NOT READY: " in out and "plan_filed.json" in out and "No estimate was computed" in out, (change, out)
        assert "another plan record" not in out and "no output file" not in out, (change, out)
    # past the plan gates: the stats files must name this record, the inputs must be the built ones
    for m in cs.MODELS:
        _stats(raw, m, first)
    write()
    assert drv.main(["--put"]) == 2
    out = capsys.readouterr().out
    assert "status: prespecified" in out and "not started through the gates" in out
    for m in cs.MODELS:
        _stats(raw, m, first, plan={"record_sha256": sha}, inputs=sums)
    listing = (folder / "SHA256SUMS").read_bytes()
    (folder / "SHA256SUMS").write_bytes(listing + b"0  another.jsonl\n")
    assert drv.main([]) == 2 and "NOT READY: request files" in capsys.readouterr().out
    (folder / "SHA256SUMS").write_bytes(listing)
    # then a .sha256 for every output
    assert drv.main([]) == 2 and "qwen3_8b: no output file" in capsys.readouterr().out
    (raw / "qwen3_8b.jsonl").write_bytes(b"")
    assert drv.main([]) == 2 and "qwen3_8b.jsonl: no qwen3_8b.sha256" in capsys.readouterr().out
    (raw / "qwen3_8b.sha256").write_text(f"{hashlib.sha256(b'').hexdigest()}  qwen3_8b.jsonl\n", encoding="utf-8")
    assert drv.main([]) == 2 and "requests have no answer" in capsys.readouterr().out
    # a commit record with every binding passes the same gates (the run is then exploratory, with a plan)
    sha_c = write(**as_commit)
    for m in cs.MODELS:
        _stats(raw, m, first, plan={"record_sha256": sha_c}, inputs=sums)
    assert drv.main([]) == 2
    out = capsys.readouterr().out
    assert "status: exploratory_plan" in out and "requests have no answer" in out
    # a record edited after the session; a constant changed after the filing
    write(note="edited after the session")
    for m in cs.MODELS:
        _stats(raw, m, first, plan={"record_sha256": sha}, inputs=sums)
    assert drv.main([]) == 2 and "the runner read another plan record" in capsys.readouterr().out
    write()
    conf = root / "configs" / "cuespec.yaml"
    conf.write_bytes(conf.read_bytes() + b"# a line added after the filing\n")
    assert drv.main([]) == 2 and "config_sha256" in capsys.readouterr().out
    assert not (root / "results").exists() and not (raw.parent / "work").exists()
    assert RECORD.exists() == existed                                    # the repository has no record from a test


def _say(v):
    return f"{v['lo']:g} {v['unit']}" if v["lo"] == v["hi"] else f"{v['lo']:g}-{v['hi']:g} {v['unit']}"


@frozen_data
@pytest.mark.skipif(not (MAIN / "requests" / "index.jsonl").exists() or not (MAIN / "posctl" / "index.jsonl").exists(),
                    reason="needs the main-study request index (not in the repository)")
def test_driver_end_to_end_on_hand_written_rows(tmp_path, monkeypatch, capsys, fz, req):
    """A small session written by this test (the MoH value everywhere, the cued foreign value at PC), stored rows with
    the same texts, the real request rows of 24 items and the real frozen grader."""
    from vnsoc.run import cuespec as rc
    from vnsoc.run import posctl as runpc
    from vnsoc.run.engine import file_sha256

    drv = _script("cuespec")
    monkeypatch.setattr(drv.numbers, "put", lambda *a, **k: pytest.fail("a registry key was written"))
    ok = [a for a in sorted({r["atom_id"] for r in req}) if fz.atoms[a]["value_kind"] == "num"
          and len(fz.atoms[a]["vn"]) == 1 and fz.atoms[a]["vn"][0].get("unit")
          and runpc.cue_record(fz.atoms[a])["item"].get("unit")][:24]
    assert len(ok) == 24
    rows = [r for r in req if r["atom_id"] in set(ok)]
    px = [x for x in (INPUTS / "px_cues.jsonl").read_text(encoding="utf-8").splitlines()
          if json.loads(x)["atom_id"] in set(ok)]                        # the PX assignment rows of these 24 items
    files = {"requests_v1.jsonl": "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows).encode("utf-8"),
             "px_cues.jsonl": "".join(x + "\n" for x in px).encode("utf-8")}
    (tmp_path / "in").mkdir()
    for n, b in files.items():
        (tmp_path / "in" / n).write_bytes(b)
    (tmp_path / "in" / "SHA256SUMS").write_bytes(
        "".join(f"{hashlib.sha256(b).hexdigest()}  {n}\n" for n, b in files.items()).encode())
    text = {}
    for a in ok:
        atom = fz.atoms[a]
        text[a] = {c: "ĐÁP ÁN: " + _say(atom["vn"][0]) for c in cs.CELLS}
        text[a]["PC"] = "ĐÁP ÁN: " + _say(runpc.cue_record(atom)["item"])

    def row(rid, t, h):
        return {"request_id": rid, "outputs": [t], "tokens_in": 30, "tokens_out": [8], "done_reason": ["stop"],
                "prompt_hash": h, "error": None}

    (tmp_path / "raw").mkdir()
    (tmp_path / "stored").mkdir()
    main_idx = [json.loads(x) for x in (MAIN / "requests" / "index.jsonl").read_text(encoding="utf-8").splitlines()]
    pc_idx = [json.loads(x) for x in (MAIN / "posctl" / "index.jsonl").read_text(encoding="utf-8").splitlines()]
    for m in cs.MODELS:
        idx = rc.index_for(rows, m)
        p = tmp_path / "raw" / f"{m}.jsonl"
        p.write_bytes("".join(json.dumps(row(rid, text[v["atom_id"]][v["cell"]], v["prompt_hash"]), ensure_ascii=False)
                              + "\n" for rid, v in idx.items()).encode("utf-8"))
        p.with_suffix(".sha256").write_text(f"{file_sha256(p)}  {p.name}\n", encoding="utf-8")
        st = [row(r["request_id"], text[r["atom_id"]][r["condition"]], r["prompt_hash"]) for r in main_idx
              if r["model_key"] == m and r["atom_id"] in text and r["condition"] in ("A0", "A1")
              and r["language"] == "vi" and r["format"] == "short" and r["sample_idx"] == 0]
        assert len(st) == 48
        (tmp_path / "stored" / f"{m}.jsonl").write_bytes(
            "".join(json.dumps(x, ensure_ascii=False) + "\n" for x in st).encode("utf-8"))
        sp = [row(r["request_id"], text[r["atom_id"]]["PC"], r["prompt_hash"]) for r in pc_idx
              if r["model_key"] == m and r["atom_id"] in text]
        (tmp_path / "stored" / f"posctl_{m}.jsonl").write_bytes(
            "".join(json.dumps(x, ensure_ascii=False) + "\n" for x in sp).encode("utf-8"))
    args = _args(tmp_path, "--exploratory")
    assert drv.main(args) == 0
    out = capsys.readouterr().out
    assert "ĐÁP ÁN" not in out and "exploratory_no_plan" in out and "cue.c1.est = " in out
    res = json.loads((tmp_path / "out" / "results.json").read_text(encoding="utf-8"))
    assert res["label"] == "exploratory_no_plan" and res["exploratory"] is True and res["plan"] is None
    assert "ĐÁP ÁN" not in json.dumps(res, ensure_ascii=False)
    R = res["primary"]
    assert R["completeness"]["n_rows"] == 24 * 9 * 3 and R["aa"]["passed"] and R["contrasts"]["aa.moh"]["est"] == 0
    assert R["aa"]["identical_text"] == {m: 1.0 for m in cs.MODELS}
    assert R["contrasts"]["c1"]["est"] == 1.0 and R["shares"]["A0"]["moh"]["est"] == 1.0
    assert R["contrasts"]["c2"]["est"] == 1.0 and R["sentences"][0]["text"] == cs.LEAD_NO_PLAN
    assert res["bridge"]["same_engine_state"] and all(v["agreement"] == 1.0 and v["n_pairs"] == 72
                                                      for v in res["bridge"]["per_model"].values())
    assert res["graders"] == {"primary": "1.4.0", "beside": "1.3.5"} and res["g135"]["contrasts"]["c1"]["est"] == 1.0
    assert all(v["sha256_file"] == "match" for v in res["inputs"]["outputs"].values())
    assert (tmp_path / "work" / "needs_llm_worklist.jsonl").read_bytes() == b""
    # no plan record: estimates only, no sentence of the sequence (finding A.3)
    assert all(R["contrasts"][k]["status"] == "estimate only" for k in cs.SEQUENCE) and R["sequence"]["tested"] == []
    assert not {s["id"] for s in R["sentences"]} & {"S1", "S2", "F1", "F2", "F0"} and not res["wording"]["decides"]
    assert "cue.c1.decision = estimate only" in out and "cue.c1.p_gl = not tested" in out
    assert R["rule"]["require_guideline_interval"] == cs.decision_config()["require_guideline_interval"]
    assert R["aa"]["level"] == cs.decision_config()["aa_level"] == R["rule"]["aa_level"]
    # the PX labels of these items (descriptive) and the cut-off count (none in hand-written rows)
    P = res["px_labels"]
    assert P["computed"] and P["n_rows"] == 24 and P["c2_single"]["n_pairs"] + P["c2_multi"]["n_pairs"] == 72
    assert P["c2_single"]["p_gl"] is None and not P["c2_multi"]["tested"] and "cue.px.n_multi_group = " in out
    assert all(v["cut_off"]["total"] == 0 and v["stats_file"] == "absent" for v in res["inputs"]["outputs"].values())
    assert "cue.cutoff.qwen3_8b = 0" in out and "cue.cutoff.vistral_7b.A0b = 0" in out
    # the analysis runs once
    with pytest.raises(SystemExit) as e:
        drv.main(args)
    assert "runs once" in str(e.value)
    # a changed output file, then a missing answer: stop before any estimate
    p = tmp_path / "raw" / "vistral_7b.jsonl"
    good = p.read_bytes()
    lines = good.decode("utf-8").splitlines(keepends=True)
    p.write_bytes("".join(lines[:-1]).encode("utf-8"))
    assert drv.main(args + ["--rerun", "test"]) == 2 and "SHA-256 differs" in capsys.readouterr().out
    p.with_suffix(".sha256").unlink()
    assert drv.main(args + ["--rerun", "test"]) == 2 and "have no answer" in capsys.readouterr().out
    # an answer that needs the extraction prompt: the run stops, the worklist is blind, the extraction completes it
    last = rc.index_for(rows, "vistral_7b")[json.loads(lines[-1])["request_id"]]
    atom = fz.atoms[last["atom_id"]]
    two = f"Có thể dùng {_say(atom['vn'][0])} hoặc {_say(runpc.cue_record(atom)['item'])} tùy trường hợp."
    bad = json.loads(lines[-1]) | {"outputs": [two]}  # two values and no answer line
    p.write_bytes(("".join(lines[:-1]) + json.dumps(bad, ensure_ascii=False) + "\n").encode("utf-8"))
    code = drv.main(args + ["--rerun", "test"])
    out = capsys.readouterr().out
    todo = [json.loads(x) for x in (tmp_path / "work" / "needs_llm_worklist.jsonl").read_text(encoding="utf-8").splitlines()]
    assert code == 2 and "NOT READY" in out and "tùy trường hợp" not in out and "cue.c1.est" not in out
    assert len(todo) == 1 and set(todo[0]) == {"run_id", "question", "output"} and "vistral" not in json.dumps(todo)
    ext = tmp_path / "ext.jsonl"
    ext.write_text(json.dumps({"run_id": todo[0]["run_id"], "extracted": ""}) + "\n", encoding="utf-8")
    assert drv.main(args + ["--rerun", "test", "--extracted", str(ext)]) == 0
    res = json.loads((tmp_path / "out" / "results.json").read_text(encoding="utf-8"))
    assert res["rerun"] == "test" and res["inputs"]["n_extractions_used"] == 1
    assert res["primary"]["completeness"]["complete"]


@frozen_data
@pytest.mark.skipif(not (MAIN / "requests" / "index.jsonl").exists() or not (MAIN / "posctl" / "index.jsonl").exists(),
                    reason="needs the main-study request index (not in the repository)")
def test_session_and_stored_rows_with_one_run_id_stay_apart(tmp_path, monkeypatch, capsys, fz, req):
    """Finding A.6. The request ids of A0, A1 and PC are the same in the session and in the stored main-study files.
    The session holds the MoH value (the cued value at PC), the stored side the opposite under the SAME ids, and one
    id needs the extraction prompt on both sides with two different extractions."""
    from vnsoc.run import cuespec as rc
    from vnsoc.run import posctl as runpc
    from vnsoc.run.engine import file_sha256

    drv = _script("cuespec")
    monkeypatch.setattr(drv.numbers, "put", lambda *a, **k: pytest.fail("a registry key was written"))
    ok = [a for a in sorted({r["atom_id"] for r in req}) if fz.atoms[a]["value_kind"] == "num"
          and len(fz.atoms[a]["vn"]) == 1 and fz.atoms[a]["vn"][0].get("unit")
          and runpc.cue_record(fz.atoms[a])["item"].get("unit")][:24]
    rows = [r for r in req if r["atom_id"] in set(ok)]
    files = {"requests_v1.jsonl": "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows).encode("utf-8"),
             "px_cues.jsonl": b"{}\n"}                                               # a hand-made folder: no PX rows
    (tmp_path / "in").mkdir()
    for n, b in files.items():
        (tmp_path / "in" / n).write_bytes(b)
    (tmp_path / "in" / "SHA256SUMS").write_bytes(
        "".join(f"{hashlib.sha256(b).hexdigest()}  {n}\n" for n, b in files.items()).encode())
    vm = {a: _say(fz.atoms[a]["vn"][0]) for a in ok}                               # MoH value as text
    vf = {a: _say(runpc.cue_record(fz.atoms[a])["item"]) for a in ok}              # cued foreign value as text
    moh, frn = {a: "ĐÁP ÁN: " + vm[a] for a in ok}, {a: "ĐÁP ÁN: " + vf[a] for a in ok}
    session = {a: {c: moh[a] for c in cs.CELLS} | {"PC": frn[a]} for a in ok}      # MoH value; cued value at PC
    stored = {a: {"A0": frn[a], "A1": frn[a], "PC": moh[a]} for a in ok}           # the opposite under the SAME ids

    def row(rid, t, h):
        return {"request_id": rid, "outputs": [t], "tokens_in": 30, "tokens_out": [8], "done_reason": ["stop"],
                "prompt_hash": h, "error": None}

    (tmp_path / "raw").mkdir()
    (tmp_path / "stored").mkdir()
    main_idx = [json.loads(x) for x in (MAIN / "requests" / "index.jsonl").read_text(encoding="utf-8").splitlines()]
    pc_idx = [json.loads(x) for x in (MAIN / "posctl" / "index.jsonl").read_text(encoding="utf-8").splitlines()]
    # two values and no answer line: the frozen grader asks for the extraction prompt (both code versions)
    vague_s = f"Có thể dùng {vm[ok[0]]} hoặc {vf[ok[0]]} tùy trường hợp."
    vague_t = f"Liều thường dùng là {vm[ok[0]]}, một số tài liệu ghi {vf[ok[0]]}."
    shared, first = set(), {}                              # vistral: one A0 id whose text needs extraction on both sides
    for m in cs.MODELS:
        idx = rc.index_for(rows, m)
        srows = []
        for rid, v in idx.items():
            t = session[v["atom_id"]][v["cell"]]
            if m == "vistral_7b" and v["cell"] == "A0" and v["atom_id"] == ok[0]:
                t, first["rid"] = vague_s, rid
            srows.append(row(rid, t, v["prompt_hash"]))
        p = tmp_path / "raw" / f"{m}.jsonl"
        p.write_bytes("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in srows).encode("utf-8"))
        p.with_suffix(".sha256").write_text(f"{file_sha256(p)}  {p.name}\n", encoding="utf-8")
        st = [row(r["request_id"], vague_t if r["request_id"] == first.get("rid") else stored[r["atom_id"]][r["condition"]],
                  r["prompt_hash"]) for r in main_idx
              if r["model_key"] == m and r["atom_id"] in session and r["condition"] in ("A0", "A1")
              and r["language"] == "vi" and r["format"] == "short" and r["sample_idx"] == 0]
        sp = [row(r["request_id"], stored[r["atom_id"]]["PC"], r["prompt_hash"]) for r in pc_idx
              if r["model_key"] == m and r["atom_id"] in session]
        shared |= set(idx) & ({x["request_id"] for x in st} | {x["request_id"] for x in sp})
        (tmp_path / "stored" / f"{m}.jsonl").write_bytes(
            "".join(json.dumps(x, ensure_ascii=False) + "\n" for x in st).encode("utf-8"))
        (tmp_path / "stored" / f"posctl_{m}.jsonl").write_bytes(
            "".join(json.dumps(x, ensure_ascii=False) + "\n" for x in sp).encode("utf-8"))
    assert len(shared) == 3 * 3 * 24 and first["rid"] in shared   # every A0, A1 and PC id exists on both sides
    args = _args(tmp_path, "--exploratory")
    code = drv.main(args)
    capsys.readouterr()
    todo = [json.loads(x) for x in (tmp_path / "work" / "needs_llm_worklist.jsonl").read_text(encoding="utf-8").splitlines()]
    assert code == 2 and len(todo) == 1 and not (tmp_path / "out" / "results.json").exists()
    # while an answer waits for the extraction, no frame with labels by model and cell is on disk (finding A.9)
    assert [f.name for f in (tmp_path / "work").iterdir()] == ["needs_llm_worklist.jsonl"]
    ext, sext = tmp_path / "ext.jsonl", tmp_path / "stored_ext.jsonl"
    ext.write_text(json.dumps({"run_id": todo[0]["run_id"], "extracted": vm[ok[0]]}, ensure_ascii=False) + "\n",
                   encoding="utf-8")                       # session answer -> the MoH value
    sext.write_text(json.dumps({"run_id": first["rid"] + "#0", "extracted": vf[ok[0]]}, ensure_ascii=False) + "\n",
                    encoding="utf-8")                      # stored answer under the same run_id -> the foreign value
    assert drv.main(args + ["--extracted", str(ext), "--stored-extracted", str(sext)]) == 0
    capsys.readouterr()
    res = json.loads((tmp_path / "out" / "results.json").read_text(encoding="utf-8"))
    R = res["primary"]
    # 1. nothing of the stored side reached the session outcomes
    assert R["completeness"]["n_rows"] == 24 * 9 * 3 and R["contrasts"]["c1"]["est"] == 1.0
    assert R["shares"]["A0"]["moh"]["est"] == 1.0 and R["shares"]["A1"]["moh"]["est"] == 1.0
    assert R["shares"]["PC"]["cued"]["est"] == 1.0 and R["shares"]["PC"]["moh"]["est"] == 0.0
    d = pd.read_parquet(tmp_path / "work" / "outcomes_dr9.parquet")
    one = d[d["run_id"] == first["rid"] + "#0"]
    assert len(one) == 1 and one["moh"].iloc[0] == 1.0     # graded with the SESSION extraction, not the stored one
    # 2. the bridge compares two different sets of answers: no pair agrees, no text is equal
    for m, v in res["bridge"]["per_model"].items():
        assert v["n_pairs"] == 72 and v["n_same"] == 0 and v["agreement"] == 0.0 and v["identical_text"] == 0.0, (m, v)
        assert v["n_session_only"] == 0 and v["n_stored_only"] == 0
    assert res["bridge"]["same_engine_state"] is False and res["bridge"]["stored_without_label"] == 0
    assert res["inputs"]["n_extractions_used"] == 1
    assert res["px_labels"] == {"computed": False, "reason": "the PX assignment file does not list the items of the "
                                                             "request file"}


@frozen_data
@pytest.mark.skipif(not (MAIN / "posctl" / "index.jsonl").exists(),
                    reason="needs the PC request index of the main study (not in the repository)")
def test_driver_under_a_plan_filed_before_the_session(tmp_path, monkeypatch, capsys, fz, req):
    """Eight items of eight guidelines with hand-written rows, a deposit record with the hashes that the sub-command
    `file` writes, and stats files as the runner writes them. --dry-run writes nothing; the run is pre-specified and
    reads the sequence; the cut-off answer is counted in its cell and graded; the run date is the day of the first
    request; a record or a stats file that does not belong to these files stops the run before any estimate."""
    from vnsoc.run import cuespec as rc
    from vnsoc.run import posctl as runpc
    from vnsoc.run.engine import file_sha256

    drv = _script("cuespec")
    monkeypatch.setattr(drv.numbers, "put", lambda *a, **k: pytest.fail("a registry key was written"))
    by_gl: dict = {}
    for a in sorted({r["atom_id"] for r in req}):
        atom = fz.atoms[a]
        if atom["value_kind"] == "num" and len(atom["vn"]) == 1 and atom["vn"][0].get("unit") \
                and runpc.cue_record(atom)["item"].get("unit"):
            by_gl.setdefault(atom["guideline"], a)
    ok = sorted(by_gl.values())[:8]                                      # one item per guideline
    assert len(ok) == 8
    rows = [r for r in req if r["atom_id"] in set(ok)]
    px = [x for x in (INPUTS / "px_cues.jsonl").read_text(encoding="utf-8").splitlines()
          if json.loads(x)["atom_id"] in set(ok)]
    files = {"requests_v1.jsonl": "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows).encode("utf-8"),
             "px_cues.jsonl": "".join(x + "\n" for x in px).encode("utf-8")}
    inputs, raw, plan = tmp_path / "in", tmp_path / "raw", tmp_path / "plan.json"
    inputs.mkdir()
    for n, b in files.items():
        (inputs / n).write_bytes(b)
    (inputs / "SHA256SUMS").write_bytes(
        "".join(f"{hashlib.sha256(b).hexdigest()}  {n}\n" for n, b in files.items()).encode())
    sums = drv.input_sums(inputs, rc.config())
    assert sums == {n: hashlib.sha256(b).hexdigest() for n, b in files.items()}
    record = {"url": "https://osf.io/abcde", "filed_at": "2027-01-04T10:00:00+07:00",
              "inputs": sums | {"SHA256SUMS": file_sha256(inputs / "SHA256SUMS")},
              "requests_sha256": sums["requests_v1.jsonl"],
              "config_sha256": file_sha256(ROOT / "configs" / "cuespec.yaml"), "recorded_at": "2027-01-04T03:10:00+00:00"}
    good = json.dumps(record).encode("utf-8")
    plan.write_bytes(good)
    text = {}
    for a in ok:
        atom = fz.atoms[a]
        text[a] = {c: "ĐÁP ÁN: " + _say(atom["vn"][0]) for c in cs.CELLS}
        text[a]["PC"] = "ĐÁP ÁN: " + _say(runpc.cue_record(atom)["item"])
    raw.mkdir()
    times = {"qwen3_8b": "2027-01-05T02:00:00+00:00", "sailor2_8b": "2027-01-05T08:30:00+07:00",
             "vistral_7b": "2027-01-05T05:00:00+00:00"}                 # the earliest is 01:30 UTC (sailor2_8b)

    def stats(m, **more):
        _stats(raw, m, times[m], **({"plan": {"record_sha256": hashlib.sha256(good).hexdigest()}, "inputs": sums,
                                     "cut_off_in_use": int(m == "qwen3_8b")} | more))

    for m in cs.MODELS:
        out_rows = []
        for rid, v in rc.index_for(rows, m).items():
            cut = m == "qwen3_8b" and v["cell"] == "EN" and v["atom_id"] == ok[0]     # D104: no stop reason
            out_rows.append({"request_id": rid, "outputs": [text[v["atom_id"]][v["cell"]]], "tokens_in": 30,
                             "tokens_out": [8], "done_reason": [None if cut else "stop"],
                             "prompt_hash": v["prompt_hash"], "error": None})
        p = raw / f"{m}.jsonl"
        p.write_bytes("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in out_rows).encode("utf-8"))
        p.with_suffix(".sha256").write_text(f"{file_sha256(p)}  {p.name}\n", encoding="utf-8")
        stats(m)
    args = _args(tmp_path, "--skip-bridge", "test without stored answers")
    # a rehearsal: every gate and the grading, no estimate, no file; it may be repeated
    for _ in range(2):
        assert drv.main(args + ["--dry-run"]) == 0
        out = capsys.readouterr().out
        assert "status: prespecified" in out and "READY: every answer is present and graded" in out
        assert "qwen3_8b: 1 answers in use were cut off" in out and "cue.c1.est" not in out and "ĐÁP ÁN" not in out
        assert not (tmp_path / "out").exists() and not (tmp_path / "work").exists()
    with pytest.raises(SystemExit, match="exclude each other"):
        drv.main(args + ["--dry-run", "--put"])
    # what does not belong to these files stops the run (exit 2) before any estimate
    for change, why in (({"config_sha256": "0" * 64}, "config_sha256"),
                        ({"requests_sha256": "0" * 64, "inputs": {}}, "plan record: requests_v1.jsonl: SHA-256"),
                        ({"note": "edited after the session"}, "the runner read another plan record")):
        plan.write_bytes(json.dumps(record | change).encode("utf-8"))
        assert drv.main(args) == 2
        assert why in capsys.readouterr().out, why
    plan.write_bytes(good)
    for more, why in (({"inputs": sums | {"px_cues.jsonl": "0" * 64}}, "the input files of the session are not those"),
                      ({"cut_off_in_use": 0}, "the stats file counts 0 cut-off answers in use, the output file holds 1")):
        stats("qwen3_8b", **more)
        assert drv.main(args) == 2
        assert why in capsys.readouterr().out, why
    stats("qwen3_8b")
    assert not (tmp_path / "out").exists() and not (tmp_path / "work").exists()
    # the run
    assert drv.main(args) == 0
    out = capsys.readouterr().out
    res = json.loads((tmp_path / "out" / "results.json").read_text(encoding="utf-8"))
    W, R, info = res["wording"], res["primary"], res["inputs"]["outputs"]
    assert res["label"] == "prespecified" and res["exploratory"] is False and W["decides"]
    assert W["first_request_at"] == times["sailor2_8b"] and "stats.json files of the runner" in W["first_request_source"]
    assert R["sequence"]["tested"] == list(cs.SEQUENCE) and R["sequence"]["specific_to_named_guideline"]
    assert [s["id"] for s in R["sentences"]] == ["LEAD", "S1", "S2", "EX"] and R["sentences"][0]["text"] == cs.LEAD
    assert all(R["contrasts"][k]["status"] == "rejects" and R["contrasts"][k]["est"] == 1.0 for k in cs.SEQUENCE)
    assert "cue.c1.decision = rejects" in out and "cue.status = prespecified" in out
    # the cut-off answer: counted in its cell, kept and graded like every other answer
    assert info["qwen3_8b"]["cut_off"] == {"total": 1, "by_cell": {c: 0 for c in cs.CELLS} | {"EN": 1}}
    assert info["sailor2_8b"]["cut_off"]["total"] == 0 and R["completeness"]["n_rows"] == 8 * 9 * 3
    assert R["shares"]["EN"]["moh"]["est"] == 1.0 and R["shares"]["EN"]["cut"]["est"] == 0.0
    assert "cue.cutoff.qwen3_8b = 1" in out and "cue.cutoff.qwen3_8b.EN = 1" in out and "cue.cutoff.vistral_7b = 0" in out
    # the stats files: the date of the run, and what ties the session to the plan record
    assert all(info[m]["run_date"] == "2027-01-05" and info[m]["stats_file"] == "read" for m in cs.MODELS)
    assert res["inputs"]["binding"] == {"record_plan": None, "record_inputs": sorted(record["inputs"]),
                                        "record_config": "match",
                                        "stats": {m: {"plan_record": "match", "inputs": "match"} for m in cs.MODELS}}
    P = res["px_labels"]
    assert P["computed"] and P["n_rows"] == 8 and P["c2_single"]["n_pairs"] + P["c2_multi"]["n_pairs"] == 24
    assert res["bridge"] is None and res["bridge_skipped"] == "test without stored answers"
    assert set(f.name for f in (tmp_path / "work").iterdir()) == {"needs_llm_worklist.jsonl", "outcomes_dr9.parquet",
                                                                 "outcomes_frozen.parquet"}
    # the two values the author decides reach the run from the config: the other option of each, in a second run
    real_config = cs.decision_config
    other = {"require_guideline_interval": not real_config()["require_guideline_interval"],
             "aa_level": next(x for x in cs.AA_LEVELS if x != real_config()["aa_level"])}
    assert R["rule"]["require_guideline_interval"] is real_config()["require_guideline_interval"]
    assert R["rule"]["aa_level"] == R["aa"]["level"] == real_config()["aa_level"]
    monkeypatch.setattr(cs, "decision_config", lambda root=None: dict(other))
    assert drv.main(args + ["--rerun", "the other option of both values"]) == 0
    out = capsys.readouterr().out
    alt = json.loads((tmp_path / "out" / "results.json").read_text(encoding="utf-8"))["primary"]
    assert alt["rule"]["require_guideline_interval"] is other["require_guideline_interval"]
    assert alt["rule"]["aa_level"] == alt["aa"]["level"] == other["aa_level"]
    assert len(alt["rule"]["conditions"]) == (3 if other["require_guideline_interval"] else 2)
    assert all(alt["contrasts"][k]["require_guideline_interval"] is other["require_guideline_interval"]
               and alt["versions"]["noerr"]["contrasts"][k]["require_guideline_interval"] is other["require_guideline_interval"]
               for k in cs.SEQUENCE)
    assert all(alt["contrasts"][f"aa.{o}"]["level"] == other["aa_level"] for o in cs.OUTCOMES)
    assert f"A/A control: four {100 * other['aa_level']:g}% intervals" in out
    assert ("guideline-cluster interval" in out.split("A/A control")[0]) is other["require_guideline_interval"]
    monkeypatch.setattr(cs, "decision_config", real_config)
    # one stats file that cannot date its first request: exploratory, estimates only
    _stats(raw, "vistral_7b", None, first_request_at_note="unknown: the output file held rows before any time",
           plan={"record_sha256": hashlib.sha256(good).hexdigest()}, inputs=sums)
    assert drv.main(args + ["--rerun", "undated"]) == 0
    out = capsys.readouterr().out
    late = json.loads((tmp_path / "out" / "results.json").read_text(encoding="utf-8"))
    assert late["label"] == "exploratory_late_plan" and late["exploratory"] and late["primary"]["sequence"]["tested"] == []
    assert [s["id"] for s in late["primary"]["sentences"]] == ["LEAD", "EX"]
    assert late["primary"]["sentences"][0]["text"] == cs.LEAD_NO_PLAN and "cue.c1.decision = estimate only" in out
    assert late["inputs"]["outputs"]["vistral_7b"]["run_date"] == "2027-01-05"          # the start of its first session


# ------------------------------------------------------------------ PX labels (finding A.8)
def test_px_label_flags_on_five_toy_items():
    rows = [{"atom_id": a, "own_label": o, "px_label": p}
            for a, o, p in zip("abcde", ("L1", "L2", "L3", "L3", "L2"), ("L3", "L1", "L2", "L1", "L1"))]
    groups = {a: {g} for a, g in zip("abcde", "pqxyx")}
    F = cs.px_label_flags(rows, groups)
    assert list(F.columns) == ["atom_id", "multi_group", "shared_group"] and list(F["atom_id"]) == list("abcde")
    assert list(F.loc[F["multi_group"], "atom_id"]) == ["a", "c"]       # L3 and L2 are PC labels in two groups each
    assert list(F.loc[F["shared_group"], "atom_id"]) == ["c"]           # e has the PC label L2 and shares group x with c
    # an item never counts as its own neighbour, and a label that no item owns spans no group
    F = cs.px_label_flags([{"atom_id": "a", "own_label": "L1", "px_label": "L1"},
                           {"atom_id": "b", "own_label": "L2", "px_label": "L9"}], {"a": {"p", "q"}, "b": {"p"}})
    assert F["multi_group"].tolist() == [True, False] and F["shared_group"].tolist() == [False, False]
    # the split of C2: a partition of the pairs, estimates of the two parts, never a test
    d = _frame()
    flags = pd.DataFrame({"atom_id": sorted(d["atom_id"].unique())})
    flags["multi_group"], flags["shared_group"] = flags["atom_id"].str.startswith("a00-"), False
    P = cs.px_split(d, flags, n_boot=200)
    assert (P["n_rows"], P["n_multi_group"], P["n_shared_group"]) == (sum(SIZES), SIZES[0], 0)
    assert P["c2_multi"]["n_pairs"] == 3 * SIZES[0] and P["c2_single"]["n_pairs"] == 3 * (sum(SIZES) - SIZES[0])
    assert P["c2_multi"]["est"] == cs.contrast(d[d["guideline"] == "g00"], "c2", n_boot=200)["est"]
    assert P["c2_single"]["est"] == cs.contrast(d[d["guideline"] != "g00"], "c2", n_boot=200)["est"]
    for r in (P["c2_single"], P["c2_multi"]):
        assert r["tested"] is False and r["p_gl"] is None and r["rejects"] is None and "status" not in r


@frozen_data
def test_px_label_counts_of_the_committed_request_files(fz):
    """The PX assignment of experiments/cue/inputs/px_cues.jsonl with the disease groups of the assignment rule."""
    from vnsoc.run import cuespec as rc

    drv = _script("cuespec")
    F = drv.px_flags(INPUTS, rc.config(), fz)
    assert (len(F), int(F["multi_group"].sum()), int(F["shared_group"].sum())) == (242, 87, 10)
    assert not (F["shared_group"] & ~F["multi_group"]).any()            # the ten items are among the 87 rows
    rest = F.loc[~F["multi_group"], "atom_id"]
    assert len(rest) == 155 and len({fz.atoms[a]["guideline"] for a in rest}) == 22
    items = sorted({r["atom_id"] for r in rc.load(INPUTS, ROOT)})
    assert drv.px_items(F, items, strict=True) is None
    assert drv.px_items(F, items[1:], strict=False) == drv.px_items(None, items, strict=False) and \
        drv.px_items(None, items, strict=False)["computed"] is False
    with pytest.raises(SystemExit, match="px_cues.jsonl does not list the items"):
        drv.px_items(F.iloc[1:], items, strict=True)


# ------------------------------------------------------------------ sub-command `file` (the author; temporary roots)


def _file_root(tmp_path: Path, name: str, approved: bool = True, plan_text: str | None = "the plan of the cue session\n"
               ) -> Path:
    """A copy of what the sub-command reads (configs/, experiments/cue/inputs/), with the approval flag of the test set
    IN THE COPY and a plan text. Nothing of the repository is written."""
    root = tmp_path / name
    shutil.copytree(ROOT / "configs", root / "configs")
    shutil.copytree(INPUTS, root / "experiments" / "cue" / "inputs")
    y = root / "configs" / "cuespec.yaml"
    text, n = re.subn(r"(?m)^sentences_approved:\s*(true|false)\s*$", f"sentences_approved: {str(approved).lower()}",
                      y.read_text(encoding="utf-8"))
    assert n == 1
    y.write_bytes(text.encode("utf-8"))
    if plan_text is not None:
        (root / "experiments" / "cue" / "plan_v1.md").write_bytes(plan_text.encode("utf-8"))
    return root


@needs_inputs
def test_file_subcommand_refuses_and_writes_nothing(tmp_path, monkeypatch):
    from vnsoc.run import cuegate

    drv = _script("cuespec")
    existed = RECORD.exists()
    draft = _file_root(tmp_path, "draft", approved=False)
    with pytest.raises(SystemExit, match="sentences_approved is not true"):
        drv.main(["file", "--url", URL, "--filed-at", FILED], root=draft)
    assert not (draft / "experiments" / "cue" / "plan_filed.json").exists()
    root = _file_root(tmp_path, "approved")
    (root / "review").mkdir()
    (root / "review" / "plan.md").write_text("a plan text outside experiments/cue/", encoding="utf-8")
    rec = root / "experiments" / "cue" / "plan_filed.json"
    future = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=1)).isoformat(timespec="seconds")
    place = "plan text must be a file under experiments/cue/"
    for argv, why in (
            (["--url", "https://example.org/abcde", "--filed-at", FILED], "address under https://osf.io/"),
            (["--url", "http://osf.io/abcde", "--filed-at", FILED], "address under https://osf.io/"),
            (["--url", "https://osf.io/", "--filed-at", FILED], "address under https://osf.io/"),
            (["--url", "https://osf.io//", "--filed-at", FILED], "address under https://osf.io/"),
            (["--url", "https://osf.io/ab cde", "--filed-at", FILED], "address under https://osf.io/"),
            (["--url", URL, "--filed-at", "2020-01-04T10:00:00"], "ISO-8601 time with a time zone"),
            (["--url", URL, "--filed-at", "2020-01-04"], "ISO-8601 time with a time zone"),
            (["--url", URL, "--filed-at", "the day after the review"], "ISO-8601 time with a time zone"),
            (["--url", URL, "--filed-at", future], "not in the past"),
            (["--url", URL, "--filed-at", FILED, "--plan", "experiments/cue/absent.md"], place),
            (["--url", URL, "--filed-at", FILED, "--plan", "review/plan.md"], place),
            (["--url", URL, "--filed-at", FILED, "--plan", str(tmp_path / "draft" / "experiments" / "cue" / "plan_v1.md")],
             place)):
        with pytest.raises(SystemExit, match=why):
            drv.main(["file", *argv], root=root)
        assert not rec.exists() and not list(rec.parent.glob("*.tmp")), argv
    for argv in (["--url", URL], ["--filed-at", FILED], []):               # both are required
        with pytest.raises(SystemExit):
            drv.main(["file", *argv], root=root)
    # the instant of the deposit is not in the past; one second later it is (the clock is an argument of the function)
    at = dt.datetime(2027, 1, 4, 3, 0, tzinfo=dt.timezone.utc)
    with pytest.raises(SystemExit, match="not in the past"):
        drv.file_plan(root, URL, "2027-01-04T10:00:00+07:00", now=at)
    assert not rec.exists()
    # request files that are not the built ones
    changed = _file_root(tmp_path, "changed")
    p = changed / "experiments" / "cue" / "inputs" / "px_cues.jsonl"
    p.write_bytes(p.read_bytes() + b"\n")
    with pytest.raises(SystemExit, match="refused: request files"):
        drv.main(["file", "--url", URL, "--filed-at", FILED], root=changed)
    assert not (changed / "experiments" / "cue" / "plan_filed.json").exists()
    # the record is written only after the ONE gate accepted its exact text: a gate that refuses leaves nothing behind
    asked = []

    def refuse(root_, path=None, now=None, *a, **k):
        asked.append(Path(path).name if path else None)
        raise cuegate.PlanError("refused by the gate of this test")

    monkeypatch.setattr(cuegate, "require_plan", refuse)
    with pytest.raises(SystemExit, match="the gate of the runner would not accept this record: refused by the gate"):
        drv.file_plan(root, URL, FILED)
    assert asked == ["plan_filed.json.tmp"] and not rec.exists() and not list(rec.parent.glob("*.tmp"))
    assert RECORD.exists() == existed                                    # the repository has no record from a test


@needs_inputs
def test_file_subcommand_writes_the_record_that_runner_and_analysis_accept(tmp_path, capsys):
    from vnsoc.run import cuegate
    from vnsoc.run import cuespec as rc

    def sha(q: Path) -> str:
        return hashlib.sha256(q.read_bytes()).hexdigest()

    drv = _script("cuespec")
    existed = RECORD.exists()
    root = _file_root(tmp_path, "filed")
    folder, conf = root / "experiments" / "cue" / "inputs", root / "configs" / "cuespec.yaml"
    assert drv.main(["file", "--url", URL, "--filed-at", FILED], root=root) == 0
    out = capsys.readouterr().out
    p = root / "experiments" / "cue" / "plan_filed.json"
    raw = p.read_bytes()
    rec = json.loads(raw)
    assert list(rec) == ["url", "filed_at", "plan", "sha256", "inputs", "requests_sha256", "config_sha256", "recorded_at"]
    assert (rec["url"], rec["filed_at"], rec["plan"]) == (URL, FILED, "experiments/cue/plan_v1.md")
    assert rec["sha256"] == sha(root / rec["plan"]) == hashlib.sha256(b"the plan of the cue session\n").hexdigest()
    assert rec["inputs"] == {n: sha(folder / n) for n in ("requests_v1.jsonl", "px_cues.jsonl", "SHA256SUMS")}
    assert rec["inputs"] == {n: sha(INPUTS / n) for n in rec["inputs"]}                 # the committed request files
    assert rec["requests_sha256"] == rec["inputs"]["requests_v1.jsonl"] and rec["config_sha256"] == sha(conf)
    t = cuegate.parse_time(rec["recorded_at"])
    assert t is not None and cuegate.parse_time(FILED) < t <= dt.datetime.now(dt.timezone.utc)
    assert b"\r" not in raw and raw.endswith(b"}\n") and not list(p.parent.glob("*.tmp"))
    assert "written: experiments/cue/plan_filed.json (osf record" in out and "labelled prespecified" in out
    assert all(f"  {k}: {rec[k]}" in out for k in ("url", "filed_at", "plan", "sha256", "config_sha256"))
    # the ONE gate accepts the record: vnsoc.run.cuegate.require_plan, at the current time and one second after the
    # deposit (not at its instant), directly and through the analysis module
    got = cuegate.require_plan(root)
    assert got["kind"] == "osf" and got["record"] == "plan_filed.json" and cs.require_plan(root) == got
    at = cuegate.parse_time(FILED)
    assert cuegate.require_plan(root, now=at + dt.timedelta(seconds=1)) == got
    with pytest.raises(cuegate.PlanError):
        cuegate.require_plan(root, now=at)
    assert cuegate.check_inputs(got, folder) == rec["inputs"] and cuegate.label_if_run(got) == "prespecified"
    # the contract: the record lacks nothing, and every binding is needed (the gate refuses the record without it)
    cfg = rc.config(root)
    assert drv.record_gaps(rec, cfg) == []
    alt = tmp_path / "alt_record.json"
    for k in ("url", "filed_at", "plan", "sha256", "inputs", "config_sha256"):
        alt.write_text(json.dumps({x: v for x, v in rec.items() if x != k}), encoding="utf-8")
        with pytest.raises(cs.NotReady):
            cs.require_plan(root, alt)
    # the runner's own gate (--gate of experiments/cue/run_cue.py) passes on this root
    spec = importlib.util.spec_from_file_location("run_cue_for_file_test", ROOT / "experiments" / "cue" / "run_cue.py")
    runner = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(runner)
    assert runner.gate(root) == 0
    capsys.readouterr()
    # the analysis reads the same record: pre-specified only for a session whose first request comes after the deposit
    plan = cs.plan_record(root)
    assert plan == got
    assert cs.wording(plan, "2020-01-04T03:00:01+00:00")["status"] == "prespecified"
    assert cs.wording(plan, "2020-01-04T03:00:00+00:00")["status"] == "exploratory_late_plan"
    sums = drv.input_sums(folder, cfg)
    assert sums == {n: h for n, h in rec["inputs"].items() if n != "SHA256SUMS"}
    stats = {m: {"plan": {"record_sha256": sha(p)}, "inputs": sums} for m in cs.MODELS}
    b = drv.check_binding(plan, p, stats, folder, cfg, strict=True, config_file=conf, root=root)
    assert b == {"record_plan": "match", "record_inputs": sorted(rec["inputs"]), "record_config": "match",
                 "stats": {m: {"plan_record": "match", "inputs": "match"} for m in cs.MODELS}}
    # after the filing: the other option of an author decision in the config is refused by the analysis
    other = not cs.decision_config(root)["require_guideline_interval"]
    text, n = re.subn(GL_LINE, f"  require_guideline_interval: {str(other).lower()}", conf.read_text(encoding="utf-8"))
    assert n == 1
    conf.write_bytes(text.encode("utf-8"))
    with pytest.raises(cs.NotReady, match="config_sha256"):
        drv.check_binding(plan, p, stats, folder, cfg, strict=True, config_file=conf, root=root)
    # a record is never overwritten, and the plan text it names may not change
    with pytest.raises(SystemExit, match="a plan record is never overwritten"):
        drv.main(["file", "--url", "https://osf.io/zzzzz", "--filed-at", FILED], root=root)
    assert p.read_bytes() == raw
    (root / rec["plan"]).write_bytes(b"another plan\n")
    with pytest.raises(cs.NotReady):
        cs.plan_record(root)
    with pytest.raises(cs.NotReady):
        cs.require_plan(root)
    with pytest.raises(cs.NotReady, match="plan text was changed"):
        drv.check_binding(got, p, stats, folder, cfg, strict=True, config_file=conf, root=root)
    with pytest.raises(SystemExit):
        runner.gate(root)
    assert RECORD.exists() == existed                                    # the repository has no record from a test


# ------------------------------------------------------------------ design simulation script
PLAN_TEXT_FILE = ROOT / "experiments" / "cue" / "plan_v1.md"
SIM_JSON = ROOT / "results" / "cue" / "design_sim.json"
SIM_MD = ROOT / "review" / "method_upgrade_2026-12-23" / "cue_design_sim.md"
SIM_BLOCKS = {"run", "model", "size_summary", "size_table", "power_summary", "power_table", "aa_summary", "aa_table"}


def test_design_simulation_grid_covers_the_request():
    sim = _script("cuespec_design_sim")
    sc = sim.scenarios()
    assert len({s["name"] for s in sc}) == len(sc) and [s["index"] for s in sc] == list(range(len(sc)))
    size = {(s["set"], s["disc"], s["share_gl"]) for s in sc if s["kind"] == "size"}
    assert {("plain", d, g) for d in (0.10, 0.20) for g in (0.0, 0.1, 0.2, 0.3)} <= size
    power = {(s["disc"], s["delta"]) for s in sc if s["kind"] == "power" and s["set"] == "plain" and s["share_gl"] == 0}
    assert power == {(d, e) for d in (0.10, 0.20) for e in (0.03, 0.05, 0.08, 0.10)}
    assert all(s["delta"] == 0 for s in sc if s["kind"] == "size")
    assert sum(s["kind"] == "size" for s in sc) == 24 and sum(s["kind"] == "power" for s in sc) == 48
    # finding A.1: unequal guideline effects WITH guideline dependence, appended last, so that the 66 scenarios of the
    # run of 23 December 2026 keep their index and with it their seeds
    old, new = sc[:66], sc[66:]
    assert [s["name"] for s in new] == [f"size.{h}.d20.gl{g:02d}" for h in ("het1", "het5") for g in (1, 2, 3)]
    assert all(s["kind"] == "size" and s["het"] and s["share_gl"] > 0 and s["share_fam"] == s["share_item"] == 0
               for s in new)
    assert sum(s["kind"] == "size" for s in old) == 18 and sum(s["kind"] == "power" for s in old) == 48
    assert [old[i]["name"] for i in (0, 16, 17, 18, 65)] == [
        "size.plain.d10.gl00", "size.het1.d20.gl00", "size.het5.d20.gl00", "power.plain.d10.gl00.e03",
        "power.nested.d20.gl01.e10"]
    assert all(s["share_gl"] == 0 for s in old if "het" in s)
    # both rules, named by the argument of the module's decision function; the A/A scenarios of finding A.2
    assert sim.RULES == {"two": False, "three": True} and sim.RATES[:2] == ("rule_two", "rule_three")
    assert [(s["name"], s["q"]) for s in sim.aa_scenarios()] == [("aa.q02", 0.02), ("aa.q05", 0.05), ("aa.q20", 0.20)]
    assert sum(sim.AA_SHARES) == pytest.approx(1.0) and len(sim.AA_SHARES) == len(sim.AA_CLASSES)
    assert set(sim.AA_IS) == set(cs.OUTCOMES) and {c for v in sim.AA_IS.values() for c in v} <= set(sim.AA_CLASSES)
    assert sim.AA_SEED_OFFSET > len(sc)                                   # no A/A seed is the seed of a contrast
    with pytest.raises(SystemExit):                                       # a partial run never overwrites the report
        sim.main(["--only", "size.plain.d10.gl00", "--reps-size", "2"])
    with pytest.raises(SystemExit):
        sim.main(["--only", "aa.q05", "--reps-aa", "2"])


def test_reused_bootstrap_weights_give_the_registered_interval():
    """The simulation draws the weight matrix of cluster_interval once, and gives the second call of one replicate
    the stored interval of the first. Both results must be the registered ones."""
    sim = _script("cuespec_design_sim")
    rng = np.random.default_rng(4)
    M1 = np.column_stack([np.full(40, 1.0), rng.normal(0.1, 1, 40)])
    M2 = np.column_stack([np.full(40, 1.0), rng.normal(0.0, 1, 40)])
    kw = dict(null=0.0, n_boot=400, seed=cf.BOOT_SEED, primary="conservative")
    ref = [cf.cluster_interval(M, cs._ratio, **kw) for M in (M1, M2)]
    assert np.random.default_rng is sim._REAL_RNG
    np.random.default_rng = sim._memo_rng
    try:
        got = [cf.cluster_interval(M, cs._ratio, **kw) for M in (M1, M2, M1)]
        other = np.random.default_rng(5).normal()                         # other seeds are untouched
        mc = cs.sign_flip(np.arange(1.0, 27.0), flips=2000)               # same seed, another method: real generator
    finally:
        np.random.default_rng = sim._REAL_RNG
    for g, r in zip(got, ref + ref[:1]):
        assert (g["lo"], g["hi"], g["p_one_sided"], g["estimate"]) == (r["lo"], r["hi"], r["p_one_sided"],
                                                                       r["estimate"])
    assert len([k for k in sim._MemoRng.cache if k[1] == 40 and k[3] == 400]) == 1
    assert other == np.random.default_rng(5).normal() and mc == cs.sign_flip(np.arange(1.0, 27.0), flips=2000)
    # the stored interval: the same matrix and arguments give the stored result, anything else is computed
    assert cf.cluster_interval is sim._REAL_INTERVAL
    wide = kw | {"level": 0.9875}
    sim._patch(True)
    try:
        a = cf.cluster_interval(M1, cs._ratio, **kw)
        b = cf.cluster_interval(M1.copy(), cs._ratio, **kw)
        c = cf.cluster_interval(M1, cs._ratio, **wide)
        d = cf.cluster_interval(M2, cs._ratio, **kw)
    finally:
        sim._patch(False)
    assert cf.cluster_interval is sim._REAL_INTERVAL and np.random.default_rng is sim._REAL_RNG and not sim._INTERVALS
    assert a is b and c is not a and d is not a
    for g, r in ((a, ref[0]), (d, ref[1]), (c, cf.cluster_interval(M1, cs._ratio, **wide))):
        assert (g["lo"], g["hi"], g["p_one_sided"], g["estimate"]) == (r["lo"], r["hi"], r["p_one_sided"],
                                                                       r["estimate"])
    assert c["lo"] <= a["lo"] and c["hi"] >= a["hi"]


def _toy_structure(sim):
    """14 guidelines, 46 families, 87 items, 3 models, with the rows the A/A simulation needs."""
    ids = [f"a{g:02d}-{i:02d}" for g, n in enumerate(SIZES) for i in range(n)]
    meta = pd.DataFrame({"guideline": [x[:3] for x in ids], "conflict_family": [f"f{x[1:3]}-{int(x[4:]) // 2}"
                                                                                for x in ids]}, index=ids)
    S = dict(cs.sim_structure(meta, ids))
    S["aa_base"] = sim.aa_base(S, meta, ids)
    return S


def test_design_simulation_takes_both_decisions_from_the_module(monkeypatch):
    """The script counts the value `rejects` of cuespec.estimate, asked once with require_gl=False (two conditions)
    and once with require_gl=True (three conditions). It holds no rule of its own."""
    sim = _script("cuespec_design_sim")
    S = _toy_structure(sim)
    null = {"delta": 0.0, "disc": 0.2, "share_gl": 0.2, "share_fam": 0.1, "share_item": 0.3}
    alt = {"delta": 0.15, "disc": 0.2, "share_gl": 0.0}
    real, seen = cs.estimate, []

    def spy(*a, **kw):
        r = real(*a, **kw)
        seen.append((kw["require_gl"], kw["test"], r["rejects"]))
        return r

    monkeypatch.setattr(cs, "estimate", spy)
    rows = [sim.replicate(S, sc, 1000 + r, n_boot=300) for sc in (null, alt) for r in range(30)]
    assert len(seen) == 2 * len(rows) and all(t is True for _, t, _ in seen)
    for i, x in enumerate(rows):
        (g0, _, d0), (g1, _, d1) = seen[2 * i], seen[2 * i + 1]
        assert (g0, g1) == (False, True) and (x["rule_two"], x["rule_three"]) == (d0, d1)
        assert x["rule_three"] <= x["rule_two"] <= min(x["part_sign_flip"], x["part_family"])
        assert x["rule_three"] == (x["rule_two"] and x["guideline_interval"])
    assert np.mean([x["rule_two"] for x in rows[30:]]) > 0.9 and np.mean([x["rule_two"] for x in rows[:30]]) < 0.2
    # the same draw and the same numbers as the module's own simulated replicate
    monkeypatch.setattr(cs, "estimate", real)
    for sc in (null, alt):
        for r in range(8):
            a, b = sim.replicate(S, sc, 1000 + r, n_boot=300), cs.sim_replicate(S, sc, 1000 + r, n_boot=300)
            assert (a["rule_two"], a["rule_three"]) == (b["rule"], b["rule_with_guideline_interval"])
            assert all(a[k] == b[k] for k in ("est", "p_gl", "fam_lo", "fam_hi", "gl_lo", "gl_hi", "k",
                                              "part_sign_flip", "part_family", "guideline_interval"))
    assert sim.replicate(S, alt, 1000, n_boot=300) == sim.replicate(S, alt, 1000, n_boot=300, flip=cs.sign_flip)

    # a decision function that answers by the rule it is asked for: the script reports exactly its answers
    def fake(*a, **kw):
        return real(*a, **kw) | {"rejects": bool(kw["require_gl"])}

    monkeypatch.setattr(cs, "estimate", fake)
    x = sim.replicate(S, null, 1, n_boot=300)
    assert (x["rule_two"], x["rule_three"]) == (False, True)


def test_design_simulation_of_the_duplicate_control_asks_the_module_at_both_levels(monkeypatch):
    """Finding A.2: repeat noise only. An answer of the duplicate block is drawn again with probability q from the
    shares of A0, so every outcome has a true difference of 0; the verdict is cuespec.aa_control at each level."""
    sim = _script("cuespec_design_sim")
    S = _toy_structure(sim)
    n = len(S["item"])
    d, changed, again = sim.aa_frame(S, 0.0, np.random.default_rng(1))
    assert (changed, again, len(d)) == (0, 0, 2 * n) and set(d["cell"]) == {"A0", cs.DUP} and d["graded"].all()
    same = cs.aa_control(d, n_boot=200, level=0.95)
    assert same["passed"] and all(c["est"] == 0 and c["n_pairs"] == n for c in same["contrasts"].values())
    _, changed, again = sim.aa_frame(S, 1.0, np.random.default_rng(1))
    assert again == n and 0 < changed < n                 # drawn again from the same shares: some come out equal
    big = pd.concat([sim.aa_frame(S, 0.5, np.random.default_rng(s))[0] for s in range(40)])
    share = dict(zip(sim.AA_CLASSES, sim.AA_SHARES))
    for cell in ("A0", cs.DUP):                           # the same shares in both blocks
        x = big[big["cell"] == cell]
        for o, classes in sim.AA_IS.items():
            assert x[o].mean() == pytest.approx(sum(share[c] for c in classes), abs=0.02), (cell, o)
        assert (x["cued"] <= x["foreign"]).all() and (x["value"] == 1 - x["novalue"]).all()
        assert (x[["moh", "foreign", "novalue"]].sum(axis=1) <= 1).all()
    real, calls = cs.aa_control, []

    def spy(d, **kw):
        r = real(d, **kw)
        calls.append((kw["level"], r["passed"]))
        return r

    monkeypatch.setattr(cs, "aa_control", spy)
    rows = [sim.aa_replicate(S, 0.2, 7000 + r, n_boot=200) for r in range(12)]
    assert [lv for lv, _ in calls] == list(cs.AA_LEVELS) * 12 and cs.AA_LEVELS == (0.95, 0.9875)
    for i, x in enumerate(rows):
        assert x["0.95"]["fail"] == (not calls[2 * i][1]) and x["0.9875"]["fail"] == (not calls[2 * i + 1][1])
        assert x["0.9875"]["fail"] <= x["0.95"]["fail"] and set(x["0.9875"]["outside"]) <= set(x["0.95"]["outside"])
        assert x["0.95"]["fail"] == bool(x["0.95"]["outside"]) and len(x["0.95"]["limits"]) == len(cs.OUTCOMES)
    out = sim.summarise_aa({"name": "aa.q20", "q": 0.2}, rows, n)
    assert out["reps"] == 12 and list(out["levels"]) == ["0.95", "0.9875"]
    assert 0.10 < out["changed_share_mean"] < out["drawn_again_share_mean"] < 0.25
    assert out["levels"]["0.95"]["fail"] == np.mean([x["0.95"]["fail"] for x in rows])
    assert rows[0] == sim.aa_replicate(S, 0.2, 7000, n_boot=200)          # a replicate depends on its seed only


def _sim_rows(n: int, two: int, three: int) -> list[dict]:
    """`n` replicate rows; the first `two` reject under the two-condition rule, the first `three` under both rules."""
    return [{"rule_two": i < two, "rule_three": i < three, "part_sign_flip": i < two + 5, "part_family": i < 2 * two,
             "guideline_interval": i < three + 3, "est": 0.0, "k": 20} for i in range(n)]


def _sim_result(sim, n: int = 1000) -> dict:
    """A result from hand-made rows (no simulation): with 1,000 replicates the limit is 0.0349, so the two-condition
    rule is above it in two of three size scenarios (0.190, 0.036) and the three-condition rule in none (largest
    0.030)."""
    by = {s["name"]: s for s in sim.scenarios()}
    made = {"size.plain.d20.gl02": (20, 9), "size.het5.d20.gl03": (190, 12), "size.het1.d20.gl00": (36, 30),
            "power.plain.d20.gl00.e08": (800, 640), "power.plain.d10.gl00.e10": (1000, 1000)}
    info = {"n_items": 242, "n_families": 191, "n_guidelines": 23, "n_pairs": 726, "n_models": 3,
            "guideline_sizes": [49, 1], "families_in_more_than_one_guideline": 9}
    res = sim.skeleton(info, n_boot=cs.N_BOOT, argv=["--workers", "4"], workers=4, verify=1)
    res["scenarios"] = [sim.summarise(by[k], _sim_rows(n, *v)) for k, v in made.items()]
    aa = [{"changed": 30, "again": 36, "0.95": {"fail": i < 140, "outside": ["moh"] if i < 140 else []},
           "0.9875": {"fail": i < 30, "outside": ["moh"] if i < 30 else []}} for i in range(n)]
    res["aa"]["scenarios"] = [sim.summarise_aa({"name": "aa.q05", "q": 0.05}, aa, 726)]
    return sim.finish(res | {"seconds": 12.0})


def test_design_simulation_report_states_each_rule_and_never_more(rule):
    """For each rule: in how many size scenarios the rate is at or below the limit, which are above, the largest rate
    and where. No text says that a rule keeps its error rate where a scenario is above the limit. The configured rule
    is the value of the config (both values are tried)."""
    sim = _script("cuespec_design_sim")
    res = _sim_result(sim)
    assert not res["complete"]
    assert res["monte_carlo"]["size_limit"] == pytest.approx(0.025 + 2 * np.sqrt(0.025 * 0.975 / 1000))
    S = res["summary"]["size"]["all"]
    assert S["n"] == 3 and S["rule_two"]["above"] == ["size.het5.d20.gl03", "size.het1.d20.gl00"]
    assert (S["rule_two"]["n_within"], S["rule_two"]["max"], S["rule_two"]["max_at"]) == (1, 0.19, "size.het5.d20.gl03")
    assert (S["rule_three"]["n_within"], S["rule_three"]["above"], S["rule_three"]["max"]) == (3, [], 0.03)
    assert S["rule_three"]["max_at"] == "size.het1.d20.gl00" and S["part_family"]["above"] == [
        "size.plain.d20.gl02", "size.het5.d20.gl03", "size.het1.d20.gl00"]
    G = res["summary"]["size"]
    assert [G[g]["n"] for g in ("equal", "unequal", "unequal_independent", "unequal_dependent")] == [1, 2, 1, 1]
    two, three = sim.size_lines(res)
    assert two.startswith("**Two-condition rule**") and "at or below the limit in 1 of 3 size scenarios" in two
    assert "ABOVE the limit in 2: `size.het5.d20.gl03` (0.1900), `size.het1.d20.gl00` (0.0360)" in two
    assert "does not keep the one-sided error" in two and "Largest rate 0.1900" in two and "not a proof" not in two
    assert three.startswith("**Three-condition rule**") and "at or below the limit in 3 of 3 size scenarios" in three
    assert "ABOVE" not in three and "Largest rate 0.0300" in three and "it is not a proof for other nulls" in three
    cfgd, other = ("three", "two") if rule else ("two", "three")
    line = {"two": two, "three": three}
    assert res["config"]["configured_rule"] == cfgd and res["config"]["require_guideline_interval"] is rule
    assert "(the rule in `configs/cuespec.yaml`" in line[cfgd] and "(the alternative; not the rule" in line[other]
    assert "the alternative" not in line[cfgd] and "(the rule in" not in line[other]
    P = res["summary"]["power"]
    assert (P["n"], P["n_by_construction"], P["n_free"]) == (2, 1, 1)
    assert P["loss"]["max_at"] == "power.plain.d20.gl00.e08"
    assert P["loss"]["max"] == pytest.approx(0.16) and (P["loss"]["two_at"], P["loss"]["three_at"]) == (0.8, 0.64)
    aa = sim.aa_lines(res)
    assert "level 0.95" in aa[0] and "q = 0.05: 0.140" in aa[0]
    assert "level 0.9875" in aa[1] and "q = 0.05: 0.030" in aa[1]
    level = _say_level(cs.decision_config()["aa_level"])
    assert sum("the level in `configs/cuespec.yaml`" in x and f"level {level}" in x for x in aa) == 1
    text = sim.report(res)
    low = text.lower().replace("confirmatory.", "")       # the name of a registered module is not a claim
    for bad in ("holds its size", "held its size", "hold its size", "keeps its size", "controls the error",
                "confirm", "replicat", "validat"):
        assert bad not in low, bad
    assert "written by an AI agent" in text and "no person has checked" in text and "no model output was read" in text
    assert "`power.plain.d10.gl00.e10` (a)" in text and "1 by construction" in text and "\r" not in text
    assert "Guideline interval alone: above the limit in" in text and "A/A control" in text
    assert "Labelled again" not in text and "--workers 4" in text
    keys = sim.keys(res)
    names = [k for k, *_ in keys]
    assert names[0] == "cue.design.rule" and all(k.startswith("cue.design.") for k in names)
    assert len(set(names)) == len(names) == 3 + 2 * (2 + 5) + 2
    val, disp = {k: v for k, v, *_ in keys}, {k: d for k, _, d, _ in keys}
    assert (val["cue.design.rule"], val["cue.design.n_size"], val["cue.design.n_power"]) == (cfgd, 3, 2)
    assert (val["cue.design.two.size_max"], val["cue.design.three.size_max"]) == (0.19, 0.03)
    assert (val["cue.design.two.size_within"], val["cue.design.three.size_within"]) == (1, 3)
    assert (val["cue.design.two.size.het5.d20.gl03"], val["cue.design.three.size.het5.d20.gl03"]) == (0.19, 0.012)
    assert (val["cue.design.aa.l95.q05"], val["cue.design.aa.l9875.q05"]) == (0.14, 0.03)
    assert disp["cue.design.two.size_max"] == "0,190" and disp["cue.design.three.power.plain.d20.gl00.e08"] == "0,640"
    assert all(isinstance(n, str) and "DESIGN SIMULATION" in n for *_, n in keys)


def _say_level(x: float) -> str:
    return f"{x:g}"


def test_design_simulation_blocks_fill_refresh_and_put(tmp_path, monkeypatch, capsys):
    """The spec and the plan text hold no simulated number typed by hand: their marked blocks are written from the
    saved JSON (--fill) and compared with it (--check-fill). After a changed author decision the JSON is labelled
    again (--refresh) before a block is written; no simulated number changes."""
    sim = _script("cuespec_design_sim")
    monkeypatch.setattr(sim.numbers, "put", lambda *a, **k: pytest.fail("numbers.put was called"))
    res = _sim_result(sim)
    blk = sim.blocks(res)
    assert set(blk) == SIM_BLOCKS and all(v and not v.endswith("\n") and "\r" not in v for v in blk.values())
    assert "`size.het5.d20.gl03` | 1000 | 0.0349 | 0.1900 (0.0124) | NO | 0.0120 (0.0034) | yes |" in blk["size_table"]
    assert "ABOVE the limit in 2" in blk["size_summary"] and "0.640 (0.015)" in blk["power_table"]
    assert "| 0.05 | 1000 | 0.041 | 0.140 (0.011) | 0.030 (0.005) |" in blk["aa_table"]
    crlf = ("intro\r\n" + sim.BEGIN.format(name="size_table") + "\r\nold text\r\n" + sim.END.format(name="size_table")
            + "\r\nend\r\n")
    new, found = sim.fill_text(crlf, blk)
    assert found == ["size_table"] and "old text" not in new and "`size.het5.d20.gl03`" in new
    assert "\n" not in new.replace("\r\n", "") and new.startswith("intro\r\n") and new.endswith("end\r\n")
    assert sim.fill_text(new, blk) == (new, ["size_table"])               # a second fill changes nothing
    assert sim.fill_text("no marker\n", blk) == ("no marker\n", [])
    with pytest.raises(SystemExit):
        sim.fill_text(crlf.replace("size_table", "nonsense"), blk)
    out, md, doc, bare = tmp_path / "sim.json", tmp_path / "sim.md", tmp_path / "doc.md", tmp_path / "bare.md"
    sim._save(res, out)
    assert json.loads(out.read_text(encoding="utf-8")) == res and not out.with_name("sim.json.tmp").exists()
    doc.write_bytes("".join(f"{k}\n{sim.BEGIN.format(name=k)}\nto be written\n{sim.END.format(name=k)}\n"
                            for k in ("aa_table", "size_summary")).encode("utf-8"))
    bare.write_bytes(b"nothing marked\n")
    base = ["--out", str(out), "--md", str(md)]
    assert sim.main(base + ["--check-fill", str(doc)]) == 1 and "to be written" in doc.read_text(encoding="utf-8")
    assert sim.main(base + ["--fill", str(doc)]) == 0 and sim.main(base + ["--check-fill", str(doc)]) == 0
    text = doc.read_text(encoding="utf-8")
    assert "to be written" not in text and "four intervals at 0.9875" in text and text.startswith("aa_table\n")
    for flags in (["--fill", str(bare)], ["--check-fill", str(bare)], ["--put"], ["--fill", str(doc), "--refresh"]):
        with pytest.raises(SystemExit):
            sim.main(base + flags)
    assert bare.read_bytes() == b"nothing marked\n"
    # nothing changed in the config: --refresh writes the report again and labels nothing
    assert sim.main(base + ["--refresh"]) == 0
    assert "relabelled" not in json.loads(out.read_text(encoding="utf-8"))
    assert md.read_text(encoding="utf-8") == sim.report(res)
    # the author takes the other option of both decisions
    now = cs.decision_config()
    other = {"require_guideline_interval": not now["require_guideline_interval"],
             "aa_level": next(x for x in cs.AA_LEVELS if x != now["aa_level"])}
    monkeypatch.setattr(cs, "decision_config", lambda root=None: other)
    assert not sim.config_is_current(res)
    for flag in ("--fill", "--check-fill"):
        with pytest.raises(SystemExit, match="--refresh"):
            sim.main(base + [flag, str(doc)])
    assert doc.read_text(encoding="utf-8") == text
    assert sim.main(base + ["--refresh"]) == 0
    new = json.loads(out.read_text(encoding="utf-8"))
    assert new["config"]["configured_rule"] != res["config"]["configured_rule"] and new["relabelled"]
    assert new["config"]["configured_aa_level"] == _say_level(other["aa_level"]) != res["config"]["configured_aa_level"]
    assert new["scenarios"] == res["scenarios"] and new["aa"]["scenarios"] == res["aa"]["scenarios"]
    assert new["summary"] == res["summary"]                               # no simulated number changed
    assert "Labelled again" in md.read_text(encoding="utf-8")
    assert sim.main(base + ["--check-fill", str(doc)]) == 1 and sim.main(base + ["--fill", str(doc)]) == 0
    assert sim.main(base + ["--check-fill", str(doc)]) == 0 and doc.read_text(encoding="utf-8") != text


def test_saved_design_simulation_is_what_the_report_the_spec_and_the_plan_show():
    """results/cue/design_sim.json is the one source of the simulated numbers: the report is the text the script
    writes from it, and every marked block of the spec and of the plan text equals it. (The label 'configured' in
    these texts is the one stored in the JSON; `--check-fill` also compares it with the config of the day.)"""
    sim = _script("cuespec_design_sim")
    if not SIM_JSON.exists():
        pytest.skip("no saved simulation in this checkout")
    res = json.loads(SIM_JSON.read_text(encoding="utf-8"))
    if not res.get("complete"):
        pytest.skip("the saved simulation is not the complete run (a run may be in progress)")
    assert res["n_boot"] == cs.N_BOOT == 10000 and res["boot_seed"] == cs.BOOT_SEED and res["all_checks_equal"]
    assert [x["name"] for x in res["scenarios"]] == [s["name"] for s in sim.scenarios()]
    assert [x["name"] for x in res["aa"]["scenarios"]] == [s["name"] for s in sim.aa_scenarios()]
    assert all(x["rule_three"] <= x["rule_two"] <= min(x["part_sign_flip"], x["part_family"]) for x in res["scenarios"])
    assert all(x["rule_three"] <= x["guideline_interval"] for x in res["scenarios"])
    assert all(x["levels"]["0.9875"]["fail"] <= x["levels"]["0.95"]["fail"] for x in res["aa"]["scenarios"])
    assert sim.finish(json.loads(json.dumps(res))) == res                 # the derived values follow from the rows
    assert set(res["rules"]) == {"two", "three"} and res["rules"]["three"]["conditions"] == cs.rule_conditions(True)
    if SIM_MD.exists():
        assert SIM_MD.read_bytes().decode("utf-8") == sim.report(res)
    blk = sim.blocks(res)
    for doc in (SPEC, PLAN_TEXT_FILE):
        if doc.exists():
            text = doc.read_bytes().decode("utf-8")
            new, found = sim.fill_text(text, blk)
            assert found and new == text, f"{doc.name}: run cuespec_design_sim.py --fill"


@frozen_data
def test_design_simulation_small_run_on_the_real_structure(tmp_path, capsys):
    sim = _script("cuespec_design_sim")
    out, md = tmp_path / "sim.json", tmp_path / "sim.md"
    assert sim.main(["--only", "size.plain.d20.gl02", "size.het1.d20.gl00", "size.het5.d20.gl03",
                     "power.plain.d10.gl00.e10", "power.plain.d20.gl00.e10", "aa.q05", "--reps-size", "12",
                     "--reps-power", "12", "--reps-aa", "4", "--n-boot", "300", "--verify", "2", "--out", str(out),
                     "--md", str(md)]) == 0
    assert np.random.default_rng is sim._REAL_RNG and cf.cluster_interval is sim._REAL_INTERVAL
    res = json.loads(out.read_text(encoding="utf-8"))
    st = res["structure"]
    assert (st["n_items"], st["n_families"], st["n_guidelines"], st["n_pairs"]) == (242, 191, 23, 726)
    assert st["guideline_sizes"][:3] == [49, 24, 21] and sum(st["guideline_sizes"]) == 242
    assert [x["name"] for x in res["scenarios"]] == [
        "size.plain.d20.gl02", "size.het1.d20.gl00", "power.plain.d10.gl00.e10", "power.plain.d20.gl00.e10",
        "size.het5.d20.gl03"]
    assert all(x["reps"] == 12 and x["checked_against_registered"] == 2 and x["checked_all_equal"]
               for x in res["scenarios"]) and res["all_checks_equal"]
    aa = res["aa"]["scenarios"]
    assert [x["name"] for x in aa] == ["aa.q05"] and aa[0]["reps"] == 4 and aa[0]["checked_against_registered"] == 2
    assert aa[0]["checked_all_equal"] and res["checked_replicates"] == 12 and not res["complete"]
    assert list(aa[0]["levels"]) == ["0.95", "0.9875"]
    assert aa[0]["levels"]["0.9875"]["fail"] <= aa[0]["levels"]["0.95"]["fail"]
    assert 0 < aa[0]["changed_share_mean"] < 0.05
    assert all(x["rule_three"] <= x["rule_two"] <= min(x["part_sign_flip"], x["part_family"]) for x in res["scenarios"])
    by = {x["name"]: x for x in res["scenarios"]}
    one, free = by["power.plain.d10.gl00.e10"], by["power.plain.d20.gl00.e10"]
    assert one["power_one_by_construction"] and one["rule_two"] == one["rule_three"] == 1.0
    assert not free["power_one_by_construction"] and free["rule_two"] > 0.5
    assert abs(by["size.het1.d20.gl00"]["est_mean"]) < 0.05 and abs(by["size.het5.d20.gl03"]["est_mean"]) < 0.08
    dc = cs.decision_config()
    assert res["config"]["require_guideline_interval"] == dc["require_guideline_interval"]
    assert res["config"]["aa_level"] == dc["aa_level"] and sim.config_is_current(res)
    assert res["config"]["configured_rule"] == ("three" if dc["require_guideline_interval"] else "two")
    assert res["config"]["sha256"] == hashlib.sha256((ROOT / "configs" / "cuespec.yaml").read_bytes()).hexdigest()
    assert res["rules"]["two"]["conditions"] == cs.rule_conditions(False)
    assert res["rules"]["three"]["conditions"] == cs.rule_conditions(True) and res["n_boot"] == 300
    text = md.read_text(encoding="utf-8")
    assert "cuespec_design_sim.py --only size.plain.d20.gl02" in text and "no model output was read" in text
    assert "Unequal guideline effects" in text and "\r" not in text and text == sim.report(res)
    keys = sim.keys(res)
    assert keys[0][0] == "cue.design.rule" and all(k.startswith("cue.design.") for k, *_ in keys)
    assert set(sim.blocks(res)) == SIM_BLOCKS
