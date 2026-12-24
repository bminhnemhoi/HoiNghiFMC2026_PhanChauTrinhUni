export const meta = {
  name: 'addendum7-modules-review',
  description: 'Independent adversarial review of the Addendum 7 gate and analysis modules S1 to S6 and of the files they pass to each other, then refuters; read-only, synthetic frames and frozen atoms only (no answer row is read, no registry key is written)',
  phases: [
    { title: 'Review', detail: 'six reviewers: gate, S1+S6, S2 A+B, S3+S4, S5, integration' },
    { title: 'Refute', detail: 'three refuters, each over the findings of two reviewers' },
  ],
}

const ROOT = 'd:\\phan chau trinh _ y khoa'
const OUT = 'review/addendum7_build_2026-12-24/review'
const SCRATCH = 'C:\\Users\\Admin\\AppData\\Local\\Temp\\claude\\s\\921890872118\\scratchpad\\a7review'
const PLAN = 'review/method_upgrade_2026-12-23/stored_upgrades_spec_v2.md'
const DRAFT = 'review/method_upgrade_2026-12-23/addendum7_draft_stored.md'
const BUILD = 'review/addendum7_build_2026-12-24'

const COMMON = `
CONTEXT. Repo ${ROOT} (branch t8/gpu-cue-session, commit 1989536), project vn-soc-audit: a preregistered audit of small language models against Vietnamese Ministry of Health guidelines. "Addendum 7" is a DRAFT addition to the preregistration (not filed). It pre-specifies analyses S1 to S6 on data that is already stored: the main study (unblinded, already analysed) and an extension study of 11 models whose answers are on disk but BLINDED and not graded. The rule of the plan is "plan first": before the author deposits Addendum 7 on OSF and the filing record prereg/addenda/addendum_7_filed.json exists, no command may read an answer frame of the extension, compute a new main-study quantity of S1, S3, S5, S6, or write a registry key. After filing, each analysis runs ONCE on the real frames, so a defect in a module that is found after filing costs a public amendment, and a defect that is not found gives a wrong published number. This review is the last independent check before the official files are produced and the final text is assembled.
The plan: ${PLAN} (sections S1 to S7 and section 0). The addendum draft: ${DRAFT}. The build reports with each module's own list of differences between plan, draft and code: ${BUILD}/<module>.md, and the interface notes ${BUILD}/INTERFACE.md. Both the plan and the draft are long: find a section with grep -n on its heading or on the module name, then read that section; do not load a whole file.
Everything here was written by AI agents; no person has checked it.

FORM YOUR OWN VIEW FIRST. Read the addendum draft section and the plan section of your module, write down in your own words what must be computed (item set, estimand, weights, cluster unit, interval rule, number of resamples, seed, fixed sentences, key names, what is printed), then read the code. Open the module's build report only afterwards. The differences that a build report already lists are being classified by another workflow: do not report them again, EXCEPT when you find that the report describes one wrongly or that its consequence is worse than the report says.

HARD LIMITS (a breach spoils the study):
- READ ONLY on the repo. Change no file of the repo; the one file you create there is your report under ${OUT}/. No git add, commit, stash, checkout, reset.
- Never create prereg/addenda/addendum_7_filed.json, configs/addendum7.yaml, configs/addendum7_amendments.yaml, data/interim/addendum7/ or any file under results/ in the repo. When a check needs a filing record or a hash list, use a throw-away root from tests/addendum7_frames.py (make_root) under your scratch folder.
- Never open, list the content of, or compute on data/runs/extension/raw/, data/runs/backup_D104/, data/runs/extension/claude/raw/, or anything under C:\\Users\\Admin\\vnsoc_backup\\ (blinded answers). Do not read rows of the real main-study answer frames either (data/processed/...): this review works on synthetic frames from the factory and on the frozen atoms (data/frozen/, read only). Reading a parquet SCHEMA is allowed; reading rows is not.
- Never call vnsoc.numbers.put against the real registry; results/numbers.json must not change (the factory has temp_registry).
- No outside service, no model, no API call. Never read .env, ~/.kaggle/kaggle.json, ~/.modal.toml; never print environment variables.
- Do not invent a number or a result. If you could not check something, say "not checked" and why.

ENVIRONMENT. Start every Bash command with: cd "/d/phan chau trinh _ y khoa". Then: export PYTHONUTF8=1 PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 ; Python is .venv/Scripts/python.exe -B ; pytest needs: -p no:cacheprovider -o addopts="" --basetemp "<a folder under your scratch folder>" ; select tests with -k ; ruff is .venv/Scripts/ruff.exe check --no-cache ; no sed -i (mixed line endings). The registered strict index on the frozen atoms takes 13 to 16 seconds to build. The machine is shared with other agents: at most 2 worker processes of yours at a time; keep your compute under about 25 minutes in total; never start the official size simulation (it needs about 8 process-hours) - use its dry-run or a reduced check in scratch.
Your scratch folder: ${SCRATCH}\\<your name>\\ (create it; copies, mutants, scripts and outputs go there, never into the repo). For mutants, copy the module, its driver and its test file into a scratch tree and run the tests there with PYTHONPATH pointing at the scratch tree first.

WHAT A FINDING IS. A concrete defect with evidence: file and line, what input or state gives what wrong outcome, and how you showed it (the command and its output, or the two passages that contradict each other). Rate it: blocker (a wrong number that would be published, an answer frame readable or a key writable before filing, a command that can overwrite a result silently, a statement in the draft that the code makes false), major (wrong in a plausible case; a test that cannot fail on an important condition), minor (unclear or inconsistent text, a small robustness gap). No style remarks. Zero findings is an acceptable answer when you say what you looked at.

REPORT. Write ${OUT}/<your name>.md in plain English: first line says an AI agent wrote it and no person checked it; then what you checked and how, the findings (id, rating, where, claim, evidence, proposed fix), and what you did not check. Return the same findings in the structured output.`

const CHECKS = `
CHECKS FOR EACH MODULE YOU REVIEW.
1. Gate and order: every command that reads an answer frame or writes a key calls the gate BEFORE any read; which commands are ungated and what they read (atoms only?); an extension command refuses without results/extension/summary.json; a command refuses to overwrite its output without --rerun REASON and stores the reason; a key is written only by the keys path after filing. Try to reach an answer frame or numbers.put around the gate (a direct pd.read_parquet, a helper that reads before the gate, an import that reads at import time, a default argument).
2. Fidelity to the draft: item set, estimand, weights, cluster unit, interval rule, resamples, seed, labels ("pre-specified", "exploratory, post hoc"), key names and count, fixed sentences word for word, the printed fields. Registered functions must be imported and called unchanged, not copied; say where a copy or a changed default exists.
3. Correctness by hand: build a small synthetic frame with the factory where you know the answer, compute the quantity with your own short code that does not import the module, and compare. Include the edge cases of the module (an empty stratum, one cluster, a tie, a missing answer, a model absent in a language).
4. Frozen atoms: where the draft prints a count that depends only on the frozen atoms, reproduce it with the module's ungated command writing to your scratch folder (--out) and with your own count; report any difference.
5. Tests that cannot fail: at least six mutants per module in a scratch tree, aimed at the conditions above and NOT taken from the mutant list of the build report (open it only to read that list); report each survivor with the test that should have caught it.
6. Determinism and rerun: two runs with the same seed give the same output byte for byte; the output names the code and input hashes the draft says it names.`

const FINDINGS = {
  type: 'object',
  properties: {
    report_file: { type: 'string' },
    findings: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          id: { type: 'string' },
          module: { type: 'string' },
          rating: { type: 'string', enum: ['blocker', 'major', 'minor'] },
          where: { type: 'string' },
          claim: { type: 'string' },
          evidence: { type: 'string' },
          proposed_fix: { type: 'string' },
          fix_touches: { type: 'string', enum: ['code', 'tests', 'draft_text', 'code_and_draft', 'author_decision'] },
        },
        required: ['id', 'module', 'rating', 'where', 'claim', 'evidence', 'proposed_fix', 'fix_touches'],
      },
    },
    checks_run: { type: 'string' },
    not_checked: { type: 'string' },
  },
  required: ['report_file', 'findings', 'checks_run', 'not_checked'],
}

const VERDICTS = {
  type: 'object',
  properties: {
    report_file: { type: 'string' },
    verdicts: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          id: { type: 'string' },
          verdict: { type: 'string', enum: ['CONFIRMED', 'REFUTED', 'UNCERTAIN'] },
          rating_after_check: { type: 'string', enum: ['blocker', 'major', 'minor', 'none'] },
          evidence: { type: 'string' },
          fix_note: { type: 'string' },
        },
        required: ['id', 'verdict', 'rating_after_check', 'evidence', 'fix_note'],
      },
    },
    new_findings: { type: 'string' },
  },
  required: ['report_file', 'verdicts', 'new_findings'],
}

const REVIEWERS = [
  {
    name: 'gate',
    agentType: 'general-purpose',
    prompt: `You are the reviewer "gate". Subject: src/vnsoc/analysis/addendum7_gate.py, src/vnsoc/run/filing7.py (registered, read only), tests/addendum7_frames.py, tests/fixtures/addendum7/, tests/test_addendum7_gate.py, tests/test_filing7.py, ${BUILD}/INTERFACE.md, against the draft's sections on the filing rule, the amendments and the hash list (grep -n "^## \\|^### " ${DRAFT} to find them; section 7 holds the file tables).
Your question: is there any way for an analysis to run on an answer frame, or for a key to be written, without a valid filing record and matching hashes; and can the gate wrongly refuse a legitimate run after filing so that the author would be forced to bypass it?
Beyond the common checks: forge filing records and hash lists that should be refused (wrong time, missing key, a listed file changed by one byte, a listed file missing, an amendment for a file that is not listed, an amendment chain that skips a step, a record that points to another text); test the call-stack rule with a caller that hides behind functools.partial, a thread, a subprocess, exec, or a module outside scripts/analysis; test read_frame with an object that imitates the gate's token; test run_once with two processes; test what happens on Windows paths with different case or separators (the hash list holds relative paths). Check that the 39 rows of FILES equal the tables of section 7 of the draft row by row, by code. Check INTERFACE.md examples against the code as it is now.`,
  },
  {
    name: 's1_s6',
    agentType: 'rev-methods',
    prompt: `You are the reviewer "s1_s6" (methods and statistics). Subjects: S1 "the strict rule as a partition" (src/vnsoc/analysis/strict_partition.py, scripts/analysis/strict_partition.py, tests/test_strict_partition.py; draft sections 2.1 and 4.1, plan section S1) and S6 "H4 without the citation check" (src/vnsoc/analysis/h4_signals.py, scripts/analysis/h4_signals.py, tests/test_h4_signals.py; draft section 4.4, plan section S6).
Special points for S1: the partition into clean and ambiguous items must be a true partition of the 242 H1 items computed from frozen atoms only; the recombination check against the registry key h1.strict_sym_delta (what tolerance, what happens when it fails); the handicap factors; the extension rows. For S6: the rebuilt group signal must equal the registered one when the citation check is kept (check the equality claim on a synthetic frame yourself), the Mantel-Haenszel strata and cluster unit, the count of answers that move between groups, and the label "exploratory, post hoc" on every output.`,
  },
  {
    name: 's2',
    agentType: 'statistician',
    prompt: `You are the reviewer "s2" (statistics). Subjects: S2 part A "size of the extension test" (src/vnsoc/analysis/size_extension.py, scripts/analysis/size_extension.py, tests/test_size_extension.py; draft section 3, plan section S2 part A) and S2 part B "three companions of E1" (src/vnsoc/analysis/e1_companions.py, scripts/analysis/e1_companions.py, tests/test_e1_companions.py; draft section 2.2, plan section S2 part B).
Special points for part A: the simulation must use the registered generator and estimators unchanged; the 30 cells (22 null, 8 power), the replicate counts, B, the seed rule (is any seed reused between cells or replicates?), the check "mean within 3 MCSE of its expectation", the derivation of the 19 x 10 table of section 3 from the per-cell file, resumability (a resumed run must give the same file as an uninterrupted one: test it on a reduced run in scratch), and whether a reduced or interrupted run could be mistaken for the official one. Do NOT run the official simulation. For part B: each companion must be the registered E1 call with exactly one change; check each "one change" by diffing the call arguments against the registered call; the 29 keys; the label on each row; what the module does when a companion set is empty or when a model is absent.`,
  },
  {
    name: 's3_s4',
    agentType: 'rev-methods',
    prompt: `You are the reviewer "s3_s4" (methods and statistics). Subjects: S3 "doubt about conflict pairs" (src/vnsoc/analysis/conflict_doubt.py, scripts/analysis/conflict_doubt.py, tests/test_conflict_doubt.py; draft section 4.2, plan section S3) and S4 "decoy balance table and wording" (src/vnsoc/analysis/decoy_balance.py, scripts/analysis/decoy_balance.py, tests/test_decoy_balance.py; the draft's section on Table A6.21 and the wording of section 6.4, plan section S4).
Special points for S3: the ungated command audit reads audit files and frozen atoms: confirm it reads no answer frame; reproduce the numbers the draft states from the audit files with your own code (the build report says 29 numbers were reproduced: check at least ten yourself, chosen by you); the bounds (pair bound, union), the tipping point and its definition; part (c) is gated: check the gate order and the 65 keys. For S4: the two versions of "equals a value recorded elsewhere" (other family, other item) and which one governs the sentence; the build report says the sentence and the function disagree about "another conflict family" for holders without a conflict family: judge how serious that is for the published wording; the counts by level; that S4 computes no effect and reads atoms only.`,
  },
  {
    name: 's5',
    agentType: 'rev-methods',
    prompt: `You are the reviewer "s5" (methods and statistics). Subject: S5 "blind-spot test" (src/vnsoc/analysis/blindspot.py, scripts/analysis/blindspot.py, tests/test_blindspot.py; find its section in the draft with grep -n -i "blind" ${DRAFT}; plan section S5; it builds on scripts/analysis/addendum5.py and its functions persistence_status and paired_diff_ci, which are registered and read only).
Special points: the contrasts C_u, C_d and J and their analysed pairs; each contrast must be ONE call of the Addendum 5 interval (BCa on cluster sums, 10,000 resamples, seed 20261001) with families for the governing row and guidelines for the companion row; the rule "minimum of 10 decoy pairs" and what is printed below it; the nine-row supplementary table; the fixed sentences with their tag and clauses for every outcome (including the outcome that does not favour the hypothesis: is there a sentence for it, and is it as plain as the favourable one?); the A5.7 reproduction assertion (20 keys a5.lang.*, tolerance 0.001): what happens when it fails, and can the commands still write keys then; both frames (grader 1.4.0 and 1.3.5) behind the gate; the build report lists 24 "readings" that are its own defaults: pick the five that could change a published number and judge each.`,
  },
  {
    name: 'integration',
    agentType: 'general-purpose',
    prompt: `You are the reviewer "integration". Subject: the files the modules pass to each other, and the order of work of the plan (${PLAN}: find "Order of work" or the numbered steps after the module sections). No module was ever run together with another on the official paths.
1. Produce, in your scratch folder only, the three atoms-only outputs with the ungated commands and --out: scripts/analysis/strict_partition.py partition, scripts/analysis/e1_companions.py sets, scripts/analysis/conflict_doubt.py audit; also scripts/analysis/decoy_balance.py table. Record exit codes, the output files and their SHA-256. Run each twice and compare byte for byte.
2. Feed them to scripts/analysis/size_extension.py: simulate --dry-run and a reduced check (its --check option or the smallest run it allows) with the three inputs from your scratch folder; then build the table from the reduced per-cell file. Do NOT start the official simulation.
3. Now the readers: the build reports of S1 and S3 say their reader of results/tables/size_extension.csv rests on an ASSUMED layout because the writer did not exist yet. Compare the columns each reader expects (strict_partition, conflict_doubt, any other module that reads the size table) with what size_extension actually writes; show any mismatch with the exact column names and the line of code. Do the same for every other file one module writes and another reads (partition file, companion sets, doubt strata): path, name, columns, types, encoding, line endings.
4. The default paths: each command's default input and output path against the paths the draft's section 7 lists and the gate's FILES table; a command that would write to a path the hash list does not hold, or read a path another command does not write, is a finding.
5. The order of work: follow the plan's steps as a dry run in a throw-away root from tests/addendum7_frames.py (make_root) with synthetic frames: atoms-only commands, hash list (addendum7_gate hashes), filing record, gated commands of S1, S5, S3 (c), S6, keys. Report the first step that cannot be executed as the plan writes it, and every step whose command in the plan differs from the command the driver offers (--help).
6. One sentence each: which steps of the plan remain impossible today and why (for example the hash list needs files of S7 that do not exist).`,
  },
]

phase('Review')
const reviews = await parallel(REVIEWERS.map(r => () =>
  agent(`${r.prompt}\n${r.name === 'integration' ? '' : CHECKS}\n${COMMON}\nYour name: ${r.name}. Your report file: ${OUT}/${r.name}.md`, {
    label: `review:${r.name}`, phase: 'Review', schema: FINDINGS, agentType: r.agentType,
  }).then(x => ({ name: r.name, review: x }), e => ({ name: r.name, review: null, error: String(e && e.message) }))
))
const got = reviews.filter(x => x && x.review)
log(`reviews returned: ${got.length} of ${REVIEWERS.length}; findings: ${got.map(x => `${x.name} ${x.review.findings.length}`).join(', ')}`)
const lost = REVIEWERS.map(r => r.name).filter(n => !got.find(x => x.name === n))
if (lost.length) log(`WARNING: no review from: ${lost.join(', ')}`)

phase('Refute')
const GROUPS = [['gate', 'integration'], ['s1_s6', 's2'], ['s3_s4', 's5']]
const refuted = await parallel(GROUPS.map((g, i) => () => {
  const batch = got.filter(x => g.includes(x.name))
  const findings = batch.flatMap(x => x.review.findings)
  if (!findings.length) return Promise.resolve({ group: g, verdicts: [], new_findings: '', report_file: null })
  return agent(
    `You are refuter ${i + 1}. Other AI agents reviewed the Addendum 7 modules and reported the findings below (reviewers: ${g.join(', ')}; their reports: ${batch.map(x => x.review.report_file).join(', ')}). Try to REFUTE each finding: open the files it names, rebuild its evidence yourself in your own scratch folder, and decide whether the defect is real. Verdict REFUTED when the evidence does not hold when you reproduce it or when the build report of the module already lists the same point with the same consequence; UNCERTAIN when you could not reproduce it either way; CONFIRMED only when you saw the defect yourself. For each confirmed finding give your rating and one sentence on the smallest correct fix, and say when the reviewer's proposed fix would be wrong, would change a registered function, or would change what the draft pre-specifies (such a change is the author's decision, not a code fix). Describe in new_findings any defect you meet that the reviewers missed (file, line, evidence).
Findings (JSON): ${JSON.stringify(findings)}
${COMMON}
Your name: refute_${i + 1}. Your report file: ${OUT}/refute_${i + 1}.md (one section per finding id: verdict, what you ran, what you saw).`,
    { label: `refute:${g.join('+')}`, phase: 'Refute', schema: VERDICTS, agentType: 'general-purpose' }
  ).then(v => ({ group: g, ...v }), e => ({ group: g, verdicts: [], new_findings: '', report_file: null, error: String(e && e.message) }))
}))

const byId = {}
refuted.filter(Boolean).forEach(r => (r.verdicts || []).forEach(v => { byId[v.id] = v }))
const out = got.map(x => ({
  reviewer: x.name,
  report_file: x.review.report_file,
  not_checked: x.review.not_checked,
  findings: x.review.findings.map(f => ({
    id: f.id, module: f.module, rating: f.rating, where: f.where, claim: f.claim,
    proposed_fix: f.proposed_fix, fix_touches: f.fix_touches,
    verdict: byId[f.id] ? byId[f.id].verdict : 'NOT CHECKED',
    rating_after_check: byId[f.id] ? byId[f.id].rating_after_check : null,
    check_evidence: byId[f.id] ? byId[f.id].evidence : null,
    fix_note: byId[f.id] ? byId[f.id].fix_note : null,
  })),
}))
return {
  reviews: out,
  lost_reviewers: lost,
  refuters: refuted.filter(Boolean).map(r => ({ group: r.group, report_file: r.report_file, new_findings: r.new_findings, error: r.error || null })),
}
