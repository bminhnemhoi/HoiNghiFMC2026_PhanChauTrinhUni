// Render the agent prompts of the two workflow scripts to files, so the same prompts of record can be run with
// individual subagents when the Workflow tool is not used (logs/wf/prompts/<label>.md; logs/ is not committed).
//
//   node scripts/workflows/render_prompts.cjs            # extraction (todo chunks), audits, foreign collect/verify
//   node scripts/workflows/render_prompts.cjs repair <doc key> <audit json file>   # repair prompt after an audit
//
// Inputs: logs/wf/extract_args.json and logs/wf/foreign_args.json from scripts/workflows/resume_args.py.
const fs = require('fs')
const path = require('path')

const ROOT = path.resolve(__dirname, '..', '..')
const WF = path.join(ROOT, 'logs', 'wf')
const OUT = path.join(WF, 'prompts')

function templates(file, names) {
  const src = fs.readFileSync(path.join(__dirname, file), 'utf8').split(/\r?\n/)
  const start = src.findIndex(l => l.startsWith('const SH'))
  const end = src.findIndex(l => l.startsWith('// args ='))
  if (start < 0 || end < 0) throw new Error(`cannot find template block in ${file}`)
  const body = src.slice(start, end).join('\n')
  return new Function(`${body}\nreturn { ${names.join(', ')} }`)()
}

const ex = templates('main_atom_extraction.js', ['extractP', 'auditP', 'repairP', 'partName'])
const fo = templates('foreign_store.js', ['collectP', 'verifyP'])
fs.mkdirSync(OUT, { recursive: true })
const write = (label, text) => { fs.writeFileSync(path.join(OUT, `${label}.md`), text, 'utf8'); return label }
const slug = s => s.replace('/', '_')

if (process.argv[2] === 'repair') {
  const [key, auditFile] = process.argv.slice(3)
  const docs = JSON.parse(fs.readFileSync(path.join(WF, 'extract_args.json'), 'utf8'))
  const d = docs.find(x => x.key === key)
  if (!d) throw new Error(`no document ${key} in extract_args.json`)
  const a = JSON.parse(fs.readFileSync(auditFile, 'utf8'))
  console.log(write(`repair__${slug(key)}`, ex.repairP(d, a)))
  process.exit(0)
}

const labels = []
const docs = JSON.parse(fs.readFileSync(path.join(WF, 'extract_args.json'), 'utf8'))
for (const d of docs) {
  for (const c of d.todo || []) labels.push(write(`ext__${ex.partName(d, c)}`, ex.extractP(d, c)))
  const prior = (d.todo || []).length === 0 ? ['Văn bản đã trích ở phiên trước; xem các file _coverage.md.'] : []
  labels.push(write(`audit__${slug(d.key)}`, ex.auditP(d, prior)))
}
const groups = JSON.parse(fs.readFileSync(path.join(WF, 'foreign_args.json'), 'utf8'))
for (const g of groups) {
  if (!g.collected) labels.push(write(`collect__${g.id}`, fo.collectP(g)))
  const note = g.collected ? { summary: `Nhóm ${g.id} đã thu thập ở phiên trước: data/interim/foreign_parts/${g.id}.jsonl.` } : { summary: 'xem kết quả bước thu thập' }
  labels.push(write(`verify__${g.id}`, fo.verifyP(g, note)))
}
fs.writeFileSync(path.join(OUT, 'index.json'), JSON.stringify(labels, null, 1), 'utf8')
console.log(`${labels.length} prompts -> ${OUT}`)
