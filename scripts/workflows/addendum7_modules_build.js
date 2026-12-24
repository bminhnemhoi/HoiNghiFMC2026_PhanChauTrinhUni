export const meta = {
  name: 'addendum7-modules-build',
  description: 'Build the gate and the analysis modules S1 to S6 of the Addendum 7 plan with tests on synthetic frames only (no answer row is read, no result is computed, no registry key is written)',
  phases: [
    { title: 'Foundation', detail: 'gate module, schema fixtures, synthetic frame factory, interface note' },
    { title: 'Modules', detail: 'S1, S2 part B, S3, S4, S5, S6: one builder each, disjoint files' },
    { title: 'Size', detail: 'S2 part A (size simulation), after S1, S2 part B and S3' },
  ],
}

const R = 'review/method_upgrade_2026-12-23'
const B = 'review/addendum7_build_2026-12-24'
const SCR = 'C:\\Users\\Admin\\AppData\\Local\\Temp\\claude\\s\\921890872118\\scratchpad\\a7'
const COMMON = `
Repository: d:\\phan chau trinh _ y khoa (vn-soc-audit), branch t8/gpu-cue-session (24 December 2026). You are an AI agent; say so in every report you write and never state that a person checked something. The author is referred to as "the author" or "they".
The work: Addendum 7 (a draft, not filed) adds analyses of answers that are already stored. The plan is ${R}/stored_upgrades_spec_v2.md (section 0: rules for all modules; one section per analysis S1 to S7; "Order of work and dependencies": what may run before the filing record). The addendum text is ${R}/addendum7_draft_stored.md. Where the two differ the addendum governs: report each difference you find, do not settle it silently. Open questions for the author are listed at the end of the plan; where one touches your module, build the default the plan states and list it.
State: no module of S1 to S7 exists yet. The deposit primitives exist and are tested: src/vnsoc/run/filing7.py, tests/test_filing7.py. configs/addendum7.yaml does not exist. The addendum is not filed: prereg/addenda/addendum_7_filed.json does not exist and only the author may ever create it. The answers of the eleven extension models are ungraded and blinded. The main study is graded and reported.
Rules for every builder:
- You write code and tests. You compute NO result on real answers. Do not read any ROW of an answer frame or of model output: data/processed/analysis_main/*.parquet, data/processed/analysis_main_dr9/*.parquet, data/processed/grades_v1.parquet, data/processed/analysis_extension/ (does not exist yet), anything under data/runs/. Never open a .jsonl under data/runs/. For column names and types use the schema fixtures and the frame factory of the foundation step (below), or pyarrow.parquet.read_schema(path), which reads no row, and the code that builds the frames (src/vnsoc/analysis/build_frame.py; the registered src/vnsoc/analysis/extension.py and scripts/analysis/extension.py, read-only). Tests use synthetic frames only.
- You MAY read: the frozen atoms and questions (build_frame.load_frozen), audit files, configs, the registry results/numbers.json and stored result files (numbers already reported).
- A command that the table of the plan marks "yes" (it reads no answer frame) may be run on the real frozen atoms to check your code against the counts the plan states, but write its output under your scratch folder through an --out option, NOT to its place in the repository: the official files are produced once, later, after the modules are reviewed.
- No registry key before the filing record: every command that calls vnsoc.numbers.put calls the gate first, and so does every command that reads an answer frame. A test shows the refusal for each such command in a temporary root without a record. No test writes to the real registry (results/numbers.json): use a temporary registry.
- Each extension command refuses to run unless results/extension/summary.json exists and refuses when its own output exists unless --rerun REASON is given; the reason is stored in the output. A test shows both refusals. Use the gate helpers for this; do not write a second implementation.
- Intervals come from the registered functions the plan names (for example confirmatory.cluster_interval(primary="conservative"), 10,000 resamples, seed 20261001). Functions take the number of resamples as a parameter so that tests are fast; in the real folders the driver uses the registered number and offers no option to change it.
- Fixed sentences, verbs, labels and table layouts are copied from the addendum draft exactly; keep each as one constant and add a test that the draft file contains it (normalise line breaks only). Results enter sentences only through registry keys; type no result digit in a sentence.
- Never edit: files listed in configs/registered_inputs.yaml (import them), src/vnsoc/run/filing.py, src/vnsoc/run/filing7.py, configs/extension.yaml, configs/models.yaml, data/frozen/, existing files under prereg/, docs/01*, docs/02*, docs/03*, the plan and the addendum draft (report needed changes instead).
- Other agents work in this repository at the same time. Edit ONLY the files your task names as yours. Never touch: manuscript/, docs/, state/, anything with "cue" in its path, kaggle/, scripts/kaggle_t4.py, src/vnsoc/analysis/extension_companion.py and its driver and test.
- Do not commit, push, stash, checkout or reset. Do not run "make verify" or the whole test suite. Contact no outside service.
- Every Python run: export PYTHONUTF8=1 PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1; Python is .venv/Scripts/python.exe -B (Windows, Git Bash). Pytest: "-p no:cacheprovider --basetemp <folder under your scratch folder>". Ruff: "--no-cache". Drive C: has only 8 GB free: keep your scratch folder under 200 MB and delete pytest temp folders after a run. Scratch root: ${SCR}\\<your own folder>. The machine is shared: at most two processes at a time; your test file must run in under 60 seconds.
- Each module is three files: src/vnsoc/analysis/<name>.py (functions; no command line), scripts/analysis/<name>.py (the commands of the plan), tests/test_<name>.py. Write no other shared code file; shared helpers belong to the foundation step. New files use LF line endings and UTF-8. No "sed -i".
- Write your report file ${B}/<name>.md as you go, so the work can be resumed if you are stopped. It has: a table "clause of the plan or addendum -> function -> test"; every difference between plan and addendum that you met and what you built; every open question of the author that touches the module and the default built; the commands and their options; what was run on real atoms and the counts it gave against the counts the plan states; the last line of pytest and of ruff; what is not done.`

const REPORT_SCHEMA = {
  type: 'object',
  properties: {
    report_file: { type: 'string' },
    summary: { type: 'string', description: 'what was built, at most 400 words' },
    interface: { type: 'string', description: 'functions, commands, files and options other agents need, exact names' },
    differences: { type: 'array', items: { type: 'string' }, description: 'differences between plan and addendum, or defects of either, one per entry' },
    tests: { type: 'string' },
    not_done: { type: 'string' },
    files_changed: { type: 'array', items: { type: 'string' } },
  },
  required: ['report_file', 'summary', 'interface', 'differences', 'tests', 'not_done', 'files_changed'],
}
const short = (r, n) => r ? JSON.stringify({ summary: r.summary, interface: r.interface, not_done: r.not_done }).slice(0, n) : 'this step did not return; read its report file and its code'

phase('Foundation')
const found = await agent(`${COMMON}

Task: the foundation that the other builders use. Your files: src/vnsoc/analysis/addendum7_gate.py, tests/test_addendum7_gate.py, tests/addendum7_frames.py (frame factory, imported by the other tests), tests/fixtures/addendum7/ (schema fixtures), ${B}/INTERFACE.md, ${B}/addendum7_gate.md (your report). Scratch: ${SCR}\\gate.
Read first: section 0 of the plan; sections 1.3, 1.4 and 7 of the addendum draft; src/vnsoc/run/filing7.py and tests/test_filing7.py; src/vnsoc/analysis/extension_companion.py (an existing user of filing7: do not edit it, but stay consistent with how it calls the primitives).
1. src/vnsoc/analysis/addendum7_gate.py:
   - require_filed(root=None, need=()): calls filing7.require_filed, then filing7.require_hashes with the hash list of configs/addendum7.yaml and with the caller's module, its driver and this gate as need (design how a caller names itself so that it cannot forget its own files; a test shows that a module missing from the list is refused).
   - Amendments, as the plan and the addendum state them: configs/addendum7_amendments.yaml (file, old SHA-256, new SHA-256, DECISIONS number, reason, date); the gate accepts the amended hash in the place of the old one and prints the entry; the amendments file is not in the hash list; an entry with a missing field, an old hash that is not the listed one, or a file that is not listed is refused. If filing7.require_hashes cannot express this without an edit of filing7.py, do it in the gate (compute the effective list, then call the primitive) and say so.
   - require_summary(root): refuses unless results/extension/summary.json exists. run_once(out_path, rerun): refuses when the output exists unless a non-empty reason is given; returns what the caller stores in its output. One helper that an extension command calls to get all three checks in the fixed order (filed, summary, once).
   - The list of files of section 7 of the addendum draft as one constant (new code and constants; files computed before filing; plan and wording files; deposit record and companion display), with a test that compares it with the tables of the draft, and two commands under "python -m vnsoc.analysis.addendum7_gate": "hashes" (prints, and with --write writes, configs/addendum7.yaml in the format filing7.listed_hashes reads; refuses when a listed file is missing; refuses to overwrite once the filing record exists) and "check" (verifies the list against the files and prints each mismatch). Do NOT write configs/addendum7.yaml in the repository now: tests use temporary roots.
   - No registry call in this module.
2. Schema fixtures and frame factory:
   - tests/fixtures/addendum7/main_frame_schema.json and frozen_frame_schema.json: column names and types of data/processed/analysis_main_dr9/frame.parquet and data/processed/analysis_main/frame.parquet, taken with pyarrow.parquet.read_schema only (no row is read; say so in the fixture). The same for samples.parquet of analysis_main_dr9 if a module of S1 to S6 needs it (check the plan). A test, skipped when the parquet file is absent, checks that each fixture equals the real schema.
   - The graded extension tables do not exist yet (data/processed/analysis_extension/frame.parquet and outcomes.parquet). Derive their columns from the registered code that writes them (scripts/analysis/extension.py grade; src/vnsoc/analysis/extension.py outcomes and confirmatory) and from the synthetic frames that the existing extension tests build (grep tests/ for analysis_extension, outcomes, core_models). Write extension_schema.json with a note on how each column was derived.
   - tests/addendum7_frames.py: functions that return synthetic frames with exactly these schemas and with value domains taken from code and configs (labels of the grader, condition names, language codes, model keys of configs/models.yaml and configs/extension.yaml, developer and family columns), built on the REAL item ids, families and guidelines of the frozen atoms when asked (so that a partition by items joins) or on a small invented set, with a seed and with parameters for effect sizes. main_frame(...), frozen_frame(...), extension_tables(...), and a helper that writes them into a temporary root in the folder layout the drivers read, together with a filing record, an addendum text and a hash list that pass the gate (so that every other test can open the gate in one line), and a variant without the record. A test shows that the frames have the fixture schemas.
3. ${B}/INTERFACE.md: exact names and signatures of everything above, a ten-line example of a driver command that reads a frame behind the gate and writes keys, a ten-line example of a test that uses the temporary root, the list of value domains you used with the code line each comes from, and what a builder must not do (the rules above in one list).
Run tests/test_addendum7_gate.py, tests/test_filing7.py and ruff on your files.`, { label: 'build:gate-and-frames', phase: 'Foundation', schema: REPORT_SCHEMA, agentType: 'general-purpose' })

const F = `
Foundation step (done by another AI agent just now): read ${B}/INTERFACE.md first and use its gate helpers, schema fixtures and frame factory; do not edit them. If something you need is missing there, build it inside your own test file and list it in your report under "Missing in the foundation". Its returned summary:
${short(found, 5000)}`

const MODULES = [
  { key: 'strict_partition', label: 'S1', read: 'plan section S1; addendum sections 2.0, 2.1, 2.4 and 4.0, 4.1',
    cmds: 'partition (atoms only: the partition file, counts, handicap factors; the official output path is data/interim/addendum7/strict_partition_v1.csv), main (gated; with the recombination assertion), extension (gated; once, after E1 to E4)',
    extra: 'Keys sp.* and ext.sp.*. Check on the real frozen atoms that the partition gives the counts the plan states (clean 161 items, 129 families, 20 guidelines; ambiguous 81 items, 69 families, 20 guidelines; seven families in both; the handicap factors). If your counts differ, do not tune the rule to reach them: report the difference with the items involved.' },
  { key: 'e1_companions', label: 'S2 part B', read: 'plan section S2 part B; addendum sections 2.0, 2.2, 2.4, 6.3',
    cmds: 'sets (atoms only: the item sets of the three companions; official output data/interim/addendum7/companion_sets_v1.csv), extension (gated; once; it starts with the check against the registry key h1.b10_delta on the main frame)',
    extra: 'Keys ext.c.*. The check against h1.b10_delta reads the main frame behind the gate: test it on a synthetic frame only. Read the registered src/vnsoc/analysis/extension.py to follow how E1 forms the developer-balanced mean and core_models; import, do not copy.' },
  { key: 'conflict_doubt', label: 'S3', read: 'plan section S3; addendum sections 4.0, 4.2',
    cmds: 'audit (reads audit files and frozen atoms only: part a, the bounds of part b, the doubt strata file; official output data/interim/addendum7/doubt_strata_v1.csv), delta (gated: part c and the tipping point of part b)',
    extra: 'Keys dbt.*. Find the audit files the plan names; if one is missing on disk, stop that part and report it. The audit command computes descriptive counts from audit files; run it on the real audit files into your scratch folder and report whether the counts the plan states are reproduced.' },
  { key: 'decoy_balance', label: 'S4', read: 'plan section S4; addendum sections 4.0, 4.3, 6.4',
    cmds: 'table (atoms only: both pairs of counts and both cross tables; official output results/tables/decoy_balance.csv), and the command that writes the keys bal.* (gated)',
    extra: 'The plan fixes the test: both pairs of counts (196 and 119; 204 and 119) and both cross tables; the second version equals matches_other_record item by item. Check these on the real frozen atoms.' },
  { key: 'blindspot', label: 'S5', read: 'plan section S5; addendum sections 2.0, 2.3, 2.4, 4.0, 4.5',
    cmds: 'main (gated: the main-model rows with the A5.7 reproduction assertion on the frozen frame), extension (gated; once; the rows C_u, C_d and J and the supplementary table of nine rows)',
    extra: 'Keys ext.bs.* and the keys the plan names for the main-model rows. Addendum 5 code is registered (src/vnsoc/analysis/addendum5.py, configs/addendum5.yaml): import it. The A5.7 reproduction assertion compares with registry keys that exist; in tests it runs on a synthetic frame with a temporary registry. The minimum of ten decoy pairs and the exact binomial interval widths are stated in the plan: implement and test them.' },
  { key: 'h4_signals', label: 'S6', read: 'plan section S6; addendum sections 4.0, 4.4',
    cmds: 'run (gated: H4 without the citation check)',
    extra: 'Keys h4x.*. Find how the registered H4 is computed (results_main, confirmatory; results/main_dr9/results.json holds main.h4_*); the function called with the citation check switched on must reproduce the registered computation on a synthetic frame (compare with the registered function, not with a number).' },
]

phase('Modules')
const built = {}
const proms = MODULES.map(m => agent(`${COMMON}
${F}

Task: build analysis ${m.label}, module "${m.key}". Your files: src/vnsoc/analysis/${m.key}.py, scripts/analysis/${m.key}.py, tests/test_${m.key}.py, and your report ${B}/${m.key}.md. Scratch: ${SCR}\\${m.key}.
Read first: ${m.read}; section 0 and "Order of work and dependencies" of the plan; section 1.3 of the addendum.
Commands of the driver: ${m.cmds}.
${m.extra}
Build every estimand, item set, interval rule, printed field, table layout, key and fixed sentence that these sections fix, and nothing more. Each row names its interval rule. Where the text leaves a choice open, take the reading closest to the registered analysis it mirrors, mark it in the code with a comment that cites the section, and list it in the report as a difference or an open point.
Tests: every function on synthetic frames with a known answer (build the frame so that the estimand is known by construction); each refusal of the gate; the labels (post hoc and exploratory for main-study rows; pre-specified, not independent of the main results, for extension rows; the E1-not-supported clause); the fixed sentences against the draft; key names and counts. Then make at least eight mutants of your module on scratch copies (an item set, a weight, a sign, an interval rule, a label, a gate call, a key name, a sentence) and show in the report that your tests catch each; a survivor gets a new test.
Final: pytest on your test file (under 60 seconds), ruff on your three files.`, { label: `build:${m.key}`, phase: 'Modules', schema: REPORT_SCHEMA, agentType: 'statistician' }).then(r => { built[m.key] = r; return r }, e => { built[m.key] = null; log(`${m.key}: failed (${String(e && e.message || e).slice(0, 120)})`); return null }))

const need = ['strict_partition', 'e1_companions', 'conflict_doubt']
const pSize = Promise.all(need.map(k => proms[MODULES.findIndex(m => m.key === k)])).then(rs => agent(`${COMMON}
${F}

Task: build analysis S2 part A, module "size_extension" (the size of the E1 rule, simulated before grading; the power lines of S1 and S3). Your files: src/vnsoc/analysis/size_extension.py, scripts/analysis/size_extension.py, tests/test_size_extension.py, and your report ${B}/size_extension.md. Scratch: ${SCR}\\size_extension.
Read first: plan section "S2, Part A" in full; addendum section 3 (its table has brackets that this module's output fills); section 0 and "Order of work and dependencies" of the plan; the registered src/vnsoc/analysis/extension.py and configs/extension.yaml (the E1 rule that is simulated: import it, do not copy it).
Command: simulate (reads the frozen atoms, configs/extension.yaml, the partition file, the companion sets file and the doubt strata file; writes results/tables/size_extension.csv; no answer is read), and the command that writes the keys size.e1.* (gated).
The three input files are produced by the atoms-only commands of three modules built just now by other AI agents (their returned summaries are below; their reports are in ${B}/). Produce the three files in YOUR scratch folder by running those commands with their --out option, and run your simulation on them into your scratch folder: this is allowed, it reads no answer. Do not write the official files in the repository. Time one small run and state how long the full simulation of the plan takes on this machine with at most four processes; if it is over 45 minutes, do not run it in full now: report the time and run a reduced version that is clearly marked as a check of the code. Seeds fixed and documented; the generator and every scenario exactly as the plan states them; the table has exactly the rows and columns of addendum section 3.
Tests: the generator against known moments; a null scenario gives a rejection rate near the nominal level within Monte Carlo error on a small run; the table layout against the addendum; the gate refusal of the key command; at least eight mutants caught.
Final: pytest on your test file (under 60 seconds; mark any longer simulation test so that it does not run by default and say how to run it), ruff on your three files.

Summaries of the three modules you depend on:
${need.map((k, i) => `${k}: ${short(rs[i], 2500)}`).join('\n')}`, { label: 'build:size_extension', phase: 'Size', schema: REPORT_SCHEMA, agentType: 'statistician' })).catch(e => { log(`size_extension: failed (${String(e && e.message || e).slice(0, 120)})`); return null })

await Promise.all(proms)
const size = await pSize
const pick = r => r ? { report_file: r.report_file, summary: r.summary, differences: r.differences, tests: r.tests, not_done: r.not_done, files_changed: r.files_changed } : null
return { foundation: pick(found), modules: Object.fromEntries(MODULES.map(m => [m.key, pick(built[m.key])])), size_extension: pick(size) }
