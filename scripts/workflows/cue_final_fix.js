export const meta = {
  name: 'cue-final-fix',
  description: 'Apply the 34 confirmed findings of the cue-session final review in three sequential steps (runner and gate; analysis; simulation and texts), then verify every fix independently and repair what the check rejects (nothing is sent to any model, no design decision is taken)',
  phases: [
    { title: 'Fix', detail: 'three fixers in sequence: runner and gate, analysis, simulation and texts' },
    { title: 'Verify', detail: 'independent check of every finding against the fixed tree, then a last repair if needed' },
  ],
}

const ROOT = 'd:\\phan chau trinh _ y khoa'
const DIR = 'review/method_upgrade_2026-12-23/cue_final'
const SCRATCH = 'C:\\Users\\Admin\\AppData\\Local\\Temp\\claude\\s\\921890872118\\scratchpad\\cuefix'

const COMMON = `
CONTEXT. Repo ${ROOT} (branch t8/gpu-cue-session; the cue unit is committed at 4dfbdc3, HEAD is 1989536), project vn-soc-audit. The "cue session" is an add-on experiment that has NOT been run: 3 models x 9 prompt cells x 242 items on Kaggle T4 through a local Ollama server. It will be run ONCE, after the author approves three sentences, takes two design decisions (A: three-condition or two-condition rule; B: level of the A/A intervals), deposits the plan text experiments/cue/plan_v1.md on OSF and writes the plan record. Nothing is filed, so code, fixed sentences and texts can still be corrected now; after filing they cannot.
An independent review (four reviewers, each followed by a refuter that reproduced the evidence) gave 35 findings; 34 are confirmed (2 blockers, 13 major, 19 minor). Everything is in ${DIR}/: findings.json (every finding with the reviewer's proposed fix, the refuter's verdict, evidence and fix note, and the refuters' new findings N1, N2), the reviewer reports gates.md, analysis.md, simulation.md, plan.md and the refuter reports refute_*.md. Read the findings of your step in findings.json and the matching sections of the two reports before you touch a file.

RULES OF THE FIX (decided by the orchestrator).
1. You take NO design decision. The decision rule (A), the A/A level (B), the approval of the sentences, the analysis states (spec 12.2 point 10), what follows a failed control, and anything a refuter calls "the author's decision" stay as they are. For such a finding apply the refuter's "smallest fix that needs no design decision" and write the open point with its options into section 12 of review/method_upgrade_2026-12-23/cue_session_spec.md (12.1 for a decision that changes the config, 12.2 otherwise), so that the author sees it. Never edit the two values or sentences_approved in configs/cuespec.yaml. configs/models.yaml, src/vnsoc/run/cuespec.py, experiments/cue/inputs/, src/vnsoc/grade.py and src/vnsoc/run/engine.py are read only.
2. For each confirmed finding follow the refuter's fix note. Where the reviewer's proposed fix and the refuter's note differ, the refuter's prevails unless you can show it wrong; then say so with evidence.
3. A fixed sentence may be reworded where a finding shows it false or overstated. Module string, spec section 9, plan section 8 and the tests change together, word for word.
4. Every code fix gets a test in the repo's test files that fails on the code as it is at HEAD and passes after the fix. Show the failing line for at least the blocker and major findings (run the new test against a scratch copy of the HEAD file).
5. Keep what you do not need to change. No refactoring, no renaming, no reformatting of untouched code.
6. You own only the files your step names. If a fix needs a change in a file of another step, write it down exactly under "Needed in another step" in your report; do not make it (exceptions are named in your step).

HARD LIMITS.
- Send nothing to any model or outside service: no Kaggle, Modal, Ollama or API call. Fake servers on 127.0.0.1 inside tests are fine.
- Never set sentences_approved to true in the repo; never create experiments/cue/plan_filed.json; never write a registry key (results/numbers.json must not change); do not run cuespec_design_sim.py --put.
- Never open, list the content of, or compute on data/runs/extension/raw/, data/runs/backup_D104/, data/runs/extension/claude/raw/, or anything under C:\\Users\\Admin\\vnsoc_backup\\. Never read .env, ~/.kaggle/kaggle.json, ~/.modal.toml; never print environment variables.
- No git add, commit, stash, checkout, reset, restore. To see the old version of a file use: git show HEAD:<path> > <a file in your scratch folder>.
- Do not invent a number: every simulated number in a text comes from results/cue/design_sim.json through the script's --fill.
- Other agents are working in this repo at the same time on OTHER files (Addendum 7 modules under src/vnsoc/analysis/ and scripts/analysis/ with other names, manuscript/jamia/, review/addendum7_build_2026-12-24/). Do not touch them.

ENVIRONMENT. Start every Bash command with: cd "/d/phan chau trinh _ y khoa". Then: export PYTHONUTF8=1 PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 ; Python is .venv/Scripts/python.exe -B ; pytest needs: -p no:cacheprovider -o addopts="" --basetemp "<a folder under your scratch folder>" ; some test ids contain spaces: select with -k, or pass ids from Python ; ruff is .venv/Scripts/ruff.exe check --no-cache ; no sed -i (files have mixed line endings: keep the line endings of each file you edit). The machine is shared and slow: tests/test_cuespec_analysis.py took between 6 and 35 minutes whole today. Use -k selections while you work and run each whole test file of your step ONCE at the end; at most 2 worker processes of yours at a time. Delete your pytest temp folders when you finish (C: is nearly full).
Your scratch folder: ${SCRATCH}\\<your step>\\ (create it).

REPORT. Write ${DIR}/<your report name> in plain English (first line: an AI agent wrote it, no person checked it). One section per finding id of your step: what you changed (file, function, lines), the test that proves it (name; the failing line on the old code where rule 4 asks for it), or why you did not change it. Then: "Needed in another step", "Left for the author" (with where you wrote it in spec section 12), the last line of every test and ruff run, and the list of files you changed.`

const RESULT = {
  type: 'object',
  properties: {
    report_file: { type: 'string' },
    fixed: { type: 'array', items: { type: 'string' } },
    not_fixed: { type: 'array', items: { type: 'object', properties: { id: { type: 'string' }, why: { type: 'string' } }, required: ['id', 'why'] } },
    left_for_author: { type: 'string' },
    needed_in_another_step: { type: 'string' },
    notes_for_next_step: { type: 'string' },
    tests: { type: 'string' },
    files_changed: { type: 'array', items: { type: 'string' } },
  },
  required: ['report_file', 'fixed', 'not_fixed', 'left_for_author', 'needed_in_another_step', 'notes_for_next_step', 'tests', 'files_changed'],
}

phase('Fix')
const a = await agent(
  `You are fixer 1 of 3, step "runner": the runner, the gate, the kernel and the two procedure texts.
YOUR FILES: experiments/cue/run_cue.py, src/vnsoc/run/cuegate.py, kaggle/cue_kernel.py, scripts/kaggle_t4.py (cue parts only), experiments/cue/RUNBOOK.md, experiments/cue/README.md, tests/test_cue_runner.py, tests/test_kaggle_smoke.py. Exception to rule 6: in scripts/analysis/cuespec.py you may change ONLY the code that writes the plan record (file_plan and what it calls to build the record), and only as far as finding G1 needs; everything else in that file belongs to the next fixer.
YOUR FINDINGS: G1 (runner and gate side, and the record the file command writes), G2 and P3 (the RUNBOOK part: the full filing order of plan line 398 and spec 12.1 with decisions A and B named by their two config keys, --refresh, --fill on BOTH the spec and the plan text, the brackets, the hash command, the deposit, then file; the guard inside the file command is the next fixer's), G3, G4, G5 (gate side), G6, G7 (runner side), and the observation of the reviewer "gates" and N2 of the reviewer "plan": the RUNBOOK deposits the plan before the first check kernel although the check mode needs neither approval nor record. Put a check kernel BEFORE the deposit in the RUNBOOK (it shows a pin mismatch while configs/models.yaml and the plan text can still be changed), and keep the check after the deposit.
G1 IN DETAIL. Bind what gate (d) reads, as the refuter says: the pins of the three cue models (tag, manifest, weights, think, manifest_alt, create_from, as far as each exists) and the ollama version, NOT the SHA-256 of the whole configs/models.yaml. Define one canonical digest of these values in ONE place that the runner, the file command and the analysis driver can all call (keep cuegate.py standard-library only: it can take the parsed values as an argument), write it into the plan record under one new key, require the key in cuegate.require_plan, compare it in the runner before the first request and at every continuation, and store the digest and the think value that was sent in every session entry of the stats file. Then write, in your report under the heading "Contract for the analysis side", exactly: the key name, the function to call and its arguments, the canonical form, the stats keys you added, and which of your tests exercise it. The next fixer builds the analysis side from that text alone.
Tests of tests/test_cue_runner.py that fail only because the analysis side does not yet compare the new key: list them under "Needed in another step"; do not weaken them.
${COMMON}
Your step name: runner. Your report name: fix_runner.md.`,
  { label: 'fix:runner', phase: 'Fix', schema: RESULT, agentType: 'general-purpose' }
)

const b = await agent(
  `You are fixer 2 of 3, step "analysis": the analysis module, its driver and their tests.
YOUR FILES: src/vnsoc/analysis/cuespec.py, scripts/analysis/cuespec.py, tests/test_cuespec_analysis.py (every test except the design-simulation tests, which belong to the next fixer; do not change scripts/analysis/cuespec_design_sim.py).
Fixer 1 has finished the runner and the gate. Its report: ${a ? a.report_file : DIR + '/fix_runner.md'}. Read its sections "Contract for the analysis side" and "Needed in another step" FIRST. What it told the next step: ${a ? a.notes_for_next_step : '(fixer 1 returned nothing: read its report file; if the file does not exist, define the G1 contract yourself as described in findings.json and say so)'} Needed from you: ${a ? a.needed_in_another_step : '(see the report)'}
YOUR FINDINGS: the analysis side of G1 (check_binding compares the new record key with the stats files and with the pins as they are on this machine; a session entry without it is NOT READY under a record that has it); the guard of G2/P3 inside the file command (refuse a plan text that still holds an open placeholder or the words "awaits the author's decision"; mind N1 of the reviewer "plan": the guard must not refuse a correctly completed text, so agree the exact placeholder strings with what the plan text will hold - write the list of strings you refuse into your report for fixer 3); G5 (file command and gate accept the same records); G7 (the analysis notices a second complete answer for one request and reports it); AN-2 (reword F1 as the refuter says); AN-3, AN-4, AN-5, AN-6, AN-7, AN-8 (tests; where a mutant survived, the new test must kill it: show it); AN-9 (follow the refuter's note; do not change a registered interval function); AN-11 and the code part of P5 (a status text of its own for an OSF record under --exploratory, corrected help text); AN-13 (keep the history of runs in results.json: reasons, time and SHA-256 of each replaced result); P9 part (b); N2 of the reviewer "simulation" (stale docstring). AN-1, AN-10 and AN-12 are text findings of fixer 3: change code for them only if the refuter's note asks for code.
For every fixed sentence or status text you change or add, write the final string verbatim in your report under "Sentence strings for the texts": fixer 3 copies them into the spec and the plan.
${COMMON}
Your step name: analysis. Your report name: fix_analysis.md.`,
  { label: 'fix:analysis', phase: 'Fix', schema: RESULT, agentType: 'statistician' }
)

const c = await agent(
  `You are fixer 3 of 3, step "texts": the design simulation and the three texts.
YOUR FILES: scripts/analysis/cuespec_design_sim.py, results/cue/design_sim.json, review/method_upgrade_2026-12-23/cue_design_sim.md, review/method_upgrade_2026-12-23/cue_session_spec.md, experiments/cue/plan_v1.md, and tests/test_cuespec_analysis.py (the design-simulation tests, and the new test of P4; fixer 2 has finished with this file - add, do not rewrite its tests).
Fixers 1 and 2 have finished. Their reports: ${a ? a.report_file : DIR + '/fix_runner.md'} and ${b ? b.report_file : DIR + '/fix_analysis.md'}. Read in them: "Contract for the analysis side", "Sentence strings for the texts", the list of placeholder strings the file command refuses, and "Needed in another step". Notes from fixer 1: ${a ? a.needed_in_another_step : '(see the report)'} Notes from fixer 2: ${b ? b.notes_for_next_step + ' Needed from you: ' + b.needed_in_another_step : '(see the report)'}
YOUR FINDINGS.
- S1 (blocker): the false sentence about the two-condition rule, in the three places, with the refuter's wording.
- S2, S3 (the null the grid did not hold): do NOT change either rule. (1) State in spec section 7 and plan section 5.2, for BOTH rules, which null the test is exact for and what it assumes (guideline means independent between guidelines and each symmetric about zero; the reviewer "simulation" and its refuter give the argument), and in plan section 11 and spec section 7 that with a true difference of 0 for every pair but dependence that acts on one direction only, both rules can reject far more often than 0.025. (2) Add the scenarios of S2 and S3 to the simulation script, APPENDED after the existing 72 so that the seeds and draws of the existing scenarios do not change; the refuter of S2 lists what must change together (the pinned counts in the tests, summary(), _where(), the name pattern, the draw keys). Run only the new scenarios with the run counts and B of the existing size scenarios if that fits in about 60 minutes of compute with at most 3 worker processes; if it does not fit, use fewer runs for the new scenarios, store the run count per scenario in the JSON and print it with its Monte Carlo standard error wherever a rate of these scenarios appears. Prove that the existing scenarios are unchanged (the stored rates of all 72 equal the JSON at HEAD). (3) Regenerate the report with the script and --fill the spec and the plan; --check-fill must exit 0 on both. (4) Add to decision A in spec 12.1 one plain paragraph: condition 3 does not remove this limit; the simulated rates of both rules in the new scenarios; this is the author's decision.
- S4 and N1 of the reviewer "simulation" (footnote (a) per rule; one sentence in plan 5.2 that a contrast cannot reject when fewer than 6 guidelines have a non-zero mean, with the arithmetic).
- P1 (blocker): keep the config comment as the switch; write the step "replace the comment above each of the two values by the author's decision and its day" into the plan's order at filing and spec 12.1 (fixer 1 wrote it into the RUNBOOK: use the same words); let the test that mirrors the config accept the undecided or a decided comment and make --fill write the label from it; give the brackets of the two decisions a fixed sentence to fill. Show with a scratch copy in which both comments are "decided" that --refresh, --fill and --check-fill give a text without the words "awaits the author's decision".
- P2: section 1 of the plan must say that on 23 December 2026 the same three models ran on a Kaggle T4 with the same engine version on prompts that are not study questions, and what was learned about repeat behaviour at temperature 0 (take the facts from the stored smoke report that the reviewer "plan" cites; print nothing that report does not hold).
- P4: one test that keeps sections 3, 5, 6 and 8 of the plan equal to their sources (prompt templates and constants of configs/cuespec.yaml, sentence strings of the module), so that a later change of a sentence without the plan fails.
- P6, P7, P8, P9 part (a), P10, and N1 of the reviewer "plan" (the two placeholders that cannot be filled: give line 27 a fixed alternative and reword line 365 so that a completed text holds none of the strings the file command refuses).
- The text side of the other steps: AN-1 (one sentence in spec section 9 and plan section 8, as the refuter says, and the open point for the author in spec 12.2), AN-2 and AN-11 and P5 (copy the strings of fixer 2 verbatim into spec section 9 and plan section 8; F0 added where P5 says; a run with --skip-bridge is a deviation), AN-10 and AN-12 (make the texts say what the code does), G1 (plan section 3 and the table of section 12: the pins are bound by the plan record under the new key; the row of configs/models.yaml says what is and is not bound), and spec section 13 "Changes": one dated block that lists what this fix changed.
${COMMON}
Your step name: texts. Your report name: fix_texts.md.`,
  { label: 'fix:texts', phase: 'Fix', schema: RESULT, agentType: 'statistician' }
)

phase('Verify')
const VERIFY = {
  type: 'object',
  properties: {
    report_file: { type: 'string' },
    per_finding: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          id: { type: 'string' },
          state: { type: 'string', enum: ['FIXED', 'PARTLY', 'NOT FIXED', 'LEFT FOR AUTHOR (justified)', 'LEFT FOR AUTHOR (should have been fixed)'] },
          evidence: { type: 'string' },
          what_remains: { type: 'string' },
        },
        required: ['id', 'state', 'evidence', 'what_remains'],
      },
    },
    new_defects: { type: 'string' },
    tests: { type: 'string' },
    verdict: { type: 'string' },
  },
  required: ['report_file', 'per_finding', 'new_defects', 'tests', 'verdict'],
}
const verifyPrompt = (round, extra) => `You are the independent verifier (round ${round}) of the fix of the cue-session final review. Three fixers changed the working tree after commit 1989536; their reports are ${DIR}/fix_runner.md, fix_analysis.md and fix_texts.md. Do not trust the reports: check the tree.
1. For EACH of the 34 confirmed findings of ${DIR}/findings.json and the refuters' new findings (N1, N2 of "simulation"; N1, N2 of "plan"; the observation of "gates"): try to trigger the defect again exactly as the reviewer or refuter did (their commands and scratch scripts are described in the reports), on a scratch copy where a check needs approval or a plan record. State per finding: FIXED, PARTLY, NOT FIXED, LEFT FOR AUTHOR (justified) or LEFT FOR AUTHOR (should have been fixed), with what you ran and saw.
2. New defects: read the whole diff (git diff 1989536 -- <the cue files>; git status for new files) and look for anything the fix broke: a gate weakened, a test weakened or deleted (compare the list of test names before and after), a sentence that differs between module, spec and plan (compare by code), a simulated number in a text that is not in the JSON (run the script's --check-fill on the spec and the plan), existing simulation scenarios whose stored rates changed against HEAD (compare the JSON by code), a design decision taken silently (the two values and sentences_approved in configs/cuespec.yaml must be unchanged; the rule code must be unchanged apart from what a finding names).
3. Run, once each: tests/test_cue_runner.py, tests/test_kaggle_smoke.py, tests/test_cuespec_build.py, tests/test_cuespec_analysis.py (in two or three parts in parallel, ids passed from Python), the registered-hash tests (tests/test_runners.py tests/test_grade_dr9.py -k "registered_inputs or registered_grader_unchanged"), and ruff on every changed Python file. Give the last line of each.
4. Confirm by command: results/numbers.json unchanged against git; no experiments/cue/plan_filed.json; no file of configs/registered_inputs.yaml, data/frozen/ or prereg/ modified.
You change NO file of the repo except your report ${DIR.replace('/cue_final', '')}/cue_final_verify.md${round > 1 ? ' (append a section "Round ' + round + '")' : ''}.${extra || ''}
${COMMON}
Your step name: verify${round}.`

let v = await agent(verifyPrompt(1), { label: 'verify:all', phase: 'Verify', schema: VERIFY, agentType: 'integrity-auditor' })

let repair = null
let v2 = null
const open = v ? v.per_finding.filter(p => p.state === 'NOT FIXED' || p.state === 'PARTLY' || p.state === 'LEFT FOR AUTHOR (should have been fixed)') : []
if (v && (open.length || (v.new_defects && v.new_defects.trim().length > 40))) {
  log(`verifier: ${open.length} finding(s) not closed; new defects: ${v.new_defects ? v.new_defects.slice(0, 200) : 'none'}`)
  repair = await agent(
    `You are the last fixer of the cue-session final review. An independent verifier checked the work of three fixers and found items not closed and possibly new defects. Its report: ${v.report_file}. Items not closed (JSON): ${JSON.stringify(open)}. New defects it reports: ${v.new_defects}
For each item: reproduce it, then fix it under the rules below, or show with evidence that the verifier is wrong. You may edit every file of the cue unit that the three fixers owned (experiments/cue/run_cue.py, src/vnsoc/run/cuegate.py, kaggle/cue_kernel.py, scripts/kaggle_t4.py cue parts, experiments/cue/RUNBOOK.md and README.md, src/vnsoc/analysis/cuespec.py, scripts/analysis/cuespec.py, scripts/analysis/cuespec_design_sim.py, results/cue/design_sim.json through the script only, the three texts, and the three test files). Keep module, spec and plan sentences equal and --check-fill at exit 0.
${COMMON}
Your step name: repair. Your report name: fix_repair.md.`,
    { label: 'fix:repair', phase: 'Verify', schema: RESULT, agentType: 'general-purpose' }
  )
  v2 = await agent(
    verifyPrompt(2, ` This is the second round: a last fixer worked on the items the first round left open (its report: ${DIR}/fix_repair.md). Check those items again and steps 2 to 4 in full; for findings the first round found FIXED, confirm only that the files involved did not change since (or check again when they did). Items the first round left open (JSON): ${JSON.stringify(open.map(o => o.id))}`),
    { label: 'verify:round2', phase: 'Verify', schema: VERIFY, agentType: 'integrity-auditor' }
  )
}

const last = v2 || v
return {
  fixers: [a, b, c].map((x, i) => x ? { step: ['runner', 'analysis', 'texts'][i], report_file: x.report_file, fixed: x.fixed, not_fixed: x.not_fixed, left_for_author: x.left_for_author, tests: x.tests, files_changed: x.files_changed } : { step: ['runner', 'analysis', 'texts'][i], error: 'no result' }),
  verify_round1: v ? { report_file: v.report_file, verdict: v.verdict, states: v.per_finding.map(p => `${p.id}: ${p.state}`), new_defects: v.new_defects, tests: v.tests } : null,
  repair: repair ? { report_file: repair.report_file, fixed: repair.fixed, not_fixed: repair.not_fixed } : null,
  verify_final: last ? { report_file: last.report_file, verdict: last.verdict, open: last.per_finding.filter(p => p.state !== 'FIXED' && p.state !== 'LEFT FOR AUTHOR (justified)'), new_defects: last.new_defects, tests: last.tests } : null,
}
