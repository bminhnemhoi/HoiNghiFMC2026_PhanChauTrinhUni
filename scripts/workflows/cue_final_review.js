export const meta = {
  name: 'cue-final-review',
  description: 'Independent final review of the cue-session unit (runner and gates, analysis, design simulation, plan text): four reviewers, then one refuter per reviewer; read-only, nothing is fixed and nothing is sent to any model',
  phases: [
    { title: 'Review', detail: 'four independent reviewers, each with its own lens' },
    { title: 'Refute', detail: 'one adversarial check per reviewer: try to refute every finding' },
  ],
}

const ROOT = 'd:\\phan chau trinh _ y khoa'
const OUT = 'review/method_upgrade_2026-12-23/cue_final'
const SCRATCH = 'C:\\Users\\Admin\\AppData\\Local\\Temp\\claude\\s\\921890872118\\scratchpad\\cuefinal'

const COMMON = `
CONTEXT. Repo ${ROOT} (branch t8/gpu-cue-session), project vn-soc-audit: a preregistered audit of small language models against Vietnamese Ministry of Health guidelines. The "cue session" is an add-on experiment that has NOT been run: 3 models x 9 prompt cells x 242 items = 6,534 requests on Kaggle T4 through a local Ollama server. It will be run ONCE, after the author approves three new Vietnamese sentences (GI, EX, EN), takes two design decisions, deposits the plan text on OSF and writes a plan record. A defect found after the run cannot be repaired by a rerun, so this is the last independent check before the plan text goes to the author. Everything in this unit was written by AI agents; no person has checked it.

FILES OF THE UNIT (working tree, not yet committed):
- runner and gates: experiments/cue/run_cue.py, src/vnsoc/run/cuegate.py, kaggle/cue_kernel.py, kaggle/smoke_t4.py, scripts/kaggle_t4.py, experiments/cue/README.md, experiments/cue/RUNBOOK.md
- analysis: src/vnsoc/analysis/cuespec.py (functions), scripts/analysis/cuespec.py (driver), configs/cuespec.yaml (constants; registered, read only)
- design simulation: scripts/analysis/cuespec_design_sim.py, results/cue/design_sim.json, review/method_upgrade_2026-12-23/cue_design_sim.md
- texts: review/method_upgrade_2026-12-23/cue_session_spec.md (the spec), experiments/cue/plan_v1.md (the plan text, a draft)
- tests: tests/test_cue_runner.py, tests/test_kaggle_smoke.py, tests/test_cuespec_analysis.py, tests/test_cuespec_build.py
- registered and read only: src/vnsoc/run/cuespec.py (builder), experiments/cue/inputs/ (request files), src/vnsoc/grade.py, src/vnsoc/run/engine.py

EARLIER REPORTS exist in review/method_upgrade_2026-12-23/ (cue_analysis_verify.md, cue_analysis_apply_audit.md, cue_runner_fix.md, cue_sim_and_plan_report.md). Form your own view from the code and texts FIRST. Open the earlier reports only afterwards, and only to avoid reporting again something they already list as open. The following are known open decisions of the author and are NOT findings: decision A (three-condition or two-condition rule), decision B (level of the A/A intervals), approval of GI/EX/EN, the first words of sentence S1 ("In one T4 session"), what the analysis does with a session continued under --accept-new-plan-record, and the fact that the plan record does not bind the cue-key index and the stored bridge inputs (spec section 12).

HARD LIMITS (a breach spoils the study):
- READ ONLY on the repo: change no file of the repo. The one file you create is your report under ${OUT}/. No git add, commit, stash, checkout, reset.
- Never set sentences_approved to true in the repo, never create experiments/cue/plan_filed.json or prereg/addenda/addendum_7_filed.json in the repo. When a check needs approval or a plan record, work in a temporary copy under your scratch folder.
- Send nothing to any model and to no outside service: no Kaggle command, no Modal command, no Ollama server, no API call. Fake servers on 127.0.0.1 inside tests are fine.
- Never open, list the content of, or compute on data/runs/extension/raw/, data/runs/backup_D104/, data/runs/extension/claude/raw/, or anything under C:\\Users\\Admin\\vnsoc_backup\\ (blinded answers). Never read .env, ~/.kaggle/kaggle.json, ~/.modal.toml; never print environment variables.
- Do not invent a number, a citation or a result. If you could not check something, say "not checked" and why.

ENVIRONMENT. Start every Bash command with: cd "/d/phan chau trinh _ y khoa". Then: export PYTHONUTF8=1 PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 ; Python is .venv/Scripts/python.exe -B ; pytest needs: -p no:cacheprovider -o addopts="" --basetemp "<a folder under your scratch folder>" ; some test ids contain spaces, so select tests with -k or pass ids from Python, not through shell word splitting ; ruff is .venv/Scripts/ruff.exe check --no-cache ; no sed -i (mixed line endings). The whole file tests/test_cuespec_analysis.py passed today (77 tests) and takes several minutes: do not run it whole more than once; prefer -k selections. The machine is shared with a full test run and other agents: at most 2 worker processes of yours at a time, and keep the compute of this task under about 25 minutes in total.
Your scratch folder: ${SCRATCH}\\<your name>\\ (create it; put copies, mutants and scripts there, never in the repo).

WHAT A FINDING IS. A concrete defect with evidence: file and line (or section), what input or state leads to what wrong outcome, and how you showed it (a command you ran and its output, or the exact lines that contradict each other). Rate it: blocker (a wrong result, a wrong decision, a study question that can leave the machine without the gates, a false statement in the plan text), major (a result or statement that is wrong in a plausible case, or a test that cannot fail), minor (unclear text, a small inconsistency). Do not report style. Do not pad: zero findings is an acceptable answer when you looked hard and say what you looked at.

REPORT. Write ${OUT}/<your name>.md in plain English: first line says an AI agent wrote it and no person checked it; then what you checked and how, the findings (id, rating, where, claim, evidence, proposed fix), and what you did not check. Return the same findings in the structured output.`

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
          rating: { type: 'string', enum: ['blocker', 'major', 'minor'] },
          where: { type: 'string' },
          claim: { type: 'string' },
          evidence: { type: 'string' },
          proposed_fix: { type: 'string' },
        },
        required: ['id', 'rating', 'where', 'claim', 'evidence', 'proposed_fix'],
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
    name: 'gates',
    agentType: 'general-purpose',
    prompt: `You are the reviewer "gates". Your question: can a study question leave this machine, or can a session produce rows that the analysis accepts, without every condition the design requires?
Work on: experiments/cue/run_cue.py, src/vnsoc/run/cuegate.py, kaggle/cue_kernel.py, scripts/kaggle_t4.py (the cue parts), experiments/cue/RUNBOOK.md and README.md, and the tests of these files.
Try to break it, in temporary copies under your scratch folder:
1. Enumerate every code path that builds or sends a request and show which gate stands before it. Look for a flag, an environment variable, a default argument, an exception handler or an ordering that lets a request through without: approval of the sentences, a valid and complete plan record filed before the first request, request files equal to the hashes in the record, the fixed engine, model pins and GPU, an output file that holds only rows of this plan record.
2. The plan record: forge records that should be refused (no time zone, a time in the future, a wrong hash, a missing key, an OSF address without a path, a commit id of the wrong length, a plan text outside experiments/cue/) and check that runner AND analysis refuse each. Find a record that one side accepts and the other refuses.
3. Resume and failure: a killed session, a duplicated row, a request with no reply, a cut-off answer, a second session under another plan record, a changed input file between sessions. Is any row lost, counted twice, or silently accepted?
4. The Kaggle bundle and kernel: what goes into the bundle; could it carry an e-mail address, an account name, a key, a blinded answer file or a frozen answer key; is the kernel private (no public flag anywhere); does the report that comes back name the Kaggle account.
5. The RUNBOOK: follow the steps in order as the author would (only the safe ones: --help, check and dry-run modes, in a temporary copy). Report a step that cannot be executed as written, that is in the wrong order, or that tells the author something the code does not do.
6. Tests that cannot fail: pick at least six gate conditions, break each one in a scratch copy of the code, and run the related tests. Report every mutant that survives.`,
  },
  {
    name: 'analysis',
    agentType: 'rev-methods',
    prompt: `You are the reviewer "analysis" (methods and statistics). Your question: does the analysis code compute what the spec and the plan text say, and would its decision be right?
Work on: src/vnsoc/analysis/cuespec.py, scripts/analysis/cuespec.py, configs/cuespec.yaml, tests/test_cuespec_analysis.py, against review/method_upgrade_2026-12-23/cue_session_spec.md sections 6 to 10 and experiments/cue/plan_v1.md sections 2 to 8.
1. Read the spec sections and write down, in your own words, the estimand of each contrast (C1, C2, C2g, the EX contrasts), the unit of resampling, the intervals, the decision rule with all its conditions, the sequence and the alpha, the controls (A/A, positive control, bridge) and what happens when each fails. Then read the code and report every place where code and text differ.
2. Recompute by hand: build two small synthetic sessions with known answers (one where the rule should reject, one where it should not), compute the estimates and the rule with your own short code that does not import the module, and compare with the module's output. Include pairs, ties, a guideline with one item, a missing answer, a cut-off answer.
3. The bootstrap: is the cluster the right one for the claim (item, guideline, document family); are items of one guideline resampled together where the text says so; is the seed fixed; is the percentile or the studentized form used as the text says; is the one-sided test consistent with the interval.
4. The wording states and fixed sentences: for each state the driver can reach (planned, late plan, no plan, control failed, incomplete session, fewer than three models) check which sentence is printed and whether it says more than the result supports. A sentence that calls an analysis pre-specified when the plan record came late, or that reports an estimate from a session whose control failed, is a blocker.
5. Registry keys: the list of keys the driver would write with vnsoc.numbers.put, their names and rounding; a key that would overwrite a main-study key or that is written before the plan record exists is a blocker.
6. Tests that cannot fail: write at least eight mutants of the module or driver in a scratch copy that are NOT among the mutants named in cue_analysis_apply_audit.md (open that report only for its list of mutant names), aimed at the estimator, the cluster unit, the rule's third condition, the A/A interval, the bridge and the sentence choice; run the related tests with -k; report each survivor with the test that should have caught it.`,
  },
  {
    name: 'simulation',
    agentType: 'statistician',
    prompt: `You are the reviewer "simulation". Your question: do the simulated error rates and power figures that the plan text prints describe the rule that will be used, and is there a null the grid missed where the rule fails?
Work on: scripts/analysis/cuespec_design_sim.py, results/cue/design_sim.json, review/method_upgrade_2026-12-23/cue_design_sim.md, the spec section 7 and the plan text section 9.
1. State precisely which null hypothesis each rule (two-condition, three-condition) is supposed to control at one-sided 0.025, from the spec text. Then check whether the 24 size scenarios sit on the boundary of that null or only inside it. A grid that never visits the boundary proves little: say so if it is the case.
2. Independent replication: write your OWN data generator from the spec's description of the latent model (do not copy the generator of the simulation script; you may call vnsoc.analysis.cuespec.estimate for the rule, because that is the rule that will be used). Reproduce three scenarios of the JSON (one plain null, the scenario with the largest two-condition rate, one power scenario) with a reduced number of runs and bootstrap draws that fits your time budget, and state whether your rates agree with the JSON within Monte Carlo error. Print the Monte Carlo standard error of every rate you report.
3. Adversarial nulls for the three-condition rule, using the REAL structure of the item set (the number of items per guideline and per document family in experiments/cue/inputs/requests_v1.jsonl; these are request files, not answers): try nulls the grid does not hold, for example a mean difference of exactly 0 made of one large positive guideline and many small negative ones, very few discordant pairs, strong dependence inside a family, effects that differ between the three models. Report any null where the rejection rate is above 0.025 by more than two Monte Carlo standard errors, with the scenario defined exactly so that it can be rerun.
4. The A/A control: is the simulated false-stop rate computed for the control as the driver applies it (four intervals, the configured level, the same resampling unit)? What does the control do when almost no pair differs (temperature 0)? A control that can never fail, or that fails by construction, is a finding.
5. The texts: check that every simulated number in cue_design_sim.md, in spec section 7 and in plan section 9 is equal to the JSON (the script has --check-fill; also check 15 numbers yourself by reading the JSON with your own code), that the run counts and the Monte Carlo limit are stated, and that no sentence presents the grid as a proof.
Budget: the bootstrap is the cost. Choose run counts so that the whole task stays under about 25 minutes of compute with at most 2 processes, and say what precision that gives.`,
  },
  {
    name: 'plan',
    agentType: 'integrity-auditor',
    prompt: `You are the reviewer "plan" (integrity). Your question: is every statement of the plan text experiments/cue/plan_v1.md true, traceable and consistent with the code, the config and the registered record, so that the author can deposit it after filling the brackets?
1. Trace: every number, hash, model name, count, prompt text and fixed sentence in the plan text to its source (configs/cuespec.yaml, configs/models.yaml, vnsoc.analysis.cuespec strings, results/cue/design_sim.json, the files under experiments/cue/inputs/ with their SHA256SUMS). Recompute the SHA-256 values that the plan prints. Compare the nine prompt templates and the sentences character by character with their source by code, not by eye. Report every difference.
2. Honesty of status: the plan is written AFTER the main study was unblinded and after answers of the same three models to related cells exist. Check that section 1 says exactly what was known, that nothing calls this session confirmatory or independent evidence, and that the timing rule (plan record before the first request) is stated the same way in the plan, the spec, the RUNBOOK and the code of the gate. Check docs/DECISIONS.md (search D7, D8, D108 to D113 with grep; do not load the whole file) for a decision that the plan contradicts.
3. Completeness: list every bracket the author must fill and every "[to be computed at filing]"; check that the command printed in section 12 really computes those hashes, and that the order of steps at filing in the plan equals the order in the RUNBOOK and in spec section 12.
4. Internal consistency: the same quantity stated twice with different values, a section that refers to a section or a file that does not exist, a rule described differently in sections 5, 8 and 9.
5. Privacy: the plan text, the spec, the README and the RUNBOOK will be public. Search them for an e-mail address, a Kaggle account name, a token, a local user path.
6. Registry and prereg: confirm by command that results/numbers.json has no cue.* key written today and is unchanged against git, that no file listed in configs/registered_inputs.yaml is modified, and that nothing under prereg/ or data/frozen/ is modified.
You have no Write tool: create your report with a Bash heredoc or a short Python script.`,
  },
]

const results = await pipeline(
  REVIEWERS,
  r => agent(`${r.prompt}\n${COMMON}\nYour name: ${r.name}. Your report file: ${OUT}/${r.name}.md`, {
    label: `review:${r.name}`,
    phase: 'Review',
    schema: FINDINGS,
    agentType: r.agentType,
  }),
  (rev, r) => {
    if (!rev || !rev.findings || rev.findings.length === 0) {
      return { reviewer: r.name, review: rev, check: null }
    }
    return agent(
      `You are the refuter for the reviewer "${r.name}". Another AI agent reviewed the cue-session unit and reported the findings below. Your task is to try to REFUTE each one: open the files it names, rerun or rebuild its evidence yourself, and decide whether the defect is real. Default to REFUTED when the evidence does not hold when you reproduce it, to UNCERTAIN when you could not reproduce it either way, and to CONFIRMED only when you saw the defect yourself. A finding that is only a known open decision of the author (listed in the context below) is REFUTED with that reason. For each confirmed finding give the rating you would give after your check and one sentence on the smallest correct fix; say when the reviewer's proposed fix would be wrong or would break something else. If you meet a defect the reviewer missed while checking, describe it in new_findings (with file, line and evidence).
Findings of the reviewer (JSON): ${JSON.stringify(rev.findings)}
The reviewer's report: ${rev.report_file}
${COMMON}
Your name: refute_${r.name}. Your report file: ${OUT}/refute_${r.name}.md (one section per finding id: verdict, what you ran, what you saw).`,
      { label: `refute:${r.name}`, phase: 'Refute', schema: VERDICTS, agentType: 'general-purpose' }
    ).then(v => ({ reviewer: r.name, review: rev, check: v }), e => ({ reviewer: r.name, review: rev, check: null, error: String(e && e.message) }))
  }
)

const out = results.filter(Boolean).map(x => {
  const verdicts = (x.check && x.check.verdicts) || []
  const byId = {}
  verdicts.forEach(v => { byId[v.id] = v })
  return {
    reviewer: x.reviewer,
    report_file: x.review && x.review.report_file,
    refute_report: x.check && x.check.report_file,
    not_checked: x.review && x.review.not_checked,
    error: x.error || null,
    findings: ((x.review && x.review.findings) || []).map(f => ({
      id: f.id,
      rating: f.rating,
      where: f.where,
      claim: f.claim,
      proposed_fix: f.proposed_fix,
      verdict: byId[f.id] ? byId[f.id].verdict : 'NOT CHECKED',
      rating_after_check: byId[f.id] ? byId[f.id].rating_after_check : null,
      check_evidence: byId[f.id] ? byId[f.id].evidence : null,
      fix_note: byId[f.id] ? byId[f.id].fix_note : null,
    })),
    new_findings: x.check && x.check.new_findings,
  }
})
log(`reviewers returned: ${out.length} of ${REVIEWERS.length}`)
return out
