# Addendum 7 build: S4, module `decoy_balance` (decoy balance table and wording)

24 December 2026. Written by an AI agent (Claude). No person has checked this report or the code it describes.

Plan: `review/method_upgrade_2026-12-23/stored_upgrades_spec_v2.md` (section 0, section S4, "Order of work and
dependencies"). Addendum draft: `review/method_upgrade_2026-12-23/addendum7_draft_stored.md` (sections 1.3, 4.0, 4.3,
6.4, 7). Where they differ the addendum governs; section 3 lists each difference and what was built.

Status: finished. Nothing was committed. No row of an answer frame and no model output was read: the analysis reads
frozen atoms only, and every test uses invented atoms or the frozen atoms. No registry key was written; the real
registry `results/numbers.json` has the same SHA-256 before and after. `results/tables/decoy_balance.csv` was NOT
written in the repository (the official file is produced later); the scratch copy is named in section 6.

## 1. What exists

| File | Content | SHA-256 (working tree, 24 December 2026) |
|---|---|---|
| `src/vnsoc/analysis/decoy_balance.py` | functions and fixed text; no command line, no registry call, no frame | `34828fed4381103f58909e1aa2d468949a15bebeaecc4bdc7d692a94bf7b97f7` |
| `scripts/analysis/decoy_balance.py` | commands `table` (atoms only) and `keys` (gated) | `6ff19416d4e7c2dbe78d3c7d2c4b403f239a67b3e385e3205aa8efcf26926e9b` |
| `tests/test_decoy_balance.py` | 33 tests | `ebfa4746fc078a48eeb78e4367077cea9c906273974f1602c57d8867d4ab0b87` |

Imported unchanged: `addendum5.other_record_index`, `addendum5.matches_other_record`, `grade.matches` (all three in
files with a registered hash), `atom_flags.family_id`, `conflicting_items`, `roundness_ok`, `answer_side`,
`atom_rules._item_value`, `_value_key`, `_same_regimen`, `results_main.decoy_origin`, `build_frame.load_frozen`.

## 2. Clause, function, test

Functions are in `vnsoc.analysis.decoy_balance` (`db`) unless the driver (`drv`) is named. Tests are in
`tests/test_decoy_balance.py`; the prefix `test_` is left out.

| Clause | Function or constant | Test |
|---|---|---|
| 4.3 Estimand: "the 242" items | `ITEM_SET` (`in_h1`), `h1_items` | `h1_items_are_the_items_with_in_h1_in_table_order`; `frozen_atoms_give_both_pairs_of_counts_and_both_cross_tables` (242 items, one decoy each) |
| 4.3 Estimand: "nearest foreign value" | `nearest_foreign` (first of `atom_flags.conflicting_items`) | `nearest_foreign_and_decoy_are_single_items` |
| 4.3 Estimand: "the decoy" | `decoy_item` (exactly one item, otherwise refused) | same test |
| 4.3: "same kind, unit and slot, within tolerance" | `item_value` (`atom_rules._item_value`), the key and test of `matches_other_family` | `recorded_elsewhere_item_by_item_on_invented_atoms` (another slot, another unit, a derived value, a value inside the tolerance, a superseded value); `a_recorded_item_is_compared_in_the_unit_of_the_atom` |
| 4.3 Functions: `other_record_index` unchanged, over all atoms | `recorded_elsewhere` | same tests; `invented_set_equals_a_search_without_index_item_by_item` |
| 4.3 Functions: first version, "a new function skips every indexed atom whose `atom_flags.family_id` equals that of the item, then applies the same test (`grade.matches` with the item tolerance; drugs: the same regimen). The same skip is used for the decoy." | `family_ids`, `matches_other_family` | `other_family_skips_the_family_and_other_item_skips_the_item_only`; `matches_other_family_needs_a_conflict_item_and_a_family_for_every_indexed_atom`; `invented_set_...`; `frozen_atoms_first_version_equals_a_search_with_the_stored_families` |
| 4.3 Functions: second version, `matches_other_record` "called unchanged for the second version only" | `recorded_elsewhere` (columns `foreign_item`, `decoy_item`) | `frozen_atoms_second_version_equals_the_registered_function_item_by_item` (the test the plan fixes); `invented_set_...` |
| 4.3 table: s_f, s_d, Both, Foreign only, Decoy only, Neither; two versions | `cross_table`, `part_a`, `VERSIONS`, `PART_A_HEADER`, `CELLS`, `part_a_lines` | `cross_table_cells`; `part_a_and_part_b_on_invented_atoms`; `table_layout_is_that_of_the_draft`; `frozen_atoms_give_both_pairs_of_counts_and_both_cross_tables` (the test the plan fixes: 196, 119, 108, 88, 11, 35 and 204, 119, 110, 94, 9, 29; each printed row is found in the draft and in the plan) |
| 4.3: "Other family (governs the sentence)" | `governing` | `second_sentence_only_when_foreign_is_above_decoy_in_the_governing_version` |
| 4.3 Part b: "counts of the 242 items by level, in two columns ("Level", "Items"), with no cross table with part a"; three blocks and their levels | `BLOCKS`, `PART_B_HEADER`, `origin_level` (`results_main.decoy_origin` of `decoy_rule`), `roundness_level` (`atom_flags.roundness_ok`), `side_level` (`atom_flags.answer_side` on the decoy value), `part_b`, `part_b_layout` | `part_a_and_part_b_on_invented_atoms`; `a_level_without_item_stays_a_row_and_a_repeated_item_is_refused`; `a_level_outside_the_fixed_list_is_an_error`; `table_layout_is_that_of_the_draft`; `frozen_atoms_part_b_adds_up_and_agrees_with_the_per_atom_table` |
| 4.3: "No Δ by stratum is computed" | nothing computes one; the module reads no answer | `every_command_that_writes_a_key_calls_the_gate_in_its_first_line` (no frame is opened anywhere); `csv_layout_...` (part b rows hold no part a column) |
| 4.3: "A census of 242 items from frozen atoms, so no interval"; plan section 0: "Every table row names its interval rule" | `INTERVAL_RULE`; column "Interval rule" of the file; the note of every key | `label_interval_rule_decision_and_place_are_those_of_the_draft`; `csv_layout_label_and_interval_rule_on_every_row`; `key_names_values_and_notes` |
| 4.0: every row labelled "exploratory, post hoc"; tables carry the label | `LABEL`; column "Label" of the file; the note of every key | same three tests (they also show that no row carries the extension label "pre-specified") |
| 4.0: a fixed sentence in running text ends "(exploratory, post hoc)" | `TAG`, `tagged`, `sentence_templates(running_text=True)` | `running_text_ends_with_the_tag_and_tables_do_not` |
| 4.3 Decision: "No decision." | `DECISION` (in the key notes and in the record of `keys`) | `label_interval_rule_decision_and_place_are_those_of_the_draft` |
| 4.3 Fixed sentence | `SENTENCE`, `sentence_templates` (placeholders `{{bal.family.s_d}}`, `{{bal.family.s_f}}`, `{{bal.n_items}}`; no digit typed) | `fixed_sentences_and_wording_are_those_of_the_draft`; `sentences_take_their_numbers_from_registry_keys_only` |
| 4.3: "If s_f is above s_d" the second sentence | `SENTENCE_FOREIGN_ABOVE`, `second_sentence_applies` (strictly above, governing version) | `second_sentence_only_when_...`; `frozen_atoms_give_both_pairs_...` ("With the counts above (196 against 119), the second sentence applies.") |
| 4.3 and 6.4: the decoy wording; the four replaced wordings; "never written as "documented for this recommendation"" | `DECOY_WORDING`, `REPLACED_WORDING`, `NEVER_WRITTEN`, `wording_problems` | `fixed_sentences_and_wording_are_those_of_the_draft`; `wording_problems_finds_the_replaced_phrases_and_nothing_else` |
| 4.3: output `results/tables/decoy_balance.csv`, fixed by its SHA-256 (section 7) | `TABLE_FILE`, `table_csv`, `read_table`, `check_table`; `drv.cmd_table` | `csv_layout_...`; `read_table_refuses_another_layout`; `check_table_refuses_counts_that_do_not_add_up`; `table_command_needs_no_record_reads_no_frame_and_writes_no_key` |
| 4.3: registry keys `bal.*` | `KEY_PREFIX`, `keys`; `drv.cmd_keys` | `key_names_values_and_notes` (23 names) |
| 1.3 table of commands: `decoy_balance.py table` (S4), frozen atoms, may run before the record; "Commands marked "yes" write CSV or JSON only" | `drv.cmd_table` (no gate, no key) | `table_command_needs_no_record_reads_no_frame_and_writes_no_key` (a root with no record; `read_parquet`, `gate.read_frame` and the gate are made to fail if called) |
| 1.3 Gate; plan section 0: every command that writes a key calls the gate first, in `decoy_balance` as well; a test shows the refusal | `drv.cmd_keys`, first line `gate.require_filed(root, need=[OUT])` | `keys_command_needs_the_filing_record` (gate `filed`; registry empty); `keys_command_needs_the_filed_table` (gate `hashes`: table not listed; table changed); `keys_command_refuses_code_that_is_not_the_filed_code` (gate `hashes`); `every_command_that_writes_a_key_calls_the_gate_in_its_first_line` (source); `the_driver_offers_no_way_around_the_gate` |
| 4.3 Place: Appendix 6, Table A6.21 | `PLACE` | `label_interval_rule_decision_and_place_are_those_of_the_draft` |

The plan and the task also ask for labels of extension rows and for the clause "E1 not supported". S4 has no
extension row and no command for the extension; the tests show that no row, key note or file line carries the
extension label and that the driver has no `extension` command.

## 3. Differences between plan and addendum, defects of either, and what was built

Differences between the two texts (none changes a count or a sentence):

1. Interval statement. Plan: "Post hoc. A census of 242 items, so no interval." Addendum: "A census of 242 items
   from frozen atoms, so no interval." Built: the addendum sentence is the text of `INTERVAL_RULE`.
2. Place. Plan: "Appendix 6 Table A6.21". Addendum: "Appendix 6, Table A6.21". Built: the addendum form.
3. Part b. Plan: "with no cross table with part a and no Δ". Addendum: "with no cross table with part a" and, as its
   own sentence, "No Δ by stratum is computed." Same content.
4. Only in the addendum: "both were known at filing"; "**Decision.** No decision."; "With the counts above (196
   against 119), the second sentence applies." Only in the plan: "By the recount, the second sentence will be
   needed." The test asserts the addendum sentence on the frozen atoms.
5. The four replaced wordings are quoted in S4 of the plan and in section 6.4 of the addendum (4.3 points there).
   Same four phrases and places; the test checks both files.
6. The plan gives line numbers of the functions (l.490, l.508, l.136, l.660, l.154, l.186, l.273); the addendum
   gives none. All seven are correct in the working tree of 24 December 2026.
7. The test ("both pairs of counts ... item by item") is stated in the plan only. Built as the plan states it.

Defects or open points of both texts, and the reading built (each is marked by a comment in the code):

8. **"Of another conflict family" is wider in the function than in the sentence.** The function that both texts
   define skips atoms with the family id of the item; an atom WITHOUT a conflict family (not a conflict atom) stays a
   holder. On the frozen atoms (no answer read): of the 196 matched foreign values, 165 have a holder that itself has
   a conflict family and 31 are held only by atoms without one; of the 119 decoys, 80 and 39. The counts 196 and 119
   that the addendum prints are those of the function. The fixed sentence says "a value recorded for a
   recommendation of another conflict family". The author decides before filing whether the sentence or the
   function is changed (for example "of a recommendation outside its own conflict family"); nothing was changed
   here. Built: the function as defined.
9. **"An item"** in the estimand is any of the 15,625 frozen atoms (the index of A5.3), not a run-set item. For
   information, same scratch run: a holder in the run set exists for 161 foreign values and 83 decoys; a holder
   among the 242 for 110 and 36.
10. **No conversion is named.** `matches_other_record` takes a parsed value; the nearest foreign value and the decoy
    are recorded items. Built: `atom_rules._item_value`, the conversion of the registered strict rule
    (`foreign_matches_moh_elsewhere`). It reproduces all twelve counts.
11. **"Nearest foreign value"**: built as the first item of `atom_flags.conflicting_items` (the item that defines the
    conflict family). **"The decoy"**: the single decoy item; an atom with none or several is refused. All 242 have
    exactly one.
12. **"The 242"**: built as `in_h1` of the per-atom table.
13. **Key names.** The texts fix the prefix `bal.*` only. Built, 23 keys: `bal.n_items`;
    `bal.family.{s_f,s_d,both,foreign_only,decoy_only,neither}`; `bal.item.{...}` (same six);
    `bal.origin.{rule,borrowed,agent,other}`; `bal.roundness.{true,false,undefined}`;
    `bal.side.{foreign,decoy,undefined}`. Counts only, as the sentence prints counts.
14. **Layout of the file.** The texts fix the printed layouts of parts a and b, not the CSV. Built, one file, columns
    `Part, Block, Version, s_f, s_d, Both, Foreign only, Decoy only, Neither, Level, Items, Interval rule, Label`:
    two rows of part a (the seven columns of the addendum table), ten rows of part b (Block, Level, Items); the
    columns of the other part are empty.
15. **Place of the tag.** 4.0 says the sentence "ends" with the tag. Built: inside the sentence, before the full
    stop ("... of another conflict family (exploratory, post hoc).").
16. **The number 242 in the fixed sentence** is rendered through `{{bal.n_items}}`; `INTERVAL_RULE` keeps the digits
    because it is the sentence of the addendum, copied.
17. **Name of the interval rule.** Plan section 0 lists four rule names (conservative; BCa of Addendum 5; exact
    binomial; t on developers); none fits a census. Built: each row carries the sentence of 4.3.
18. **Part b counts are not printed in either text.** They are fixed only by the SHA-256 of the file (section 6
    gives the values of the scratch run).
19. **Code without a registered hash.** The counts rest on `atom_rules.py`, `atom_flags.py`, `results_main.py`,
    `build_frame.py` and `match/decoys.py`, which `configs/registered_inputs.yaml` does not hold. This is the bracket
    of section 7 of the addendum ("[The author decides whether the files of the last list that carry no registered
    hash are added to `configs/addendum7.yaml`.]"); `match/decoys.py` is not in that list by name.

Additions that neither text asks for (the reviewer may strike them):

20. `keys` computes the table again from the frozen atoms and refuses (`Mismatch`, no key written) when it is not
    the filed file byte for byte. So a key is the filed table and the table of the filed code at once.
21. `keys` writes a record `results/tables/decoy_balance_keys.json` (the gate mapping, the keys, the sentences with
    placeholders, whether the second sentence applies). It is written after filing and is not in section 7.
22. `wording_problems(text)` reports the four replaced wordings and "documented for this recommendation" in a text.
    It has no command; the manuscripts were not read or edited.

## 4. Open questions of the plan that touch this module, and the default built

| Question | Default built |
|---|---|
| 21 (choices of the revising agent): part b of Table A6.21 "is kept with a fixed two-column layout instead of being dropped" | kept: three blocks, columns "Level" and "Items", every level printed (zero included) |
| 2 (file or not) | the key command is gated; without a filing record no `bal.*` key can be written. If the author decides not to file, the gate is changed only after the DECISIONS entry of addendum 1.4 |
| 1 (one Addendum 7 text) | the tests compare the constants with the draft `addendum7_draft_stored.md`, not with the filed text; if the filed text is assembled from several drafts, the tests must be pointed at it |
| 22 (statements of the author): "whether any result of the main-study analyses was computed before the filing day" | for S4 the counts are computed before filing by design (addendum 4.3, "both were known at filing"); this build computed them again on the frozen atoms, in the scratch folder |

## 5. Commands and options

```
PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe -B scripts/analysis/decoy_balance.py table [--out PATH]
PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe -B scripts/analysis/decoy_balance.py keys
```

- `table`: frozen atoms only (`build_frame.load_frozen`, which checks the frozen files and the registered inputs).
  No gate, no key, no frame. Prints both parts and writes the file: `results/tables/decoy_balance.csv` under the
  root, or `PATH` (under the root when it is not absolute). It says whether the file is new, unchanged or replaces
  another content, and prints its SHA-256. May run before the filing record.
- `keys`: no option. First line `gate.require_filed(root, need=["results/tables/decoy_balance.csv"])`. Then: reads
  the filed table, computes it again, refuses on a difference, writes the 23 keys with
  `numbers.put(..., root=g.root)` and the record `results/tables/decoy_balance_keys.json`, prints the sentences.
- `main(argv=None, root=None, fz=None)`; a test passes `root=` (a throw-away root) and `fz=` (invented atoms).
- Module, for other agents: `db.balance_table(atoms, ids)`, `db.h1_items(fz)`, `db.recorded_elsewhere(atoms, ids)`
  (one row per item, columns `atom_id, conflict_family, foreign_family, decoy_family, foreign_item, decoy_item`),
  `db.table_csv(table)`, `db.read_table(text)`, `db.keys(table)`, `db.sentence_templates(table, running_text=False)`.

## 6. What was run on real data, and the counts against the plan

Frozen atoms only. `table --out <scratch>/real/decoy_balance.csv` (twice; the second run on the final code gave the
same bytes, SHA-256 `84047ee44af3a13827e6642cfe3998a33709dfd722faa82a3eee88b4e796a955`):

| | s_f | s_d | Both | Foreign only | Decoy only | Neither |
|---|---|---|---|---|---|---|
| Other family, plan and addendum | 196 | 119 | 108 | 88 | 11 | 35 |
| Other family, this code | 196 | 119 | 108 | 88 | 11 | 35 |
| Other item, plan and addendum | 204 | 119 | 110 | 94 | 9 | 29 |
| Other item, this code | 204 | 119 | 110 | 94 | 9 | 29 |

Items: 242, in 191 conflict families; each has exactly one decoy item. The second version equals
`addendum5.matches_other_record` item by item (test). The first version equals a search that uses the family stored
in the frozen atom instead of a new call of `atom_flags.family_id` (test).

Part b on the same run (neither text states these counts; they come from frozen atoms, no answer):
decoy origin: rule 113, borrowed 44, agent 85, other 0; roundness: true 114, false 42, undefined 86;
side of the decoy: foreign 9, decoy 148, undefined 85. The origin counts for agent and borrowed equal the registry
keys `decoy.h1_agent_n` and `decoy.h1_borrowed_n`; the roundness counts equal the column `roundness_ok` of the
per-atom table (tests).

`keys` was run once in the repository to show the refusal: `TỪ CHỐI [filed]: Addendum 7 chưa có bản ghi nộp OSF ...`,
exit status 1, registry unchanged.

Scratch folder: `C:\Users\Admin\AppData\Local\Temp\claude\s\921890872118\scratchpad\a7\decoy_balance` (116 KB:
the CSV of the run, the mutant runner `mutants.py`, its result `mutants.json`, two exploration scripts).

## 7. Tests and lint

Last line of pytest (`tests/test_decoy_balance.py`, `-p no:cacheprovider --basetemp <scratch>`):
`33 passed in 35.56s`. An earlier run of the same file, when fewer processes of other agents were running, ended
`33 passed in 12.06s`; a run with 17 other Python processes on the machine took 143 seconds of wall time, most of it
in imports. The 60-second limit holds on a machine that is not saturated; it was not always met during this build.

Last line of ruff (`--no-cache`, the three files): `All checks passed!`

Known answers: thirteen invented atoms (numeric, drug and blood-pressure items; two families of two items; holders
without a family; another slot, another unit, a derived value, a value inside the tolerance) for which the four
flags of each of ten items, both cross tables and the ten counts of part b were derived by hand; an invented set of
60 items against a search written without the index and without `atom_flags.family_id`; the frozen atoms for the
counts of the plan.

### Mutants

41 mutants of the module and the driver, on scratch copies; the test file of the repository ran unchanged against
each. All 41 were caught. The unmutated copy passed in the same harness before and after (33 passed), so a failure
is caused by the mutation. The first run (34 mutants) had no survivor either; two tests were added afterwards for
cases that no mutant had reached (conversion to the unit of the atom; a level outside the fixed list) and seven
mutants with them.

| Id | Mutation | File | Failing tests | Among them |
|---|---|---|---|---|
| M01 | item set: `in_h3` instead of `in_h1` | module | 10 | `h1_items_are_the_items_with_in_h1_in_table_order` |
| M02 | item set: the family skip removed (first version = other item) | module | 15 | `recorded_elsewhere_item_by_item_on_invented_atoms`; `other_family_skips_the_family_...` |
| M03 | item set: second version computed with the new function | module | 9 | `recorded_elsewhere_item_by_item_on_invented_atoms` |
| M04 | item set: the index holds the items only, not all atoms | module | 14 | same |
| M39 | item set: nothing is skipped | module | 15 | same |
| M41 | item set: a holder must itself have a conflict family | module | 15 | same |
| M05 | value: the decoy flag computed on the foreign value | module | 16 | same |
| M06 | value: farthest foreign value instead of the nearest | module | 12 | same; `nearest_foreign_and_decoy_are_single_items` |
| M35 | value: the recorded item not converted to the unit of the atom | module | 4 | `a_recorded_item_is_compared_in_the_unit_of_the_atom`; the frozen-atoms counts |
| M07 | weight of the test: partial overlap instead of containment | module | 16 | `recorded_elsewhere_item_by_item_on_invented_atoms` |
| M08 | test for drugs: covering instead of the same regimen | module | 12 | same |
| M09 | cells: "Foreign only" and "Decoy only" exchanged | module | 20 | `cross_table_cells` |
| M10 | sign: second sentence when s_f is at least s_d | module | 1 | `second_sentence_only_when_foreign_is_above_decoy_in_the_governing_version` |
| M11 | sign: second sentence when s_f is below s_d | module | 5 | `frozen_atoms_give_both_pairs_...`; `sentences_take_their_numbers_...` |
| M12 | sentence governed by the other-item version | module | 4 | `part_a_and_part_b_on_invented_atoms`; `second_sentence_...` |
| M13 | interval rule: another rule named | module | 5 | `label_interval_rule_decision_and_place_are_those_of_the_draft`; `csv_layout_...` |
| M40 | interval rule: the rows of part b do not name it | module | 3 | `csv_layout_label_and_interval_rule_on_every_row` |
| M14 | label: the extension label on main-study rows | module | 6 | `label_interval_rule_...`; `csv_layout_...` |
| M15 | label: the tag after the full stop | module | 2 | `running_text_ends_with_the_tag_and_tables_do_not` |
| M16 | gate call: keys written without the gate | driver | 4 | `keys_command_needs_the_filing_record` |
| M17 | gate call: the filed table not needed | driver | 3 | `keys_command_needs_the_filing_record`; `keys_command_needs_the_filed_table` |
| M18 | gate call: the check against the frozen atoms removed | driver | 1 | `keys_command_needs_the_filed_table` |
| M19 | gate call: the `table` command writes a key | driver | 2 | `table_command_needs_no_record_reads_no_frame_and_writes_no_key` |
| M38 | gate call: the table read from the repository, not from the root of the gate | driver | 2 | `keys_command_needs_the_filing_record` |
| M20 | key name: the two versions exchange their names | module | 3 | `key_names_values_and_notes` |
| M21 | key name: another prefix | module | 4 | `label_interval_rule_...`; `key_names_values_and_notes` |
| M22 | key: s_d and s_f exchange their placeholders in the sentence | module | 1 | `sentences_take_their_numbers_from_registry_keys_only` |
| M23 | key: registry root not that of the gate | driver | 1 | `every_command_that_writes_a_key_calls_the_gate_in_its_first_line` |
| M24 | sentence: the wording of plan v1 ("another item") | module | 2 | `fixed_sentences_and_wording_are_those_of_the_draft` |
| M25 | sentence: the second sentence reworded | module | 1 | same |
| M26 | sentence: the decoy wording | module | 1 | same |
| M33 | sentence: one replaced wording changed | module | 2 | same; `wording_problems_...` |
| M37 | sentence: the record of `keys` inverts the rule of the second sentence | driver | 1 | `keys_command_needs_the_filing_record` |
| M27 | part b: roundness undefined counted as false | module | 4 | `part_a_and_part_b_on_invented_atoms` |
| M28 | part b: side of the foreign value instead of the decoy | module | 4 | same |
| M29 | part b: origin read from another field | module | 7 | same |
| M30 | layout: a level without item dropped | module | 8 | `a_level_without_item_stays_a_row_...` |
| M36 | layout: a level outside the fixed list dropped silently | module | 1 | `a_level_outside_the_fixed_list_is_an_error` |
| M31 | layout: `read_table` accepts another label or rule | module | 1 | `read_table_refuses_another_layout` |
| M32 | layout: column order of part a | module | 5 | `table_layout_is_that_of_the_draft` |
| M34 | driver: another output file | driver | 4 | `table_command_...`; `keys_command_needs_the_filing_record` |

How the harness works (scratch `mutants.py`, one process): the mutated module and driver are written under
`<scratch>/mut/<id>/` with their repository paths, the module is installed as `vnsoc.analysis.decoy_balance`,
`addendum7_frames.load_driver` and `make_root` are pointed at the copies (so that the hash list of each throw-away
root is that of the mutated code and the gate does not refuse for a reason other than the mutation), and the
registry stand-in accepts a caller under the mutant folder. One mutant is known to be equivalent and was not run:
removing `aid == atom["atom_id"] or` from the skip, because the item has its own family id.

## 8. Missing in the foundation (built inside the test file)

- Invented atoms of other kinds than a numeric dose in mg: `_num`, `_drugs`, `_bp` build atoms with another slot
  type, another unit, superseded and derived values, drug regimens and blood pressures. `a7.small_frozen` makes
  numeric items only.
- `_Fz`: the two attributes a command needs of `build_frame.Frozen` (`atoms`, and `meta` with `in_h1`) for a
  hand-made set of atoms.

Nothing of the foundation was edited. One observation, no change asked: `a7.temp_registry` accepts a `put` only from
a file under the repository or under the throw-away root, so a copy of a driver that runs from another folder is
refused; the mutant harness replaced it by the same rule with one more base.

## 9. Not done

- `results/tables/decoy_balance.csv` is not in the repository; `configs/addendum7.yaml` was not written; no key
  `bal.*` exists. All three wait for the steps of the plan (official run after review; step 5; step 6).
- The wording correction of section 6.4 in the manuscripts and the Appendix 8 entry: not done here (the manuscripts
  belong to another agent). `wording_problems` was not run on any manuscript.
- Table A6.21 itself (caption, rendering in Appendix 6): not written; the module gives the rows, the label and the
  two layouts.
- Point 8 of section 3 (the sentence says "another conflict family"; 31 of the 196 and 39 of the 119 holders have
  no conflict family) needs the author's decision before filing. No text was changed.
- No Δ by stratum, no per-kind split, no interval: by the decision of both texts.
- The whole test suite and `make verify` were not run (rule of the build).
