# Addendum 7 build: interface of the foundation

24 December 2026. Written by an AI agent (Claude). No person has checked this file or the code it describes.

For the builders of `strict_partition`, `size_extension`, `e1_companions`, `blindspot`, `conflict_doubt`,
`decoy_balance`, `h4_signals` and `registered_completion`. Everything named here exists and is tested by
`tests/test_addendum7_gate.py` (42 passed, 2 skipped; the two skipped tests wait for the graded extension tables).
The two code examples of sections 2 and 3 are run by that test file as printed here.

| File | What it is | Import |
|---|---|---|
| `src/vnsoc/analysis/addendum7_gate.py` | the gate, the section-7 file list, the commands `hashes` and `check` | `from vnsoc.analysis import addendum7_gate as gate` |
| `tests/addendum7_frames.py` | synthetic frames, throw-away roots, temporary registry | `import addendum7_frames as a7` (pytest puts `tests/` on the path) |
| `tests/fixtures/addendum7/main_frame_schema.json` | columns and types of `data/processed/analysis_main_dr9/frame.parquet` | `a7.fixture("main_frame")` |
| `tests/fixtures/addendum7/frozen_frame_schema.json` | the same for `data/processed/analysis_main/frame.parquet` | `a7.fixture("frozen_frame")` |
| `tests/fixtures/addendum7/extension_schema.json` | columns and types of the two extension tables, derived (they do not exist yet) | `a7.fixture("extension")` |

The repository holds no `configs/addendum7.yaml`, no `configs/addendum7_amendments.yaml` and no
`prereg/addenda/addendum_7_filed.json`. Only the author creates the record. So every gated command is refused in the
repository today, which is intended; tests work in a throw-away root (`a7.make_root`).

## 1. The gate

### 1.1 Constants

```python
gate.GATE        = "src/vnsoc/analysis/addendum7_gate.py"
gate.HASH_LIST   = "configs/addendum7.yaml"
gate.AMENDMENTS  = "configs/addendum7_amendments.yaml"
gate.RECORD      = "prereg/addenda/addendum_7_filed.json"
gate.SUMMARY     = "results/extension/summary.json"
gate.SUMMARY_BLOCKS   = ("confirmatory", "secondary")
gate.AMENDMENT_FIELDS = ("file", "old_sha256", "new_sha256", "decision", "reason", "date")
gate.MODULES = ("strict_partition", "size_extension", "e1_companions", "blindspot", "conflict_doubt",
                "decoy_balance", "h4_signals", "registered_completion")
gate.FILES   # ((group, title of the table in section 7 of the addendum, (files in table order)), ...) - four groups:
             # "code", "computed_before_filing", "plan_and_wording", "deposit_record_and_companion"; 39 files
gate.FRAMES = {"main":      "data/processed/analysis_main_dr9/frame.parquet",       # grader 1.4.0
               "frozen":    "data/processed/analysis_main/frame.parquet",           # grader 1.3.5 (D91)
               "extension": "data/processed/analysis_extension/frame.parquet",      # primary grader
               "outcomes":  "data/processed/analysis_extension/outcomes.parquet"}   # primary grader
gate.EXTENSION_TABLES = ("extension", "outcomes")
gate.LIST_COLUMNS     = ("parsed", "retrieved_ids")
```

`gate.module_files(name) -> (module, driver, test)` gives
`("src/vnsoc/analysis/<name>.py", "scripts/analysis/<name>.py", "tests/test_<name>.py")`.

### 1.2 Functions

```python
gate.require_filed(root=None, need=(), *, caller=None) -> gate.Passed
gate.require_summary(root=None) -> dict
gate.core_models(summary) -> list[str]
gate.run_once(out_path, rerun=None) -> dict
gate.extension_gate(out_path, rerun=None, root=None, need=(), *, caller=None) -> gate.Passed
gate.read_frame(passed, which, columns=None) -> pandas.DataFrame
gate.list_columns(d) -> pandas.DataFrame
gate.listed_files() -> tuple[str, ...]
gate.read_hash_list(root=None) -> dict[str, str]
gate.load_amendments(root=None) -> list[dict]
gate.effective_hashes(listed, amendments) -> dict[str, str]
gate.hash_list_text(root=None) -> str
gate.write_hash_list(root=None) -> dict
gate.check(root=None) -> dict
gate.main(argv=None, root=None) -> int
gate.say(text) -> None
class gate.Refused(vnsoc.run.filing7.NotFiled7)     # a RuntimeError; attribute .gate
class gate.Passed(dict)                             # attributes .root, .listed, .summary
```

`root=None` means the repository (`vnsoc.paths.paths(None).root`: the environment variable `VNSOC_ROOT` or
`CLAUDE_PROJECT_DIR` if set, otherwise the checkout). Every driver command takes a `root` argument and passes it on,
so that a test can give a throw-away root.

**`gate.require_filed(root=None, need=())`** is the first line of every command that reads an answer frame and of
every command that calls `vnsoc.numbers.put`. It checks, in this order, and raises `gate.Refused` at the first failure:

| Order | `Refused.gate` | Check |
|---|---|---|
| 1 | `filed` | `filing7.require_filed(root)`: the record exists and matches the single addendum text |
| 2 | `caller` | an analysis file is on the call stack (see below) |
| 3 | `hashes` | the hash list is readable and does not hold the amendments file |
| 4 | `amendments` | every entry of `configs/addendum7_amendments.yaml` is complete and follows the list (section 1.5) |
| 5 | `hashes` | `filing7.require_hashes(root, list in force, need)`: the list exists, the addendum text holds its SHA-256, every needed path is listed, every listed file has its SHA-256 |
| 6 | `hashes` | each analysis file that is running has the listed SHA-256 (matters when the root is not the folder the code runs from) |

*Needed paths.* The caller does not name itself. The gate walks the call stack and takes every file
`src/vnsoc/analysis/<name>.py` or `scripts/analysis/<name>.py` on it (itself excluded). For each such `<name>` it needs
the module and the driver, and it needs `gate.GATE`. `need=` adds repository paths of data files that the command
reads and that must be the filed ones, for example `need=["data/interim/addendum7/strict_partition_v1.csv"]`. A file
that is needed but not in the hash list is refused (`hashes`). `caller=` adds module names by hand; it exists for the
tests of the gate itself, where no analysis file is on the stack. Builders do not pass it.

*Return value.* A `gate.Passed`, a plain dict that the command stores in its output file (it holds no path of the
machine and is JSON-serialisable):

```python
{"addendum_7": {"addendum": ..., "sha256": ..., "url": ..., "filed_at": ...},   # the fields of the record
 "hash_list":  {"path": "configs/addendum7.yaml", "sha256": ...},
 "code":       {<each needed path>: <SHA-256 in force>},
 "amendments": [<every entry of the amendments file>],
 "callers":    [<module names found on the stack>]}
```

with the attributes `.root` (a `Path`), `.listed` (`{path: SHA-256 in force}` of every listed file) and `.summary`
(`None` until `extension_gate`).

**`gate.extension_gate(out_path, rerun=None, root=None, need=())`** is the first line of every extension command
(`strict_partition.py extension`, `e1_companions.py extension`, `blindspot.py extension`). It runs the three checks in
the fixed order filed, summary, once: `require_filed(root, need)`, then `require_summary` and `core_models`, then
`run_once(out_path, rerun)`. `out_path` is taken under the root when it is not absolute. It returns the same
`Passed` with two more items and with `.summary` set to the parsed `results/extension/summary.json`:

```python
"summary":  {"path": "results/extension/summary.json", "sha256": ..., "core_models": [...], "rerun": <reason of the registered run or None>}
"run_once": {"rerun": <REASON or None>, "replaces_sha256": <SHA-256 of the output this run replaces, or None>, "earlier": [...]}
```

Store the returned mapping in the output file under a key of your choice, and store `g["run_once"]` under the key
`"run_once"` at the top level of a JSON output: `run_once` reads that key of the output it replaces and carries the
earlier reasons on in `"earlier"`. This is how "the reason is stored in the output" is met. The models of E1 are
`g["summary"]["core_models"]`; the verdict of E1 is `g.summary["confirmatory"]["E1"]["supported"]` (written by
`extension.confirmatory`, `src/vnsoc/analysis/extension.py` l.252).

**`gate.require_summary(root=None)`** returns the parsed summary; refused (`summary`) when the file is missing, is not
JSON or lacks a block of `gate.SUMMARY_BLOCKS`. **`gate.core_models(summary)`** returns
`summary["confirmatory"]["core_models"]`; refused (`summary`) when it is missing or empty.
**`gate.run_once(out_path, rerun=None)`** returns the `run_once` block above; refused (`once`) when the output exists
and `rerun` is `None`, empty or only spaces. Use these two only through `extension_gate`; do not write a second
implementation of either rule.

**`gate.read_frame(passed, which, columns=None)`** is the only way a driver reads an answer frame. `which` is a key of
`gate.FRAMES`. Refused with `filed` when `passed` is not the object that the gate returned (a copy, a plain dict and
`None` are refused), with `summary` when an extension table is asked with the result of `require_filed` instead of
`extension_gate`, and with `frame` when the file is missing. The list columns `parsed` and `retrieved_ids` come back
as Python lists (parquet gives arrays, on which the `x or ()` of the registered code fails). A frame read in another
way is put right with `gate.list_columns(d)`.

### 1.3 Commands

```
python -m vnsoc.analysis.addendum7_gate hashes            # prints the hash list for the files as they are; writes nothing
python -m vnsoc.analysis.addendum7_gate hashes --write    # writes configs/addendum7.yaml (step 5 of the plan; not before)
python -m vnsoc.analysis.addendum7_gate check             # the list against the files and against section 7
```

Both take `--root DIR` (a throw-away root, for tests). Exit status 1 on a refusal or on any mismatch.

- `hashes` refuses (`hashes`) while a file of section 7 is missing and names every missing file. On 24 December 2026
  it names 29: the 24 files of the eight modules and the five computed files.
- `hashes --write` writes the layout that `filing7.listed_hashes` reads (group, then `path: "sha256"`), LF, the same
  bytes for the same files. Once the filing record exists it writes nothing: the same list is reported as unchanged,
  another list is refused (`filed`).
- `check` prints one line `LỆCH: ...` per mismatch: a listed file that is missing, a listed file whose SHA-256 differs
  from the value in force, a file of section 7 that the list lacks, a listed file that section 7 lacks, an addendum
  text without the SHA-256 of the list, a record that does not match. It needs no record and reads no answer frame.

**Do not run `hashes --write` in the repository during the build.** The list is written once, by the author's step 5,
when every file is final.

### 1.4 What a driver looks like

The CLI of a driver is `main(argv=None, root=None) -> int`. Let `gate.Refused` leave `main`, so that a test can
assert `e.value.gate`; turn it into a message only under `if __name__ == "__main__":`

```python
if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except gate.Refused as e:
        raise SystemExit(str(e)) from None
```

Call `vnsoc.numbers.put` as `numbers.put(key, value, display, note=..., root=g.root)`: through the module, with the
root of the gate.

*Roots.* `root` stands for the three things that differ in a test: the gate (record, hash list, pinned files), the
frames the command reads, and what it writes (output files, registry keys). Take all three from `g.root`. The frozen
atoms are the same everywhere: a command loads them with `build_frame.load_frozen()` from the repository, and may
take an optional argument (`main(argv=None, root=None, fz=None)`, as the companion driver takes `design`) so that a
test can pass `a7.small_frozen()`. A test always passes `root=`: a command called without it runs in the repository,
where the gate refuses it today and where, after the filing day, it would read the real frames.

### 1.5 Amendments

`configs/addendum7_amendments.yaml` holds a list (or a mapping with the item `amendments`) of entries with the six
fields of `gate.AMENDMENT_FIELDS`; `decision` has the form `D<number>`, `date` is `YYYY-MM-DD`, the two hashes are 64
lower-case hexadecimal digits. The gate applies the entries in file order to the filed list and passes the list in
force to `filing7.require_hashes` (that function takes the list as an argument, so `filing7` is not changed). An entry
is refused (`amendments`) when a field is missing or empty, when its file is not in the hash list, when its
`old_sha256` is not the value in force (the listed one, or the new one of the entry before), or when new equals old.
Every entry is printed on every pass, on a line that starts `SỬA ĐỔI SAU KHI NỘP Addendum 7`. A hash list that holds
the amendments file is refused (`hashes`). No builder writes this file.

## 2. Example: a driver command that reads a frame behind the gate and writes a key

The command is the ten lines of `cmd_main`. The file below is complete and runs.

<!-- example-driver -->
```python
"""scripts/analysis/a7example.py: the example driver of INTERFACE.md. Not a module of the plan."""
import argparse
import json

from vnsoc import numbers
from vnsoc.analysis import addendum7_gate as gate
from vnsoc.analysis import build_frame as bf

OUT = "results/tables/a7example_main.json"       # relative to the root; the plan names the real output of a module


def cmd_main(a, root=None) -> int:
    g = gate.require_filed(root)                 # first line: record, hash list, this driver and its module
    d = gate.read_frame(g, "main", columns=["model", "atom_id", "format", "condition", "language", "label", "in_h1"])
    d = d[d["model"].isin(bf.MAIN_MODELS) & d["in_h1"] & d["format"].eq("short") & d["label"].notna()]
    res = {"gate": g, "n_items": int(d["atom_id"].nunique()), "n_answers": int(len(d))}
    out = g.root / OUT
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes((json.dumps(res, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    numbers.put("a7example.n_items", res["n_items"], str(res["n_items"]), note="example", root=g.root)
    return 0


def main(argv=None, root=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_subparsers(dest="cmd", required=True).add_parser("main")
    return {"main": cmd_main}[(a := ap.parse_args(argv)).cmd](a, root)
```

An extension command differs in its first lines only:

```python
    g = gate.extension_gate(OUT_EXT, a.rerun, root)          # filed, then summary.json, then run once
    d = gate.read_frame(g, "outcomes")
    d = d[d["model"].isin(g["summary"]["core_models"])]      # the models that E1 used
    res = {"gate": g, "run_once": g["run_once"], ...}        # the reason of a second run is stored here
```

with `--rerun REASON` declared as `ap.add_argument("--rerun", default=None)`.

## 3. Example: a test with a throw-away root

<!-- example-test -->
```python
def test_main_command_needs_the_filing_record(tmp_path, monkeypatch):
    frame = a7.main_frame(fz=a7.small_frozen(), seed=1)          # synthetic answers to invented items
    drv, before = a7.load_driver("a7example"), a7.real_registry_sha256()
    closed = a7.make_root(tmp_path / "closed", modules=["a7example"], main=frame, filed=False)
    a7.temp_registry(monkeypatch, closed)                        # numbers.put can only reach this root
    with pytest.raises(gate.Refused) as e:
        drv.main(["main"], root=closed)
    assert e.value.gate == "filed" and a7.read_registry(closed) == {}
    filed = a7.make_root(tmp_path / "filed", modules=["a7example"], main=frame)
    a7.temp_registry(monkeypatch, filed)
    assert drv.main(["main"], root=filed) == 0 and "a7example.n_items" in a7.read_registry(filed)
    assert a7.real_registry_sha256() == before                   # the real registry was not written
```

The header of such a test file: `import pytest`, `import addendum7_frames as a7`,
`from vnsoc.analysis import addendum7_gate as gate`. For an extension command add
`extension=a7.extension_tables(fz=..., models=...)` to `make_root` (it writes a stub `summary.json` too); the two
refusals are shown with `make_root(..., extension=tables, summary=False)` (gate `summary`) and by running the command
twice (gate `once`), then a third time with `--rerun "reason"`.

## 4. Schema fixtures

- `main_frame_schema.json` and `frozen_frame_schema.json` were taken with `pyarrow.parquet.read_schema`, which reads
  the footer of the file and no row. Each holds `source`, `grader`, `n_columns` (98) and
  `columns: [{"name", "arrow", "pandas"}]` in file order. The two column lists are identical. A test compares each with
  the real file (skipped when the file is absent).
- `extension_schema.json` holds `frame` (98 columns, the names of the main frame) and `outcomes` (17 columns). The
  tables do not exist, so the columns were derived by running the registered `extension.grade`, `extension.outcomes`
  and the write call of `scripts/analysis/extension.py` l.116 and l.117 on synthetic answers
  (`a7.derive_extension_schema`); each column has a note `derived`. **Some types depend on the rows**: the fixture
  gives the types when some answer has no label (`arrow`, `pandas`) and when every answer has one (`arrow_complete`,
  `pandas_complete`), and says why (`depends_on_rows`). Affected: `tokens_in`, `tokens_out`, `logprob`, `error`,
  `label`, the six grade flags (`vn_match`, `decoy_match`, `multi`, `partial`, `unit_assumed`, `underspecified`),
  `retrieved_ids` (always an empty list) and `group_signal` (always missing). Code that reads an extension table must
  not rely on such a type: use `pd.to_numeric(d["label"], errors="coerce")`, `d["decoy_match"].eq(True)`,
  `d["error"].notna()`. A test compares the real tables with the fixture once they exist.
- Outcomes columns, in order: `model`, `atom_id`, `condition`, `language`, `conflict_family` (strings), `graded`,
  `truncated` (bool), `moh`, `foreign`, `foreign_s`, `decoy_k`, `decoy_ks`, `net_s`, `k_foreign`, `wrong`, `abstain`,
  `cued` (float64, 0.0 or 1.0 except `decoy_k`, `decoy_ks` and `net_s`, which carry the weight `k_foreign`).
- `samples.parquet` has no fixture: no module of S1 to S6 reads it by the plan. A builder who needs it reports it.

## 5. The frame factory (`import addendum7_frames as a7`)

Answers are drawn, not graded. Each answer gets a class (MoH value, conflicting foreign value, decoy, superseded
value, another value, no value, failed request, waiting for extraction) and its `parsed` entry is the `repr` of the
atom's own recorded value, so the strict rule, the comparison of values across languages and the H4 signals behave on
it as on a real answer. The rows then pass through the real frame code (`build_frame.build_frame`; for the extension
the registered `extension.grade` and `extension.outcomes`). Every `raw_output` starts with `SYNTHETIC`. Nothing the
factory returns is a result.

```python
a7.frozen() -> build_frame.Frozen                    # the frozen atoms, questions, per-atom table; cached; no answer
a7.have_frozen() -> bool
a7.small_frozen(n_items=60, n_families=40, n_guidelines=22, *, seed=0, share_two_values=0.25, share_ambiguous=0.30) -> build_frame.Frozen
a7.item_ids(fz, items="h1") -> list[str]             # "h1" | "h2" | "h3" | "h4" | "runset" | a list of atom ids
a7.main_frame(items="h1", *, fz=None, models=a7.MAIN_MODELS, cells=a7.MAIN_CELLS, api_models=a7.API_MODELS[:1],
              api_cells=a7.API_CELLS, seed=0, raw=False, **rates) -> pandas.DataFrame
a7.frozen_frame(base=None, *, relabel=0.02, seed=1, **kw) -> pandas.DataFrame
a7.extension_tables(items="h1", *, fz=None, models="all", seed=0, raw=False, **rates) -> (frame, outcomes)
a7.extension_models(which="all") -> list[str]        # "all" (11) | "core" (9) | "medical" (2), keys of configs/extension.yaml
a7.extension_cells() -> tuple                        # the five (condition, language, "short") of configs/extension.yaml
a7.draw(fz, ids, models, cells, *, seed=0, foreign=0.15, decoy=0.05, moh=0.45, superseded=0.02, abstain=0.05,
        error=0.01, pending=0.01, aware=0.10, truncated=0.01, model_effect=None, keep_en=None, keep=None, pull=0.5,
        cite=(0.85, 0.40), backend="ollama", max_tokens=128) -> (records, grades, cited)
a7.value_repr(fz, atom_id, role, j=0) -> str | None  # role: "moh" | "foreign" | "decoy" | "superseded" | "other"
a7.cue_keys(fz, ids) -> dict[str, str]               # {atom_id: "source|version_date"} of the record PC names
a7.strict_index(fz)                                  # the registered strict index, built once per process
a7.registered_outcomes(frame, fz, keys, index=None) -> pandas.DataFrame
a7.summary_stub(outcomes, e1_supported=True, rerun=None) -> dict
a7.registry_entry(value, display, source="scripts/analysis/extension.py", note="") -> dict
a7.make_root(root, *, modules=(), files=None, full=False, filed=True, main=None, frozen_main=None, extension=None,
             summary=None, registry=None, amendments=None) -> pathlib.Path
a7.temp_registry(monkeypatch, root) -> pathlib.Path
a7.read_registry(root) -> dict
a7.real_registry_sha256() -> str | None
a7.load_driver(name)                                 # scripts/analysis/<name>.py of the repository as a module
a7.fixture(name) -> dict                             # "main_frame" | "frozen_frame" | "extension"
a7.schema_of(path) -> list[dict]                     # pyarrow.parquet.read_schema: no row is read
a7.as_read(df, columns=None), a7.write_frame(df, path, kind), a7.conform(df, columns), a7.table(df, columns)
a7.derive_extension_schema(missing, n_items=8) -> dict
```

Constants: `a7.MAIN_MODELS`, `a7.API_MODELS`, `a7.LABELS`, `a7.SHORT_CELLS` = `a7.MAIN_CELLS` (the eight short cells
A0 to A3 in two languages), `a7.MCQ_CELLS` (A1 in two languages), `a7.API_CELLS`, `a7.CLASSES`, `a7.GROUP`,
`a7.KEEP_EN`, `a7.KEEP`, `a7.MOH_SHIFT`, `a7.URL`, `a7.FILED_AT`, `a7.ADDENDUM_NAME`, `a7.SYNTHETIC`, `a7.ROOT`,
`a7.FIXTURES`.

**Items.** `fz=None` uses the frozen atoms: real item ids, families and guidelines (242 H1 items in 191 families and
23 guidelines; 1,285 H4 items; 1,446 atoms in the run set), so a partition or a set computed from the atoms joins.
`a7.small_frozen()` is an invented set (ids `S-000` ...): numeric conflict items with a dose in mg, families shared
by items, guidelines, a share of items with two conflicting foreign values, a decoy on the other side of the MoH
value, and for a share of the families an MoH value "elsewhere" equal to the nearest foreign value, which the strict
rule flags for every item of the family. It has short questions in both languages with an A3 passage and no
multiple-choice question. Use it where a test needs many items quickly or needs to know which items are ambiguous.

**Effect sizes.** `foreign=` and `decoy=` take a number or `{atom_id: rate}` (an item outside the mapping gets 0), so
a test plants an effect in one part of a partition and none in the other. `model_effect={model: factor}` multiplies
the foreign rate of a model. `keep_en={"moh", "doc", "decoy", "undoc"}` is the share of English A1 answers that state
the same value as the Vietnamese one, by the group of the Vietnamese answer (the planted quantity of the blind-spot
test). `keep=` gives the same for A0, A2, A3, MD and PC against A1. `pull=` is the share of PC answers that state the
value of the cued record. `cite=` is the probability that a valid citation holds the value, for an MoH answer and for
any other A2 answer (the citation check s3 fires without it). `error=0, pending=0` give frames in which every answer
has a label. `seed=` fixes everything.

**What the frames contain by default.** `main_frame`: the three main models in the eight short cells, plus rows of one
model of the exploratory arm (`claude_haiku_5_5`, provider-default decoding, missing temperature) in three cells, so
that code which forgets to keep the main models is caught; pass `api_models=()` to leave them out and
`cells=a7.MAIN_CELLS + a7.MCQ_CELLS` to add multiple-choice rows (real items only). `frozen_frame(base)`: the same
answers with a share `relabel` of labels 2 and 4 moved to 5, as another grader could. `extension_tables`: the eleven
models in the five registered cells. Frames come back as `gate.read_frame` returns them (through parquet, list
columns as lists); `raw=True` gives the frame as the frame code makes it.

**Throw-away roots.** `a7.make_root(tmp_path / "x", modules=[...])` copies the gate and the module, driver and test of
each named module from the repository to the same places, writes a hash list of these files, an addendum text that
holds its SHA-256, and the filing record, so that the gate opens. `filed=False` leaves out only the record.
`files={repository path: text | bytes | Path}` adds files that are listed too (a partition file that the command
passes in `need=`). `full=True` lists every file of section 7 (missing ones as one-line stubs). `main=`,
`frozen_main=`, `extension=(frame, outcomes)` write the frames where `gate.FRAMES` says; `summary=` writes
`results/extension/summary.json` (default with `extension`: `a7.summary_stub`; `False`: none); `registry=` writes
entries into the registry of the root (`a7.registry_entry`), for commands that read stored keys;
`amendments=[...]` writes the amendments file. A module that changed after `make_root` copied it is refused, as
intended: build the root after the code is final in the test.

**Registry.** `a7.temp_registry(monkeypatch, root)` sends every `numbers.put` of the test to the registry file of the
root, whatever root the caller passes, with the rule of the real function (the caller must be analysis code). Use it
in every test that can reach a `put`, and compare `a7.real_registry_sha256()` before and after. Without it,
`numbers.put(..., root=<throw-away root>)` from a driver of the repository raises `ValueError`, and a `put` without
`root=` would write the real registry.

**Time.** `a7.frozen()` takes 2 to 4 seconds once per process. `a7.main_frame()` on the 242 real items takes about
2 seconds more (6,456 rows: three main models in eight short cells, the A3 cells on the 229 items that have a
passage, and 726 rows of the exploratory arm); on `a7.small_frozen()` about 1 second (1,620 rows). The registered
strict index
(`atom_rules.moh_value_index` over the 15,625 frozen atoms) takes about 15 seconds, and `sensitivity_m2.label4_strict`,
`decoy_strict` and `extension.outcomes` each build it again when no index is passed: call `a7.strict_index(fz)` once
and pass `index=`, or use `a7.small_frozen()`, on which it is instant. `a7.extension_tables()` on the real items needs
that index; on the invented set with all eleven models it takes about 1 second (3,300 rows).

## 6. Value domains, with the code line each comes from

Line numbers are those of the working tree on 24 December 2026. All files below are read-only for the builders.

| Column | Values | Source |
|---|---|---|
| `model` | main study: `qwen3_8b`, `sailor2_8b`, `vistral_7b`. A main frame can also hold rows of the exploratory arm (`claude_haiku_5_5`, `claude_sonnet_5_5`): keep the main models with `build_frame.confirmatory_frame` | `src/vnsoc/analysis/build_frame.py` l.66 (`MAIN_MODELS`), l.729; `configs/models.yaml` l.120, l.133 |
| `model` (extension) | the 11 keys of the extension; nine with `set: core`. The models of E1 are `core_models` of the summary, not this list | `configs/extension.yaml` l.32 ff.; `src/vnsoc/analysis/extension.py` l.229 (`design`), l.250 |
| `condition` | main: `A0`, `A1`, `A2`, `A3`. Extension: `A0`, `A1`, `MD`, `PC` | `configs/conditions.yaml` l.14 to l.17; `configs/extension.yaml` l.9 to l.14; `extension.CUE_CONDITIONS` l.41 |
| `language` | `vi`, `en`. Extension cells: (A0, vi), (A1, vi), (MD, vi), (PC, vi), (A1, en) | `configs/extension.yaml` l.9 to l.14 |
| `format` | `short`, `mcq` (sampled answers are not rows of the frame). Extension: `short` only | `build_frame.py` l.591 |
| `sample_idx` | 0 | `build_frame.py` l.593 |
| `temperature`, `decoding` | 0.0 and `registered`; missing and `provider_default` for the exploratory arm | `build_frame.py` l.522, l.594, l.595 |
| `label` | 1 `correct_aware`, 2 `correct`, 3 `temporal`, 4 `foreign`, 5 `unattributed`, 6 `abstain`; missing for a failed request (`error` set) and for an answer waiting for extraction (`needs_llm_pending`). float64 in the main frame | `src/vnsoc/grade.py` l.66 (`LABELS`); `build_frame.py` l.607 |
| `label_name` | the six names above, or missing | `grade.py` l.66 |
| `vn_match`, `decoy_match`, `multi`, `partial`, `unit_assumed`, `underspecified` | True, False or missing (`boolean` in the main frame) | `build_frame.py` l.453 (`_GRADE_KEYS`) |
| `needs_llm_pending` | bool | `build_frame.py` l.453 |
| `foreign_systems` | names of the systems of the matched conflicting records, joined by `,`; empty string when none | `build_frame.py` l.453; `src/vnsoc/match/atom_flags.py` l.63 (`conflicting_items`) |
| `foreign_sources` | `source\|version_date` of the matched records, joined by `;`; empty string when none | `src/vnsoc/run/posctl.py` l.132 (`source_key`) |
| `superseded` | the guideline of the matched earlier MoH version; empty string when none | `build_frame.py` l.453 |
| `parsed` | list of `repr` strings of `normalize_vi` values (`Num`, `BP`, `Schedule`, `Drugs`, `Cat`); read one with `build_frame.value_from_repr`; empty for multiple-choice rows, failed requests and answers without a value | `build_frame.py` l.359; `src/vnsoc/analysis/atom_rules.py` l.356 (`_item_value`) |
| `retrieved_ids` | list of chunk ids on A2 rows, otherwise empty | `build_frame.py` l.598 |
| `truncated` | bool: finish reason `length`, or without a finish reason output tokens >= max_tokens | `build_frame.py` l.513, l.613 |
| `order_variant`, `k_mcq` | integers; `k_mcq` is 0 on short rows | `build_frame.py` l.616, l.617 |
| `side` | `foreign`, `decoy` or empty string; set only for one-valued graded answers to `num` and `bp` items | `build_frame.py` l.619 to l.629; `atom_flags.py` l.186 |
| `s1`, `s2`, `s3`, `s1_input_missing`, `s2_input_missing` | 0.0 or 1.0 on served A2 short rows, missing elsewhere | `build_frame.py` l.643 to l.652 |
| `consistency` | share in [0, 1] on A2 rows with sampled answers, missing elsewhere (always missing in the factory, which draws no sampled answer) | `build_frame.py` l.33, l.648 |
| `group_signal` | `agree`, `disagree` on graded A2 short rows, missing elsewhere | `src/vnsoc/analysis/confirmatory.py` l.78 (`RQ3_GROUPS`); `build_frame.py` l.35, l.703 |
| `conflict_status` | `conflict`, `concordant`, `no_counterpart`, `indistinguishable` | `grade.py` l.937; `confirmatory.py` l.107 (`STATUSES`) |
| `value_kind` | `num`, `bp`, `drugs`, `cat`, `schedule` (145, 12, 82, 2 and 1 of the 242 H1 items) | `atom_flags.py` l.474 (`atom_covariates`) |
| `k_foreign` | integer >= 1 on H1 items: the number of conflicting foreign values | `atom_flags.py` l.81 |
| `conflict_family`, `guideline` | cluster ids of the frozen atoms (191 and 23 on the H1 items) | `atom_flags.py` l.474 |
| `split` | `ref`, `cal`, `test`, `no_question` | `build_frame.py` l.67 (`SPLITS`), l.241 |
| `in_h1`, `in_h2`, `in_h3`, `in_h4`, `in_dr3`, `in_u`, `in_rq3` | bool, per atom | `build_frame.py` l.251 to l.257 |
| `errata`, `errata_reason` | bool; reason or empty string | `build_frame.py` l.245 |
| outcomes columns | 0.0 or 1.0, with the weights named in section 4; `graded` False = no label | `extension.py` l.105 to l.123 |
| required by the registered estimators | `model`, `atom_id`, `conflict_family`, `guideline`, `language`, `condition`, `format`, `label`, `decoy_match`, `foreign_systems`, `conflict_status`, `us_unique`, `k_foreign`, `has_decoy` | `confirmatory.py` l.105 (`REQUIRED`) |
| registered interval | `cluster_interval(primary="conservative")`, `N_BOOT = 10_000`, `BOOT_SEED = 20261001` | `confirmatory.py` l.243, l.91, l.92, l.94 |

The types of every column are in the fixtures; the table above gives the values only.

## 7. What a builder must not do

1. Do not read a row of an answer frame or of model output while building: no `pd.read_parquet` on
   `data/processed/analysis_main*/`, `data/processed/grades_v1.parquet`, `data/processed/analysis_extension/` or
   anything under `data/runs/`. Column names and types come from the fixtures, from `a7.schema_of(path)` or from the
   code that builds the frames. Tests use the frames of `a7` only.
2. Do not read an answer frame in a driver except with `gate.read_frame(g, which)`, where `g` is what the gate
   returned in the same command.
3. Do not call `vnsoc.numbers.put` in a command before `gate.require_filed` or `gate.extension_gate` has returned in
   that command. Call it as `numbers.put(..., root=g.root)`; do not import `put` by name.
4. Do not write a second implementation of the three checks (filed, summary, once), and do not reorder them: an
   extension command starts with `gate.extension_gate(out_path, a.rerun, root)` and stores the returned mapping, with
   `g["run_once"]` under the top-level key `"run_once"` of its JSON output.
5. Do not pass `caller=` to the gate, do not catch `gate.Refused` in order to go on, and do not add an option, an
   environment variable or a default that lets a gated command run without the gate.
6. Do not call the gate from inside a function that registered analysis code calls back: that file would be on the
   stack and is not in the hash list. Call it in the first line of the command.
7. Do not create `configs/addendum7.yaml`, `configs/addendum7_amendments.yaml` or
   `prereg/addenda/addendum_7_filed.json` in the repository, and do not run `hashes --write` there. Tests create them
   in a throw-away root with `a7.make_root`. Only the author creates the filing record.
8. Do not let a test write the real registry `results/numbers.json`: use `a7.temp_registry(monkeypatch, root)` in
   every test that can reach a `put`, and assert that `a7.real_registry_sha256()` did not change.
9. Do not edit the gate, the factory or the fixtures, and do not add another shared code file. Report what is
   missing; the owner of this task changes them.
10. Do not make a command depend on a file that section 7 of the addendum does not list without reporting it: a path
    in `need=` that the hash list lacks is refused, and a file the command reads without `need=` is not pinned.
11. Do not rely on a row-dependent type of an extension table (section 4), and do not use `x or ()` on a list column
    of a frame that did not come from `gate.read_frame`, `a7` or `gate.list_columns`.
12. Do not build the strict index more than once per test process on the frozen atoms: `a7.strict_index(fz)`.
13. Do not give a real driver an option that changes the number of resamples. Functions take it as a parameter;
    the driver passes `confirmatory.N_BOOT` and `confirmatory.BOOT_SEED`.
14. Do not write a file that is hashed, pinned or compared with `Path.write_text` without `newline="\n"`: on Windows
    it changes the line ends, and the SHA-256 with them. Use `write_bytes`.
15. Do not call a gated command in a test without `root=<throw-away root>` (section 1.4, "Roots").
16. Do not report a number that came from a frame of `a7` as a result. It is synthetic.
