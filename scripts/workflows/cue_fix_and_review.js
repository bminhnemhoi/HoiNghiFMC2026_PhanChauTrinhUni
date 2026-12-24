export const meta = {
  name: 'cue-fix-and-review',
  description: 'Apply the verified fixes to the cue-session analysis, review the new Kaggle runner independently, re-run the design simulation under the revised rule, write the deposit-ready plan text, then verify everything from three lenses and fix',
  phases: [
    { title: 'Apply', detail: 'analysis fixes and tests (one writer); runner and kernel reviewed in parallel (read-only)' },
    { title: 'Simulate', detail: 'design simulation under the revised rule; spec, config notes and plan text' },
    { title: 'Verify', detail: 'rule and tests; runner integration; spec, code, config and plan agree' },
    { title: 'Fix', detail: 'apply findings, final test runs' },
  ],
}

const R = 'review/method_upgrade_2026-12-23'
const SCR = '<absolute path of a scratch folder outside the repository>'
const COMMON = `
Repository: d:\\phan chau trinh _ y khoa (vn-soc-audit). You are an AI agent; say so in anything you write and never state that a person checked something.
The cue session: a planned, not yet run, session of three small open models on Kaggle T4 (9 cells x 242 items) to test whether naming the matching foreign guideline moves answers more than naming a mismatched one. Design: ${R}/cue_session_spec.md. Constants: configs/cuespec.yaml (sentences_approved: false; the author has not approved three new Vietnamese sentences). Request builder (committed, verified): src/vnsoc/run/cuespec.py. Analysis (untracked, under revision): src/vnsoc/analysis/cuespec.py, scripts/analysis/cuespec.py, scripts/analysis/cuespec_design_sim.py, tests/test_cuespec_analysis.py. Runner (untracked, new): experiments/cue/run_cue.py, src/vnsoc/run/cuegate.py, kaggle/cue_kernel.py, scripts/kaggle_t4.py (render-cue), tests/test_cue_runner.py, experiments/cue/RUNBOOK.md, experiments/cue/README.md. Nothing has been filed, pushed to Kaggle or run; the plan record experiments/cue/plan_filed.json does not exist and only the author may ever create it.
Rules for every step:
- Run no model, call no Kaggle or Modal command, contact no outside service, send no study question anywhere. Never set sentences_approved to true. Never create experiments/cue/plan_filed.json or prereg/addenda/addendum_7_filed.json in the repository (tests use temporary folders).
- NEVER open any .jsonl under data/runs/extension/, data/runs/backup_D104/ or data/runs/extension/claude/raw/ (blinded answers).
- Never edit: files listed in configs/registered_inputs.yaml, src/vnsoc/run/engine.py, src/vnsoc/run/filing.py, configs/models.yaml, configs/extension.yaml, data/frozen/, existing files under prereg/, the committed request files under experiments/cue/inputs/, src/vnsoc/run/cuespec.py (the committed builder; if a change there seems needed, report it instead).
- Other agents own these right now; do not touch: manuscript/ (all), configs/venue_jamia.yaml, src/vnsoc/run/filing7.py, src/vnsoc/analysis/extension_companion.py, scripts/analysis/extension_companion.py, tests/test_filing7.py, tests/test_extension_companion.py, ${R}/stored_upgrades_spec*.md, ${R}/addendum7_draft_stored.md, ${R}/refs_added.md, docs/DECISIONS.md, docs/LOG.md, docs/HANDOFF.md.
- Do not commit or push. Do not run "make verify" or the whole test suite.
- Drive D: is nearly full (it reached zero an hour ago). Every Python run: export PYTHONUTF8=1 PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1. Pytest: "-p no:cacheprovider --basetemp <folder under ${SCR}>". Ruff: "--no-cache". All scratch and all large outputs go under ${SCR}\\<your own folder>. After each Edit or Write, check the file is whole (line count, last line).
- Environment: Windows, Git Bash; Python is .venv/Scripts/python.exe. No "sed -i" (mixed line endings: keep each file's endings).
- No digit for a result typed by hand in any sentence that will be printed; results go through registry keys.`

const FIND_SCHEMA = {
  type: 'object',
  properties: {
    verdict: { type: 'string', enum: ['pass', 'pass_with_fixes', 'fail'] },
    findings: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          severity: { type: 'string', enum: ['blocker', 'major', 'minor'] },
          file: { type: 'string' },
          where: { type: 'string' },
          problem: { type: 'string' },
          evidence: { type: 'string' },
          fix: { type: 'string' },
        },
        required: ['severity', 'file', 'where', 'problem', 'evidence', 'fix'],
      },
    },
    checked: { type: 'string' },
    not_checked: { type: 'string' },
  },
  required: ['verdict', 'findings', 'checked', 'not_checked'],
}

const RUNNER_NOTES = `
Notes from the builder of the runner about the analysis side (not yet applied):
1. scripts/analysis/cuespec.py: --first-request-at is typed by hand. Read it from the run: the minimum first_request_at of the three <model>.stats.json. Refuse the label "prespecified" when any of the three is null or carries first_request_at_note.
2. src/vnsoc/analysis/cuespec.py plan_record: call vnsoc.run.cuegate.plan_record so there is one reader (map PlanError to the analysis error class). cuegate.require_plan is stricter for an OSF record (filed_at must be ISO-8601 with a zone and earlier than now); the record keys "inputs" and "requests_sha256" are read only by cuegate; the analysis could also check them and the plan.record_sha256 and inputs that each stats file stores.
3. scripts/analysis/cuespec.py complete_rows uses engine.is_ok, so an answer cut off three times counts as an answer (stats key cut_off_in_use; in a RunRecord finish_reason None with no error).
4. scripts/analysis/cuespec.py load_session dates the records by file modification time; the stats first_request_at or the session started_at is the run date.
5. The plan text must live under experiments/cue/ (the Kaggle bundle refuses review/ and manuscript/).`

phase('Apply')
const [apply, runnerReview] = await parallel([
  () => agent(`${COMMON}

Task (single writer of the analysis files): apply the verified fixes of ${R}/cue_analysis_verify.md to src/vnsoc/analysis/cuespec.py, scripts/analysis/cuespec.py, tests/test_cuespec_analysis.py and configs/cuespec.yaml. Read that report in full first: Appendix A (12 findings with exact fixes) and Appendix E (patches E1 to E9 and the tests, already run by the reviewer on scratch copies). Read the spec ${R}/cue_session_spec.md sections 7 to 9 and 12 and src/vnsoc/run/cuegate.py.
Apply all of these:
(1) Patches E1 and E2 (plan gate: status "estimate only" and no sequence sentence when the run cannot decide; --put refused unless the plan record is dated before the first request; wording() gets status exploratory_late_plan for a late or undated plan, both record kinds compared with the first request; in the real folders the driver calls the approval check and insists on the fixed number of bootstrap draws; left join in the bridge with n_session_only; contiguous arrays) and the driver gates of finding A.9 (an absent .sha256 must not pass; --dry-run writes nothing; outcome frames are not written before extraction is complete; fix the docstring command).
(2) Tests E4, E5, E6, the replacement block E7, E8 and E9, and the two expectation changes the report names. After applying, re-create the five surviving mutants of the report (m14, m16, m24, m25, m26) and the driver mutants d04, d08, d09 on SCRATCH COPIES and show that the tests now fail on each; report the table.
(3) Finding A.8: implement px_label_flags and the keys cue.px.n_multi_group, cue.px.n_shared_group and the descriptive C2 split (cue.c2.{est,ci,n_pairs}.single and .multi, no P value, no decision), wired into the driver, with the two tests of the report. The counts on the committed request files must come out as 87 rows and 10 items (assert this in a test that reads experiments/cue/inputs/).
(4) The notes from the builder of the runner, items 1 to 4:${RUNNER_NOTES}
    For item 2 make vnsoc.run.cuegate.plan_record the only reader. For item 1 implement first_request(raw_dir, models) as in report A.4 and refuse a hand-typed time in the real folders. For item 3: look at how the registered extension analysis treats a cut-off answer (column "truncated" in src/vnsoc/analysis/extension.py outcomes(), read-only) and follow the same treatment; print the count per model and cell under keys cue.cutoff.<model> (a count, no decision), and state the treatment in a comment that cites the registered function. For item 4 use the run date from the stats.
(5) Two design changes that the reviewer left to the author. The author has not decided; implement the recommended option as a CONFIG value so that the other option is a one-line config change before the plan is filed, and never a code change:
    - configs/cuespec.yaml: under the decision rule add "require_guideline_interval: true" (finding A.1 option b: a contrast rejects only if the sign-flip P is below alpha AND the family interval lower limit is above zero AND the guideline-cluster interval lower limit is above zero). With false the rule is the two-condition rule of today. The module reads the value; tests cover both values (with false, every existing expectation of the two-condition rule must hold unchanged).
    - configs/cuespec.yaml: the A/A control gets "level: 0.9875" (finding A.2, patch E3: four intervals, at most 0.05 together); the driver notes print the level actually used. Tests cover 0.95 and 0.9875.
    Put a comment above each value: "AI recommendation of 24 December 2026, awaiting the author's decision before the plan is filed; see ${R}/cue_analysis_verify.md A.1 / A.2".
(6) A new sub-command "file" in scripts/analysis/cuespec.py for the AUTHOR to run after the plan is deposited: "file --url <OSF address> --filed-at <ISO time with zone> [--plan experiments/cue/plan_v1.md]" writes experiments/cue/plan_filed.json with url, filed_at, plan, sha256 of the plan text, inputs {file name: sha256} for the files of experiments/cue/inputs/, requests_sha256, config_sha256 of configs/cuespec.yaml, recorded_at. It refuses when sentences_approved is not true, when the address is not under https://osf.io/, when the time has no zone or is in the future, and when a record exists (no overwrite). Tests in temporary folders only. The record it writes must be accepted by cuegate.require_plan and by the runner's gate (test this with the runner's own function).
(7) Finding A.6 side note: scripts/analysis/grader_identity.py line 71, exclude the "cue" folder from the glob (first confirm the file is not in configs/registered_inputs.yaml; if it is, do not edit and report).
(8) Finding A.11 (number format in the fixed sentences) only where it is a format flag on a placeholder (|en) and a consistent scale; the sentences' words stay as in spec section 9. Report the exact old and new sentence strings so the spec can be updated to match.
Then run: tests/test_cuespec_analysis.py, tests/test_cuespec_build.py, tests/test_cue_runner.py, tests/test_kaggle_smoke.py (adapt in tests/test_cue_runner.py only the expectations that the single plan reader or the new wording status change on purpose, and list each), the registered-hash test (grep tests/ for registered_inputs), and ruff on every file you touched.
Return: per numbered item what was done (file and lines), the mutant table, each test file's last line, every expectation changed on purpose, the old and new sentence strings of item 8, and anything you could not do.`, { label: 'apply:analysis-fixes', phase: 'Apply', agentType: 'statistician' }),
  () => agent(`${COMMON}

Task (independent review of the new runner; read-only: write nothing in the repository; scratch under ${SCR}\\cue_runner_review). Files: experiments/cue/run_cue.py, src/vnsoc/run/cuegate.py, kaggle/cue_kernel.py, the render-cue part of scripts/kaggle_t4.py (git diff shows it), tests/test_cue_runner.py, experiments/cue/RUNBOOK.md. Compare with the registered runner extension/run_extension.py (read-only) and the committed smoke kernel kaggle/smoke_t4.py. Another agent is editing the ANALYSIS files and may adjust a few expectations in tests/test_cue_runner.py while you work: review the runner code, and for the tests judge what they cover.
Try to break each claim; give evidence (your own short scripts with a fake server on localhost in the scratch folder are allowed; no real model, no network beyond localhost):
1. No study request can be sent before all of: the sentences are approved, a valid plan record exists, the input hashes equal the record, the model pins match, the hardware check passes. Look for any path (flags, resume, retry passes, --limit, --check, --gate, the kernel's lanes, environment variables, a second model on the same GPU) that reaches server.chat with a study row without the gates. In kernel mode "check" no study row may ever be sent.
2. Resume and repair: a killed run resumes without duplicate or lost requests; a cut-off row is retried at most three times and the stored rows are never rewritten; an output file from another request file is refused; request ids of the nine cells are unique (A0 and A0b must not collide) and never collide across models.
3. Determinism and provenance: options sent to the server equal configs/cuespec.yaml and the registered engine settings; the stats record first_request_at before the first study request, the plan record hash, the input hashes, the engine and model pins; .sha256 is written only when it should be.
4. Kaggle safety: nothing can make a dataset or kernel public (search for -u, --public, is_private, "isPrivate"); no secret, token, account name or email is written to a file, a log or the bundle; the bundle contains no blinded data, no data/runs/, no review/ or manuscript/ text, no foreign guideline text; the time budget stops the kernel inside the session limit; a failure writes session.json and exits non-zero.
5. The tests: run tests/test_cue_runner.py and tests/test_kaggle_smoke.py (report the last line); then make 10 mutants of your own on scratch copies in the gate order, the resume logic and the kernel mode guard, and report which survive.
6. RUNBOOK: every command exists and matches the code's flags; the steps that only the author may do are marked; nothing tells the reader to make something public or to run before the plan is on record.
Default to reporting a problem when unsure.`, { label: 'review:runner', phase: 'Apply', schema: FIND_SCHEMA, agentType: 'integrity-auditor' }),
])

phase('Simulate')
const sim = await agent(`${COMMON}

Task: bring the design simulation, the spec and the plan text in line with the revised analysis. The analysis files were just revised by another agent (report below); do not change src/vnsoc/analysis/cuespec.py or scripts/analysis/cuespec.py except to fix a defect you can demonstrate (report it).
(1) scripts/analysis/cuespec_design_sim.py: apply finding A.1 part 1 and finding A.12 of ${R}/cue_analysis_verify.md (six more size scenarios appended last so the existing seeds stay; corrected texts; the guideline interval alone reported; the cells where power is 1 by construction marked). Make the script report BOTH rules for every scenario: the two-condition rule and the three-condition rule (configs/cuespec.yaml require_guideline_interval), reading which one is the configured rule from the config. Add an A/A control block: the false-stop rate of the control at 0.95 and at the configured level under symmetric repeat noise (the reviewer's model in A.2: each answer of the duplicate block redrawn with probability q in 0.02, 0.05, 0.20). Keep seeds fixed and documented. Update the tests that count scenarios (the report names the lines).
(2) Run the simulation in full with the registered number of bootstrap draws (run it in the background with output redirected to a log under the scratch folder, and wait for it; if the full run would take more than 90 minutes, reduce the replicates per scenario, never the bootstrap draws, and state the replicates used and the Monte Carlo error). It writes results/cue/design_sim.json and ${R}/cue_design_sim.md (regenerate the report from the JSON; every number in the report comes from the JSON). The report must state plainly, for each rule: in how many size scenarios the rejection rate is at or below 0.025 plus its Monte Carlo margin, the largest rate and where, and the power in every power scenario; and it must NOT say a rule "holds its size" where a scenario shows otherwise.
(3) ${R}/cue_session_spec.md: update section 7 (decision rule: the three-condition rule as the configured rule, the two-condition rule as the alternative, with the simulated error rates and power of both, taken from the JSON), section 8 (A/A control at the configured level, with the simulated false-stop rates of both levels; the bridge on all session pairs), section 9 (the wording states, including the new late-plan state; sentence strings equal to the module's, see the applier's report), the list of registry keys (the PX counts, the split C2, the cut-off counts), the sentence about "the only caller of numbers.put", and section 12 (open points for the author): add two decisions the author must take before filing, each with both options, the numbers and the AI recommendation: (A) three-condition or two-condition rule; (B) A/A level 0.9875 or 0.95. Mark the changes with the date 24 December 2026 in a short "Changes" section at the end.
(4) Write experiments/cue/plan_v1.md: the deposit-ready plan text of the cue session in English, self-contained, derived from the spec and the config with no number that is not in one of them or in results/cue/design_sim.json. Sections: status and timing (nothing run; what exists; who decides); question and contrasts; cells, models, items, engine (Kaggle T4, pins by reference to configs/models.yaml and configs/cuespec.yaml); outcomes and grading (registered grader, how a cut-off answer is treated); the decision rule exactly as configured, the testing sequence, alpha; controls (A/A, bridge to stored answers, positive control) and what happens when each fails; the fixed sentences for every outcome, including the unfavourable ones and the estimate-only state; the simulated operating characteristics of the rule (from the JSON, both rules shown, the configured one named); deviations rule; what is not claimed (three small models, one prompt wording per cue, same items as the main study so no independent replication); files and SHA-256 table (request file, px_cues.jsonl, SHA256SUMS, configs/cuespec.yaml, the analysis module and driver, the runner, this plan) with the hash column filled by a command the text names (compute the hashes of the committed input files now; leave "[to be computed at filing]" for files still under revision); brackets "[author decision A]", "[author decision B]", "[date]", "[OSF URL]" where the author must fill in. No promotional words; do not use "confirm", "replicate" or "validate" for these analyses.
(5) Run tests/test_cuespec_analysis.py and ruff on the simulation script.
Return: the simulation table for both rules (size scenarios: rate, Monte Carlo margin; power scenarios), replicates used and run time, the A/A false-stop rates, the list of spec changes by section, the path and section list of the plan text with every bracket, and test results.

Applier's report:
${typeof apply === 'string' ? apply.slice(0, 7000) : JSON.stringify(apply).slice(0, 7000)}`, { label: 'simulate:design-and-plan', phase: 'Simulate', agentType: 'statistician' })

phase('Verify')
const verifiers = await parallel([
  () => agent(`${COMMON}

Task (lens: the rule and its tests; read-only, scratch under ${SCR}\\cue_final_a). The analysis was revised after the review ${R}/cue_analysis_verify.md. Check with your own runs:
1. Each of the 12 findings of that report: resolved, partly, not (one line each with evidence).
2. The decision rule in src/vnsoc/analysis/cuespec.py equals the configured rule of configs/cuespec.yaml for both values of require_guideline_interval, and equals spec section 7 and experiments/cue/plan_v1.md word for word in its conditions (strict inequalities, one-sided, alpha, sequence). Probe edge cases: P exactly at alpha, a lower limit exactly zero, a contrast with zero discordant guidelines, one guideline only.
3. Mutation: make at least 20 mutants of the module and 8 of the driver on scratch copies (rule conditions, interval levels, the bridge join, the label table, the plan gate, the put gate, first_request, the cut-off treatment, the PX split) and report which survive tests/test_cuespec_analysis.py. A surviving mutant that changes a printed result or a decision is a major finding with the test that would catch it.
4. The plan gate end to end in temporary folders: no record; record after the first request; record with no time zone; commit record; record with a wrong plan hash; record whose input hash differs; correct record. For each: the wording status, whether a decision is printed, whether --put writes keys.
5. The design simulation: recompute 6 scenarios of results/cue/design_sim.json with your own seeds (3 size, 3 power, at least 2 of the new heterogeneous-with-dependence scenarios) for both rules and compare within Monte Carlo error; check every number of ${R}/cue_design_sim.md and of the operating-characteristics section of experiments/cue/plan_v1.md against the JSON.
Default to reporting a problem when unsure.

Simulation step report:
${typeof sim === 'string' ? sim.slice(0, 5000) : JSON.stringify(sim).slice(0, 5000)}`, { label: 'verify:rule-and-tests', phase: 'Verify', schema: FIND_SCHEMA, agentType: 'rev-methods' }),
  () => agent(`${COMMON}

Task (lens: one system; read-only, scratch under ${SCR}\\cue_final_b). Check that the runner, the analysis and the documents fit together, in temporary folders with a fake server (localhost only):
1. End to end on a synthetic session: the author's "file" command of scripts/analysis/cuespec.py writes a plan record; the runner's gate (experiments/cue/run_cue.py --gate and the study path) accepts exactly that record; the runner writes stats; the analysis reads first_request_at from the stats and labels the run correctly; a record written AFTER the first request gives the late-plan wording and no decision. Show the commands and outputs.
2. One reader of the plan record: grep for any second parser of plan_filed.json; the keys the runner stores in stats (plan.record_sha256, inputs) and the keys the analysis checks agree.
3. The Kaggle bundle (scripts/kaggle_t4.py BUNDLE_PATHS, default_paths, bundle_files): it contains everything the runner imports at run time (try an import of the runner from a copy of the bundle alone, as the bundle test does) and experiments/cue/plan_v1.md when the record names it; it contains nothing from data/runs/, review/, manuscript/, .env, kaggle.json, state/.
4. Documents against code: experiments/cue/RUNBOOK.md, experiments/cue/README.md, ${R}/cue_session_spec.md and experiments/cue/plan_v1.md name the same cells, counts (242 items, 9 cells, 3 models, 6,534 requests), flags, file names, key names, thresholds and levels as configs/cuespec.yaml and the code; every command in the RUNBOOK parses with the script's --help; every SHA-256 printed in plan_v1.md equals the file on disk; no document says the plan is filed, the sentences are approved, or anything was run.
5. git status: no registered file changed (run the registered-hash test); list every file changed or created by the cue work so the committer has the full list; flag anything that must not be committed (outputs, secrets, account names: grep the new files for the Kaggle account name pattern in docs/LOG.md history is not needed; grep for "kaggle.com/" user paths, e-mail addresses and tokens).
6. Run tests/test_cue_runner.py, tests/test_cuespec_build.py, tests/test_kaggle_smoke.py and report the last lines.
Default to reporting a problem when unsure.

Runner review already done by another reviewer (for context, do not repeat it):
${runnerReview ? JSON.stringify({ verdict: runnerReview.verdict, findings: runnerReview.findings.map(f => `${f.severity}: ${f.file} ${f.where}: ${f.problem}`.slice(0, 260)) }).slice(0, 5000) : 'not available'}`, { label: 'verify:integration', phase: 'Verify', schema: FIND_SCHEMA, agentType: 'integrity-auditor' }),
  () => agent(`${COMMON}

Task (lens: the plan as a reader of a preregistration would judge it; read-only). Read experiments/cue/plan_v1.md and ${R}/cue_session_spec.md, with configs/cuespec.yaml and results/cue/design_sim.json beside them. You judge whether a skeptical methods reviewer could accuse the authors of leaving themselves room.
1. Researcher degrees of freedom: list every quantity, subgroup, exclusion, threshold, sentence or choice that is still open after reading the plan (for example which models count, what happens with a failed control, missing answers, cut-off answers, extraction failures, ties, a model that fails its pins on the day). Each open item is a finding with the exact sentence that would close it.
2. The claim matches the design: three small open models, one wording per cue, the same 242 items as the main study. Does any fixed sentence claim more (generality over models, a mechanism, "specific to the named guideline" without the bounds)? Quote and rewrite.
3. The two author decisions (rule with or without the guideline-interval condition; A/A level): is each option described fairly with its simulated error rate and power, and is the consequence of each for the printed sentences clear? Is the recommendation justified by the numbers in the JSON?
4. The controls: can a control failure be explained away after the fact? Is the order "controls first, contrasts after" enforced by the code or only promised?
5. Timing: is it clear what was known when the plan is filed (the main study is unblinded and its results are known; the stored answers of the same models and items exist), so that the session is described as a new run with a fixed plan and not as independent evidence?
6. Language: plain, no promotional words, no "confirm", "replicate", "validate"; every number traceable.
Report at most 20 findings, most serious first.`, { label: 'verify:plan-as-prereg', phase: 'Verify', schema: FIND_SCHEMA, agentType: 'rev-methods' }),
])
const vOk = verifiers.filter(Boolean)
const all = [...(runnerReview ? runnerReview.findings.map(f => ({ ...f, lens: 'runner review' })) : []), ...vOk.flatMap((v, i) => v.findings.map(f => ({ ...f, lens: ['rule and tests', 'integration', 'plan as preregistration'][i] || 'verify' })))]
log(`findings: ${all.length} (${all.filter(f => f.severity === 'blocker').length} blockers, ${all.filter(f => f.severity === 'major').length} major); runner review ${runnerReview ? runnerReview.verdict : 'missing'}; verifiers ${vOk.length} of 3`)

phase('Fix')
let fix = 'no findings'
if (all.length) {
  fix = await agent(`${COMMON}

Task: apply the findings below to the cue-session files (analysis, driver, simulation script, tests, runner, kernel, scripts/kaggle_t4.py render-cue, configs/cuespec.yaml comments and values named by a finding, ${R}/cue_session_spec.md, experiments/cue/plan_v1.md, RUNBOOK.md, README.md). You are the only writer in this step.
- Apply every blocker and major finding unless it is wrong: check it against the code and say why. Add a test for each code defect fixed. Apply minor findings that are one-line changes.
- Do not change the design beyond what a finding asks. The two author decisions stay open and config-driven. Do not set sentences_approved, do not create a plan record.
- If a fix changes the decision rule, an interval level, a scenario or a seed of the design simulation, re-run the affected part of the simulation and regenerate ${R}/cue_design_sim.md and the numbers in plan_v1.md from results/cue/design_sim.json; otherwise do not re-run it.
- Keep the spec, the plan text, the config and the code saying the same thing after your edits.
- Final runs: tests/test_cuespec_analysis.py, tests/test_cuespec_build.py, tests/test_cue_runner.py, tests/test_kaggle_smoke.py, the registered-hash test, ruff (--no-cache) on every cue file. Report each last line.
- Write ${R}/cue_final_verify.md: one section per finding (lens, severity, where, problem, evidence, what was done or why not), then the final test lines, then "Open for the author" (the two decisions with both options and numbers; approval of the three sentences; anything else only the author can settle), then the full list of files to commit.
Findings (JSON): ${JSON.stringify(all)}
Return: counts applied and not applied with reasons, final test lines, whether the simulation was re-run, the open points for the author, the list of files to commit.`, { label: 'fix:apply', phase: 'Fix', agentType: 'statistician' })
}
return {
  apply: typeof apply === 'string' ? apply.slice(0, 5000) : apply,
  runner_review: runnerReview ? { verdict: runnerReview.verdict, n: runnerReview.findings.length, top: runnerReview.findings.filter(f => f.severity !== 'minor').map(f => `${f.severity}: ${f.where}: ${f.problem}`.slice(0, 260)) } : null,
  simulate: typeof sim === 'string' ? sim.slice(0, 6000) : sim,
  verdicts: vOk.map(v => ({ verdict: v.verdict, n: v.findings.length, top: v.findings.filter(f => f.severity !== 'minor').map(f => `${f.severity}: ${f.where}: ${f.problem}`.slice(0, 260)), not_checked: v.not_checked.slice(0, 400) })),
  fix: typeof fix === 'string' ? fix.slice(0, 7000) : fix,
}
