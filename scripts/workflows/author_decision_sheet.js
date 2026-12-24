export const meta = {
  name: 'author-decision-sheet',
  description: 'Collect every open decision of the author (Addendum 7, cue session, venue, open gates) from the specs and build reports, write one Vietnamese decision sheet with a recommended default per question, check it against the sources and correct it (reading and writing documents only)',
  phases: [
    { title: 'Extract', detail: 'four readers, each over one group of sources' },
    { title: 'Write', detail: 'one Vietnamese decision sheet for the author' },
    { title: 'Check', detail: 'independent check of every item against its source, then corrections' },
  ],
}

const ROOT = 'd:\\phan chau trinh _ y khoa'
const DIR = 'review/addendum7_build_2026-12-24'
const WORK = `${DIR}/decision_sheet_work`
const SHEET = `${DIR}/QUYET_DINH_TAC_GIA_vi.md`

const COMMON = `
CONTEXT. Repo ${ROOT} (branch t8/gpu-cue-session), project vn-soc-audit: a preregistered audit of small language models against Vietnamese Ministry of Health guidelines. The author is Binh Minh, an IT student (not a statistician, not a clinician), working alone with AI agents. Today is 24 December 2026. Dates that matter: Addendum 7 must be deposited on OSF by the author before the extension study is graded, target 2 January 2027; the extension analysis is due 10 January 2027; journal submission window 11 to 24 January 2027.
Many pieces of work now wait for decisions that only the author can take. They are scattered over long English documents. This workflow collects them into ONE Vietnamese sheet that the author can answer in a few minutes.
Everything in this project was written by AI agents unless a file says a person did it. Never write that the author, a physician or any person decided, approved or checked something unless the source file says so in plain words.

HARD LIMITS.
- Documents only. Change no existing file of the repo. Create only the files named in your task (under ${WORK}/ or the sheet). No git add, commit, stash, checkout, reset. Run no analysis command, no simulation, no test suite.
- Never open, list the content of, or compute on data/runs/extension/raw/, data/runs/backup_D104/, data/runs/extension/claude/raw/, or anything under C:\\Users\\Admin\\vnsoc_backup\\ (blinded answers). Never read .env, ~/.kaggle/kaggle.json, ~/.modal.toml.
- Do not invent a question, an option, a number, a date or a recommendation. Every item carries its source (file and section or line). If a source does not give a recommendation, write "the source gives no recommendation" and do not make one up; you may then add your own, clearly marked as yours with one sentence of reason.
- Do not load whole large files into your context when a search finds the part: use grep -n for headings and keywords, then read the sections.

ENVIRONMENT. Start every Bash command with: cd "/d/phan chau trinh _ y khoa". Python is .venv/Scripts/python.exe -B with PYTHONUTF8=1. No sed -i (mixed line endings). docs/DECISIONS.md has one entry per line and is long: search it with grep, do not print it whole.`

const ITEM_RULES = `
WHAT TO EXTRACT. One item per decision that only the author can take: a choice between options, an approval, a text only the author can supply (name, date, address, statement), an action only the author can do (deposit on OSF, write a record, merge, sign). For each item write:
- id (your prefix and a number), source (file, section or line), the question in one plain sentence,
- every option the source names, each with its consequence as the source states it,
- what is built or configured today as the default (say "nothing built" when that is the case),
- the recommendation the source gives and its reason (or "the source gives no recommendation"),
- what stays blocked until the author answers, and the date that makes it urgent if there is one,
- a class: BLOCKS_FILING (Addendum 7 cannot get its final text or be deposited without it), BLOCKS_RUN (a run or an analysis cannot start), BLOCKS_SUBMISSION (the journal submission needs it), CAN_WAIT.
Do not list as an item something an AI agent can settle by itself (a code fix, a text correction that follows from the code). List those separately under "For the AI, not for the author" with one line each, so that nothing is lost.
Write your list to your file in English, as a numbered list with these fields, and return the counts.`

const EXTRACT = {
  type: 'object',
  properties: {
    file: { type: 'string' },
    author_items: { type: 'integer' },
    ai_items: { type: 'integer' },
    blocking_filing: { type: 'integer' },
    notes: { type: 'string' },
  },
  required: ['file', 'author_items', 'ai_items', 'blocking_filing', 'notes'],
}

const READERS = [
  {
    name: 'spec',
    prompt: `You are the reader "spec". Sources:
- review/method_upgrade_2026-12-23/stored_upgrades_spec_v2.md (the plan of the stored-data analyses S1 to S7; find its section of open questions for the author: questions 1, 2, 6, 7, 8, 9, 10, 13, 14, 17, 20, 21 and any other it lists),
- review/method_upgrade_2026-12-23/addendum7_draft_stored.md (the draft of Addendum 7: list EVERY square bracket that is still open, and for each say whether only the author can fill it or whether a command will compute it),
- review/method_upgrade_2026-12-23/stored_upgrades_v2_verify.md (the verification of the plan: any point it leaves to the author),
- docs/DECISIONS.md entries D108, D112 and D113 (grep for "D108 —", "D112 —", "D113 —"; D112 leaves three points to the author).
Also state, from the plan, the ORDER of the steps that follow the author's answers (what an AI agent does next, what the author does at the deposit, how the filing record is written), in at most twelve lines, with the section that says it.
Your prefix: SP. Your file: ${WORK}/extract_spec.md`,
  },
  {
    name: 'builds_a',
    prompt: `You are the reader "builds_a". Sources: four build reports of the Addendum 7 modules, each with a list of differences between the plan, the addendum draft and the code as built: ${DIR}/addendum7_gate.md, ${DIR}/strict_partition.md, ${DIR}/size_extension.md, ${DIR}/e1_companions.md (and ${DIR}/INTERFACE.md only where a report points to it).
For EVERY difference or open point a report lists, decide which it is: (a) a decision of the author before filing, (b) a correction of the addendum draft text that follows from the code or the data (for the AI), (c) a change of the code to match the text (for the AI), (d) something built stricter than the text that only needs one sentence in the addendum (for the AI, but say so), (e) no action. Class (a) becomes an item; the others go to the list "For the AI". Count them per report and check that your counts add up to the number of differences each report lists.
Your prefix: BA. Your file: ${WORK}/extract_builds_a.md`,
  },
  {
    name: 'builds_b',
    prompt: `You are the reader "builds_b". Sources: four build reports of the Addendum 7 modules, each with a list of differences between the plan, the addendum draft and the code as built: ${DIR}/conflict_doubt.md, ${DIR}/decoy_balance.md, ${DIR}/blindspot.md, ${DIR}/h4_signals.md (and ${DIR}/INTERFACE.md only where a report points to it).
For EVERY difference or open point a report lists, decide which it is: (a) a decision of the author before filing, (b) a correction of the addendum draft text that follows from the code or the data (for the AI), (c) a change of the code to match the text (for the AI), (d) something built stricter than the text that only needs one sentence in the addendum (for the AI, but say so), (e) no action. Class (a) becomes an item; the others go to the list "For the AI". Count them per report and check that your counts add up to the number of differences each report lists.
Your prefix: BB. Your file: ${WORK}/extract_builds_b.md`,
  },
  {
    name: 'other',
    prompt: `You are the reader "other". Sources, three groups:
1. Cue session (an add-on experiment, not run): review/method_upgrade_2026-12-23/cue_session_spec.md section 12 (decisions A and B with their simulated numbers, and the other open points), review/method_upgrade_2026-12-23/cue_sim_and_plan_report.md section 4 (five choices an AI agent made in the plan text) and section 7, experiments/cue/RUNBOOK.md (the steps marked as the author's), configs/cuespec.yaml (the three sentences GI, EX, EN that await approval: quote each sentence exactly as it stands in the file, with its key).
2. Venue: review/venue_2026-12-24/venue_decision_brief.md (the Vietnamese summary at its top and its list of decisions that are the author's) and docs/DECISIONS.md entry D115 (grep "D115 —"). Also the registered rule DR12: grep -n "DR12" prereg/submitted/osf_preregistration.md.
3. Open gates and author statements: state/HUMAN_TODO.md, the output of: .venv/Scripts/python.exe -B -m vnsoc.state list (run with PYTHONUTF8=1 PYTHONPATH=src; keep only rows of kind human that are pending), manuscript/jamia/author_confirmations_vi.md if it exists (list its headings only and point to it; do not copy it), and docs/HANDOFF.md (grep -n for "chỉ bạn", "tác giả", "HG" to find what waits for the author: authorship of Hieu, whether the three team e-mail addresses stay public, the LIK-1 decision with its date, PR #8, the OSF token to revoke, making the OSF project public).
Your prefix: OT. Your file: ${WORK}/extract_other.md`,
  },
]

phase('Extract')
const extracts = (await parallel(READERS.map(r => () =>
  agent(`${r.prompt}\n${ITEM_RULES}\n${COMMON}`, { label: `extract:${r.name}`, phase: 'Extract', schema: EXTRACT, agentType: 'general-purpose' })
    .then(x => ({ name: r.name, ...x }))
))).filter(Boolean)
log(`extracts: ${extracts.map(e => `${e.name} ${e.author_items} author items, ${e.blocking_filing} block the filing`).join('; ')}`)
if (extracts.length < READERS.length) {
  log(`WARNING: ${READERS.length - extracts.length} reader(s) returned nothing; the sheet will say which group is missing`)
}
const missing = READERS.map(r => r.name).filter(n => !extracts.find(e => e.name === n))

const SHEET_RULES = `
THE SHEET. File: ${SHEET}. Language: Vietnamese, plain, short sentences, for a reader who is an IT student and who will read it on a phone or in an editor. Explain a technical term in a few words the first time it appears (for example "bootstrap theo cụm (lấy mẫu lại theo nhóm câu hỏi)"). Keep English only for file names, command names, keys and the exact text of options that are code values.
Structure:
1. Head: title; date 24/12/2026; one line saying an AI agent wrote the sheet and no person has checked it; one line saying every "Đề xuất" is the recommendation of an AI and the decision is the author's.
2. "Cách trả lời": the author answers in chat with ONE line per part, for example: "A7: đồng ý đề xuất, trừ A7-6 = B, A7-20 = A". Say that an answer "đồng ý đề xuất" for a part accepts every recommendation of that part, and that items marked "bắt buộc tự trả lời" cannot be accepted that way (texts only the author can supply, approvals of sentences, actions on OSF).
3. A summary table first: mã | câu hỏi rút gọn | đề xuất | đang chặn việc gì | hạn. Sorted by urgency.
4. Part A7 (Addendum 7), then part CUE (cue session), then part TC (tạp chí, tác giả), then part HG (cổng còn mở). In each part the blocking items come first. Each item: mã; "Câu hỏi" (one sentence); "Vì sao phải quyết" (one or two sentences); "Lựa chọn" (every option of the source, each with its consequence); "Đề xuất" (the recommendation of the source with its reason; when the source gives none, say so, and you may add one marked "đề xuất của AI soạn tờ này"); "Hiện đang để" (what is built or configured today); "Nếu chưa trả lời" (what stays blocked); "Nguồn" (file and section). Give numbers only as the source prints them, with the source.
5. Merge duplicates: when two readers list the same decision, make one item and name both sources. Do not drop an item: at the end of the sheet add the table "Đối chiếu" that maps every id of the extract files (SP-n, BA-n, BB-n, OT-n) to the item of the sheet that holds it.
6. A short last section "Sau khi bạn trả lời" with the order of the next steps (what the AI does, what the author does at the OSF deposit), from the reader "spec".
7. An appendix "Việc AI tự xử lý, không cần bạn quyết": only the COUNT per source and the path of the extract file, not the list.
Honesty rules: do not make a recommendation sound safer than the source does; when an option changes what the paper can claim, mark the item "quyết định khoa học". Do not write that anything was approved. Do not promise acceptance at a journal. Do not include any e-mail address or account name.`

phase('Write')
const sheet = await agent(
  `You are the writer of the author's decision sheet. Four readers extracted every open decision of the author into these files (English): ${extracts.map(e => `${e.file} (${e.author_items} items)`).join(', ')}.${missing.length ? ` The reader(s) ${missing.join(', ')} returned nothing: say in the head of the sheet that this group of sources is not covered.` : ''}
Read the four files completely. Where an item is unclear, open the source it names and read that section. Then write the sheet.
${SHEET_RULES}
${COMMON}
Return the path of the sheet, the number of items per part, and the ids of the items that block the filing of Addendum 7.`,
  {
    label: 'write:sheet', phase: 'Write', agentType: 'general-purpose',
    schema: {
      type: 'object',
      properties: { file: { type: 'string' }, items_per_part: { type: 'string' }, blocking_ids: { type: 'string' }, notes: { type: 'string' } },
      required: ['file', 'items_per_part', 'blocking_ids', 'notes'],
    },
  }
)

phase('Check')
const check = await agent(
  `You are the independent checker of the author's decision sheet ${SHEET} (Vietnamese), written by another AI agent from the extract files in ${WORK}/. The author will take decisions from this sheet that change a preregistration, so a wrong option, a missing option or a recommendation the source does not give is a serious defect.
Check, item by item, against the ORIGINAL source each item names (not only against the extract file):
1. The question, every option and every consequence say what the source says. Report an option that the source names and the sheet leaves out, and an option the sheet invents.
2. "Đề xuất" equals the recommendation of the source; where the sheet says the source gives none, confirm it; where the writer added a recommendation of its own, it is marked as such.
3. "Hiện đang để" is true today: check the config value or the code default by command (grep the config, do not run an analysis).
4. Every number is printed by the source as the sheet gives it.
5. Nothing is lost: every id of the four extract files appears in the table "Đối chiếu", and every item the extract files class as blocking the filing is in the summary table. Also search the sources yourself for decisions of the author that no reader caught: grep -n -i "author decides\\|the author must\\|for the author\\|only the author\\|open question" in review/method_upgrade_2026-12-23/stored_upgrades_spec_v2.md, review/method_upgrade_2026-12-23/addendum7_draft_stored.md and the eight reports of ${DIR}/, and compare.
6. No statement that a person approved, decided or checked something; no e-mail address or account name; no promise about a journal.
7. Readability for an IT student: list the sentences a non-statistician could not act on, with a plainer wording in Vietnamese.
Write your findings to ${WORK}/check_sheet.md (you have no Write tool: use a Bash heredoc or a short Python script). For each finding give the item id, what is wrong, the source line that shows it, and the corrected text.
${COMMON}`,
  {
    label: 'check:sheet', phase: 'Check', agentType: 'integrity-auditor',
    schema: {
      type: 'object',
      properties: {
        file: { type: 'string' },
        findings: { type: 'array', items: { type: 'object', properties: { item: { type: 'string' }, kind: { type: 'string' }, problem: { type: 'string' }, correction: { type: 'string' } }, required: ['item', 'kind', 'problem', 'correction'] } },
        missed_decisions: { type: 'string' },
        verdict: { type: 'string' },
      },
      required: ['file', 'findings', 'missed_decisions', 'verdict'],
    },
  }
)

let fixed = null
if (check && ((check.findings && check.findings.length) || (check.missed_decisions && check.missed_decisions.trim().length > 20))) {
  fixed = await agent(
    `You are the corrector of the author's decision sheet ${SHEET}. An independent checker compared it with the sources and wrote ${check.file}. Findings (JSON): ${JSON.stringify(check.findings)}. Decisions the checker thinks were missed: ${check.missed_decisions}
For each finding: open the source it cites, decide whether the checker is right, and correct the sheet when it is (when it is not, say why in your report and leave the sheet). Add every missed decision as a new item in the right part, with all the fields. Keep the structure, the ids of existing items and the table "Đối chiếu" consistent; update the summary table. Then read the whole sheet once more from top to bottom as the author would and repair anything that no longer fits. Append to ${WORK}/check_sheet.md a section "Corrections made" (finding, done or not done and why).
${SHEET_RULES}
${COMMON}
Return what you changed, what you did not change and why, and the final number of items per part.`,
    {
      label: 'fix:sheet', phase: 'Check', agentType: 'general-purpose',
      schema: {
        type: 'object',
        properties: { changed: { type: 'string' }, not_changed: { type: 'string' }, items_per_part: { type: 'string' }, blocking_ids: { type: 'string' } },
        required: ['changed', 'not_changed', 'items_per_part', 'blocking_ids'],
      },
    }
  )
}

return { sheet: SHEET, extracts, missing_readers: missing, written: sheet, check: check && { file: check.file, findings: (check.findings || []).length, verdict: check.verdict, missed: check.missed_decisions }, fixed }
