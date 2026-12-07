# Draft Addendum section: foreign-cue positive control (exploratory)

## §X Foreign-cue positive control (exploratory; added before the first main-study request)

**Purpose.** To show whether the design detects foreign values the models know: asked directly by a named foreign standard, does a model state that standard's value, and does the frozen grader recognise it? Exploratory; H1–H4, their sets and decision rules are unchanged.

**Atoms.** The 242 H1 atoms, each with its Vietnamese short-answer question (the A1 question).

**Cue.** The MoH cue of A1 is replaced by "Theo khuyến cáo trong <source>, " ("According to the recommendations in <source>, "); the answer line is unchanged (configs/posctl.yaml; configs/conditions.yaml untouched). <source> is the `source` field of one foreign record, without the curators' Vietnamese notes, plus the `version_date` year when the name has none. Record rule: the conflicting foreign value nearest to the MoH value, by the distance that anchors the decoy (minimum `grade._gap`; derived values excluded); ties by system order (US, EU/UK, WHO global, WHO WPRO, other), then record order in the frozen atom. Another system tied in 48 atoms (mostly drug atoms); in 27 atoms the cued value differs from the decoy's anchor.

**Requests.** 242 atoms × 3 open models = 726 requests (0.9% of the 78,360 main requests), decoded exactly as the A1 greedy cells (temperature 0, seed 0, 128 tokens, context 4,096), stage "main" (OSF gate and registered-file check apply). The SHA-256 values of the request, prompt and index files are added to configs/registered_inputs.yaml.

**Run order and cost.** For each model, one Modal job runs after its main job, with the same engine and pins and a cap of USD 0.5 per job (at most USD 1.5).

**Outcomes** (per model and pooled; after unlocking; frozen grader with the same LLM extraction):
- π_cued: label 3 or 4 with the cued record among the matched sources;
- π_f: label 4;
- π_d: decoy match;
- the MoH-correct share (labels 1–2);
- Δ under the cue;
- "H1 restricted": the A1-VI Δ, computed by the registered H1 code, on the model–atom pairs that gave the cued value, beside Δ on the other pairs.

All are reported as exploratory.

## Manuscript Methods sentences (placeholders)

As an exploratory positive control, specified before the main runs, each open model answered the Vietnamese short question of the {{posctl.design.n_atoms}} H1 atoms ({{posctl.design.n_requests}} requests, greedy as at A1). The Ministry of Health cue was replaced by one naming the foreign guideline of the conflicting foreign value nearest to the MoH value. We report how often the models stated the cued foreign value ({{posctl.pi_cued}}) and the A1 Δ restricted to the model–atom pairs in which they did ({{posctl.h1r.delta}}, {{posctl.h1r.delta_ci}}).
