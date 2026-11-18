#!/usr/bin/env python
"""Currency and source-type flags of the foreign records used by conflict atoms (M2 review rev-clinician#3) and the
two-pass AI concept audit of population_match = partial pairs (rev-clinician#2).

Flags are set at SOURCE (document) level in SOURCES below, each with its basis and evidence, and propagated to every
record of that document; a few record-level overrides carry their own evidence. Nothing here edits data/frozen.

  $PY scripts/workflows/foreign_flags.py build              # -> data/interim/foreign_record_flags_v1.csv
  $PY scripts/workflows/foreign_flags.py count              # -> results/tables/conflict_by_foreign_currency.csv
  $PY scripts/workflows/foreign_flags.py partial-sample     # -> review/qc/partial_pairs/packet.jsonl, sample_frame.csv
  $PY scripts/workflows/foreign_flags.py partial-show <item_id> [--part blind|full]
  $PY scripts/workflows/foreign_flags.py partial-agreement  # pass_A/pass_B.jsonl -> agreement.json, referee_packet.jsonl
  $PY scripts/workflows/foreign_flags.py partial-final      # + referee.jsonl -> final.csv, final_summary.json

current_within_system (record level):
  yes      the document was not replaced by a later version of the SAME organisation / guideline series at the corpus
           freeze (15 Oct 2026), on the basis given in `basis`;
  no       a later document of the same organisation states (or its official page shows) that it replaces / updates
           this one, dated on or before the freeze; or (rule R2) the record's document is only partly updated and the
           same question carries a record of a later document of the same series in the store (store_pair);
  unclear  not checked, partial update not resolvable for the record, or successor date unknown.
Bases: successor_text (statement in a hashed, cached successor document; PDF page given) | org_page (official page of
the organisation, opened on checked_on) | org_publication (bibliographic record of the organisation's newer
publication) | later_org_doc_cites (a later document of the same organisation still cites it as applicable) |
web_search_no_successor (web search on checked_on found no later edition) | ledger (note of the project's source
ledger data/interim/foreign_sources at fetch time; checked_on = latest fetch date of the records) | ledger_collector
(document dated 2020 or later, chosen as the system's reference by the collector and not labelled a previous edition;
weak basis, used only for recent documents) | not_checked | store_pair (rule R2) | record_override.
source_type: guideline (the document issues clinical / public-health recommendations: guidelines, guidance, consensus or
position statements, practice parameters/advisories, standards of care, recommendation statements, MMWR R&R, WHO
clinical manuals, handbooks and technical packages, official treatment tables) | non_guideline (press release /
newsroom, fact sheet, slide deck, news or summary web page, third-party summary, training material or curriculum,
formulary / drug label / regulatory bulletin, toxicology monograph, programme framework, secondary reproduction,
commentary). source_subtype gives the detail; borderline cases are noted in `note`.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

FREEZE = "2026-10-15"
CHECKED = "2026-11-18"
SEED = 20261121
N_PARTIAL = 60
ATOMS = ROOT / "data" / "frozen" / "atoms_v1.jsonl"
QUESTIONS = ROOT / "data" / "frozen" / "questions_v1.jsonl"
STORE = ROOT / "data" / "interim" / "foreign_values.jsonl"
FLAGS_CSV = ROOT / "data" / "interim" / "foreign_record_flags_v1.csv"
TABLE_CSV = ROOT / "results" / "tables" / "conflict_by_foreign_currency.csv"
PP_DIR = ROOT / "review" / "qc" / "partial_pairs"
REVIEWER_EXAMPLES = [("A-1154_2024-395", "F-hypertension-272"), ("A-5904_2019-p001-166", "F-hypertension-035")]
FLAG_FIELDS = ["record_id", "org", "title", "version_date", "current_within_system", "superseded_by", "source_type",
               "evidence_url", "checked_on", "system", "source", "url", "doc_status", "basis", "source_subtype",
               "note", "n_conflict_atoms", "n_conflict_atoms_with_q", "n_conflict_atoms_with_q_conflicting"]

# ------------------------------------------------------------------------------------------- source-level table
SOURCES: dict[str, dict] = {}


def _s(url, org, title, status, stype, subtype, basis, evidence, lineage=(), superseded_by="", default=None, note="",
       checked=CHECKED):
    assert status in ("current", "superseded", "partial", "unclear"), status
    assert stype in ("guideline", "non_guideline"), stype
    assert status != "partial" or default in ("yes", "unclear"), url
    if url in SOURCES:
        raise ValueError(f"duplicate source {url}")
    SOURCES[url] = dict(org=org, title=title, status=status, source_type=stype, subtype=subtype, basis=basis,
                        evidence=evidence, lineage=tuple(lineage), superseded_by=superseded_by, default=default,
                        note=note, checked=checked)


IRIS = "https://iris.who.int/server/api/core/bitstreams/"
U_WHO_ARBO25 = IRIS + "634a55a5-327e-459b-a633-0650fe8ad6c9/content"
U_WHO_DEN09 = IRIS + "b1db05d8-0e97-469e-b529-464dca6de540/content"
U_WHO_MAL26 = IRIS + "d3c6488b-3ee6-41cb-960f-ddf0202cd74d/content"
U_WHO_TB26 = IRIS + "fb7951ad-797f-4382-9792-c5a0b3136100/content"
U_WHO_TB25 = IRIS + "f663f086-5d97-4355-beea-0635d47f1227/content"
U_WHO_HBV24 = IRIS + "34470cc8-af90-4d7b-a949-ef27e5d0726f/content"
U_WHO_HEP26 = IRIS + "186d4f3b-6f77-42d1-9392-efa6269ab7e8/content"
U_WHO_HIV21 = IRIS + "a4c03ed9-5446-4958-a26f-10e505c2679c/content"
U_RCUK21 = "https://www.resus.org.uk/sites/default/files/2021-05/Emergency%20Treatment%20of%20Anaphylaxis%20May%202021_0.pdf"
U_AWARE = IRIS + "61517f8b-3a34-413c-ae36-67a059ebe485/content"
U_KDIGO_GD21 = "https://kdigo.org/wp-content/uploads/2017/02/KDIGO-Glomerular-Diseases-Guideline-2021-English.pdf"
WHO = "WHO (global)"
SEARO = "WHO SEARO (South-East Asia regional office)"
WPRO = "WHO WPRO (Western Pacific regional office)"
ARBO_EV = (f"{U_WHO_ARBO25} PDF p.29: the specific recommendations of the 2025 guideline supersede those of previous "
           "documents; prior WHO guidance (ref. 5 = 2012 handbook, PDF p.109; ref. 33 = 2009 guidelines, PDF p.26) is "
           "kept for more detailed clinical management")
ARBO_SUP = "WHO guidelines for clinical management of arboviral diseases (Jul 2025), only where it makes a specific recommendation"
INCHEM = "WHO/IPCS (INCHEM)"
PIM_NOTE = "toxicology reference monograph, not versioned; currency not assessable"
LC = "ledger_collector"
LCNOTE = "recent document chosen as reference by the collector, not labelled a previous edition (weak basis)"

# --- WHO global, WHO regional offices
_s(IRIS + "4e1934d5-b97c-41f7-99a2-9bd99de7b313/content", WHO, "Dengue haemorrhagic fever: diagnosis, treatment, "
   "prevention and control, 2nd ed. (1997)", "superseded", "guideline", "guideline", "successor_text",
   f"{U_WHO_DEN09} Preface PDF p.7 (new edition after the 1997 2nd edition)", ("WHO_dengue",),
   "WHO Dengue guidelines, new edition (2009) -> WHO arboviral guidelines (2025)")
_s(U_WHO_DEN09, WHO, "Dengue: guidelines for diagnosis, treatment, prevention and control, new edition (2009)",
   "partial", "guideline", "guideline", "successor_text", ARBO_EV, ("WHO_dengue",), ARBO_SUP, default="yes")
_s(IRIS + "825eb07b-b372-4527-ac2f-fe6e8201c1c1/content", WHO, "Handbook for clinical management of dengue "
   "(WHO/TDR 2012)", "partial", "guideline", "clinical_handbook", "successor_text", ARBO_EV, ("WHO_dengue",), ARBO_SUP,
   default="yes")
_s(U_WHO_ARBO25, WHO, "Guidelines for clinical management of arboviral diseases (2025)", "current", "guideline",
   "guideline", "ledger", "ledger note: WHO global current", ("WHO_dengue",), checked="ledger")
_s(IRIS + "6053821b-9004-46f4-8413-a4947b27c0df/content", SEARO, "Comprehensive guidelines for prevention and control "
   "of dengue and DHF, revised and expanded (2011)", "current", "guideline", "guideline", "web_search_no_successor",
   "https://www.who.int/publications/i/item/9789290223870", ("SEARO_dengue",))
_s(IRIS + "c98d428c-2768-456b-9dcb-823468a5e4d6/content", WPRO, "Dengue clinical management: facilitator's training "
   "manual (2013)", "unclear", "non_guideline", "training_manual", "not_checked", "", ("WPRO_dengue",))
_s(IRIS + "a1df1e07-c356-49a0-85eb-8a27a9b0a549/content", WHO, "Guidelines for the treatment of malaria, 2nd ed. "
   "(2010)", "superseded", "guideline", "guideline", "successor_text",
   f"{U_WHO_MAL26} PDF p.31 ('This version of the Guidelines replaces all the previous versions')", ("WHO_malaria",),
   "WHO guidelines for malaria (consolidated; version 10 Sep 2026)")
for _u, _t in ((IRIS + "ca4597bf-647a-4cde-b150-9a4e1e5b991c/content", "PDF"),
               (IRIS + "999277b9-4aa3-4609-960f-b39d7283587b/content", "IRIS text copy")):
    _s(_u, WHO, f"Guidelines for the treatment of malaria, 3rd ed. (2015; {_t})", "superseded", "guideline",
       "guideline", "successor_text", f"{U_WHO_MAL26} PDF p.31 (replaces all previous versions); p.165, p.256 (3rd "
       "edition consolidated into the WHO guidelines for malaria)", ("WHO_malaria",),
       "WHO guidelines for malaria (consolidated; version 10 Sep 2026)")
_s(U_WHO_MAL26, WHO, "WHO guidelines for malaria (MAGICapp PDF, version 10 Sep 2026)", "current", "guideline",
   "guideline", LC, "", ("WHO_malaria",), checked="ledger", note=LCNOTE)
_s(IRIS + "d577a1ad-ae11-465a-be4d-7b865fa2b71c/content", WHO, "Malaria case management: P. vivax malaria field guide "
   "(2026)", "current", "guideline", "field_guide", LC, "", checked="ledger", note=LCNOTE)
TB_EV = (f"{U_WHO_TB26} PDF p.31 (DS-TB chapter brings together, without modification, all valid recommendations of "
         "the 2010 and 2017 guidelines); 2017 update PDF p.12")
_s(IRIS + "05c9871e-852d-493c-99a2-c7b419c90098/content", WHO, "Treatment of tuberculosis: guidelines, 4th ed. (2010)",
   "superseded", "guideline", "guideline", "successor_text", TB_EV, ("WHO_TB",),
   "WHO DS-TB guidelines 2017 update -> WHO consolidated guidelines on TB, Module 4 (2025; 2nd ed. 21 Sep 2026)")
_s(IRIS + "b4d54e27-0c0a-4cbb-8ffc-cf93dde8b017/content", WHO, "Guidelines for treatment of drug-susceptible TB and "
   "patient care, 2017 update", "superseded", "guideline", "guideline", "successor_text", TB_EV, ("WHO_TB",),
   "WHO consolidated guidelines on TB, Module 4 (2025; 2nd ed. 21 Sep 2026)")
_s(IRIS + "56364485-36dc-467f-b50c-23db380b13ab/content", WHO, "Consolidated guidelines on TB Module 4: DR-TB "
   "treatment (2020)", "superseded", "guideline", "guideline", "successor_text",
   f"{U_WHO_TB26} PDF p.78 (Box 2.1, recommendations incorporated; supersede earlier Module 4 documents); "
   f"{U_WHO_TB25} PDF p.55", ("WHO_TB",), "Module 4 DR-TB 2022 update -> Module 4 (2025) -> Module 4 2nd ed. (2026)")
_s(IRIS + "b4112461-7e9c-403c-808f-055f1dc3a54b/content", WHO, "Consolidated guidelines on TB Module 4: DR-TB "
   "treatment, 2022 update", "superseded", "guideline", "guideline", "successor_text",
   f"{U_WHO_TB25} PDF p.55 ('supersede ... Module 4: drug-resistant TB treatment published in 2022')", ("WHO_TB",),
   "WHO consolidated guidelines on TB Module 4 (2025) -> 2nd ed. (2026)")
_s(U_WHO_TB25, WHO, "Consolidated guidelines on TB Module 4: treatment and care, 1st ed. (2025)", "superseded",
   "guideline", "guideline", "successor_text", f"{U_WHO_TB26} PDF p.78 ('supersede ... Module 4: Treatment and care "
   "that were published in 2025')", ("WHO_TB",), "WHO consolidated guidelines on TB Module 4, 2nd ed. (21 Sep 2026)")
_s(U_WHO_TB26, WHO, "Consolidated guidelines on TB Module 4: treatment and care, 2nd ed. (2026)", "current",
   "guideline", "guideline", LC, "", ("WHO_TB",), checked="ledger", note=LCNOTE)
_s(IRIS + "3556af0b-860f-432d-a50d-8349ef636309/content", WHO, "Consolidated operational handbook on TB Module 4: "
   "treatment and care (2025)", "current", "guideline", "operational_handbook", "web_search_no_successor",
   "https://www.who.int/publications/i/item/9789240108141 (no 2026 edition of the handbook found)")
_s(IRIS + "3382c734-d40f-44f2-b2b9-0d4c79fcbc97/content", WHO, "Operational handbook on TB Module 1: TB preventive "
   "treatment, 1st ed. (2020)", "superseded", "guideline", "operational_handbook", "successor_text",
   IRIS + "9260fff0-c7ec-4a7f-982e-435b3301f7a2/content PDF p.16 (contents updated from the first edition released "
   "in 2020)", ("WHO_TPT_handbook",), "Operational handbook on TB Module 1, 2nd ed. (2024)")
_s(IRIS + "9260fff0-c7ec-4a7f-982e-435b3301f7a2/content", WHO, "Operational handbook on TB Module 1: TB preventive "
   "treatment, 2nd ed. (2024)", "current", "guideline", "operational_handbook", LC, "", ("WHO_TPT_handbook",),
   checked="ledger", note=LCNOTE)
_s(IRIS + "314ddea2-6fc2-4ff0-9357-a038feca1d31/content", WHO, "Consolidated guidelines on TB Module 1: prevention, "
   "TPT, 2nd ed. (2024)", "current", "guideline", "guideline", LC, "", checked="ledger", note=LCNOTE)
_s(IRIS + "0633a78b-581c-47f2-a148-bad704cc0e50/content", WHO, "Consolidated guidelines on TB Module 2: systematic "
   "screening (2021)", "current", "guideline", "guideline", LC, "", checked="ledger", note=LCNOTE)
_s(IRIS + "ae20e43e-17fd-4951-b475-3e36e166e7ae/content", WHO, "Consolidated guidelines on TB Module 3: diagnosis, "
   "4th ed. (2025)", "current", "guideline", "guideline", LC, "", checked="ledger", note=LCNOTE)
HBV_EV = (f"{U_WHO_HBV24} PDF p.29-31, p.49 (updated guidelines; some 2015 recommendations retained); {U_WHO_HEP26} "
          "Box 1.1 PDF p.26 still lists the 2015 guidelines among its foundation publications")
_s(IRIS + "51bfba1f-fbbe-4ae3-a950-48cf39601916/content", WHO, "Guidelines for the prevention, care and treatment of "
   "persons with chronic hepatitis B infection (2015)", "partial", "guideline", "guideline", "successor_text", HBV_EV,
   ("WHO_HBV",), "WHO hepatitis B guidelines (Mar 2024; updated recommendations)", default="unclear")
_s(IRIS + "0f59e1b2-aaa8-4956-ac98-fae343a6eac5/content", WHO, "Prevention of mother-to-child transmission of HBV: "
   "antiviral prophylaxis in pregnancy (2020)", "partial", "guideline", "guideline", "successor_text",
   f"{U_WHO_HBV24} PDF p.37 ('Updated recommendation (2020 guidelines on antiviral prophylaxis)'); {U_WHO_HEP26} "
   "Box 1.1 PDF p.26 lists the 2020 policy brief", ("WHO_HBV",), "WHO hepatitis B guidelines (2024), PMTCT update",
   default="unclear")
_s(U_WHO_HBV24, WHO, "Guidelines for the prevention, diagnosis, care and treatment of people with chronic hepatitis B "
   "infection (2024)", "current", "guideline", "guideline", "ledger", "ledger note: WHO current (source of 1740/2026)",
   ("WHO_HBV",), checked="ledger")
_s(U_WHO_HEP26, WHO, "Consolidated guidance on hepatitis B and C (2026)", "current", "guideline", "guideline",
   "ledger", "ledger note: WHO global current", ("WHO_HBV", "WHO_HCV"), checked="ledger")
_s(IRIS + "c55eb2dd-3b78-452d-b93c-a4471b2bdfed/content", WHO, "Hepatitis B vaccines: WHO position paper (July 2017)",
   "current", "guideline", "position_paper", "later_org_doc_cites", f"{U_WHO_HEP26} Box 1.1 PDF p.26 (foundation "
   "publication)")
HCV_SUP = "WHO HCV guidelines 2018 -> WHO updated HCV recommendations 2022 -> WHO consolidated hepatitis guidance 2026"
_s(IRIS + "8b9a57b7-cf92-4f76-8a4f-1ae52c3557c0/content", WHO, "Guidelines for the screening, care and treatment of "
   "persons with chronic hepatitis C infection (updated 2016)", "partial", "guideline", "guideline", "successor_text",
   IRIS + "2809e246-56e8-47de-90e1-e1bb2b6bf42f/content PDF p.23 (2018 guidelines change when and what to treat "
   "since the 2016 guidelines)", ("WHO_HCV",), HCV_SUP, default="unclear")
_s(IRIS + "2809e246-56e8-47de-90e1-e1bb2b6bf42f/content", WHO, "Guidelines for the care and treatment of persons "
   "diagnosed with chronic HCV infection (2018)", "partial", "guideline", "guideline", "successor_text",
   IRIS + "9c5821b1-2b09-4566-a030-7ad95e1ab682/content PDF p.18, p.33 (2022 update of key topics and chapters of the "
   "2018 guidelines); 2018 guidelines not listed in Box 1.1 of the 2026 consolidated guidance", ("WHO_HCV",),
   "WHO updated HCV recommendations 2022 -> WHO consolidated hepatitis guidance 2026", default="unclear")
_s(IRIS + "9c5821b1-2b09-4566-a030-7ad95e1ab682/content", WHO, "Updated recommendations on HCV treatment of "
   "adolescents and children, simplified service delivery and diagnostics (2022)", "current", "guideline",
   "guideline", "later_org_doc_cites", f"{U_WHO_HEP26} Box 1.1 PDF p.26 (foundation publication)", ("WHO_HCV",))
_s(IRIS + "b5c72be6-c401-4fa6-9b64-e5f1191a88a2/content", WHO, "Consolidated guidelines on the use of ARV drugs, 2nd "
   "ed. (2016)", "superseded", "guideline", "guideline", "successor_text",
   f"{U_WHO_HIV21} PDF p.14 ('This edition updates the 2016 WHO consolidated guidelines')", ("WHO_HIV",),
   "WHO consolidated HIV guidelines (Jul 2021) and later updates")
_s(U_WHO_HIV21, WHO, "Consolidated guidelines on HIV prevention, testing, treatment, service delivery and monitoring "
   "(2021)", "partial", "guideline", "guideline", "org_page", "https://www.who.int/publications/i/item/9789240031593 "
   "(not marked superseded; lists related updates since 2021: ART/vertical transmission/TB prevention Dec 2025, AHD "
   "Dec 2025, PEP 2024, service delivery 2025, cryptococcal 2022 ...)", ("WHO_HIV",),
   "WHO updated recommendations on HIV clinical management (Dec 2025) and other listed updates", default="unclear")
_s(IRIS + "f983cc6c-753d-4bed-8dfc-ce1ea671fdf9/content", WHO, "Guidelines for the diagnosis, prevention and "
   "management of cryptococcal disease in HIV (2018)", "unclear", "guideline", "guideline", "org_page",
   "https://www.who.int/publications/i/item/9789240031593 lists the 2022 cryptococcal guidelines as a later update; "
   "replacement statement not opened", ("WHO_HIV",), "WHO cryptococcal guidelines (Jun 2022) -> WHO AHD guidelines (2025)")
_s(IRIS + "15bfbf7f-9dc6-44fe-8dc5-1beb7be8848b/content", WHO, "Updated recommendations on HIV clinical management "
   "(Dec 2025)", "current", "guideline", "guideline", "org_page", "https://www.who.int/publications/i/item/"
   "9789240031593 (listed update; no newer consolidated edition listed)", ("WHO_HIV",))
_s(IRIS + "68dfe26f-ad54-4f60-b92f-b943b1a0d82c/content", WHO, "Guidelines on the management of advanced HIV disease "
   "(Dec 2025)", "current", "guideline", "guideline", "ledger", "ledger note: WHO current", ("WHO_HIV",),
   checked="ledger")
_s(IRIS + "fc3c8ce2-35d8-4b39-93b1-cb4d060767f0/content", WHO, "Guidelines for HIV post-exposure prophylaxis (2024)",
   "current", "guideline", "guideline", "ledger", "ledger note: WHO current", ("WHO_HIV",), checked="ledger")
_s(IRIS + "4c00671d-bd97-4eaf-9868-4319d481b094/content", WHO, "Optimal ARV dosing guidance for paediatric "
   "populations (2026)", "current", "guideline", "guideline", LC, "", ("WHO_HIV",), checked="ledger", note=LCNOTE)
_s(IRIS + "e473c7d1-1ba1-45b3-a511-20dbf7175292/content", WHO, "Guidelines for the treatment of genital herpes "
   "simplex virus (2016)", "current", "guideline", "guideline", "later_org_doc_cites",
   IRIS + "25ba8bf6-284d-4908-b688-497f0083e9bd/content (WHO consolidated STI operational handbook, Feb 2026: PDF "
   "p.35 and p.53 list the 2016 HSV guidelines among the WHO guidelines it implements)")
_s(IRIS + "5e5a11df-7044-46c3-a0d6-2a8d4ca96e95/content", WHO, "Guidelines for the treatment of Treponema pallidum "
   "(syphilis) (2016)", "partial", "guideline", "guideline", "ledger", "ledger note: updated by the WHO 2024 "
   "recommendations except congenital syphilis", ("WHO_STI_syphilis",),
   "WHO updated recommendations for N. gonorrhoeae, C. trachomatis and T. pallidum (2024)", default="unclear",
   checked="ledger")
_s(IRIS + "3cb57ec4-fc62-435c-a295-5cbaa5bd0676/content", WHO, "Updated recommendations for the treatment of N. "
   "gonorrhoeae, C. trachomatis and T. pallidum (2024)", "current", "guideline", "guideline", "ledger",
   "ledger note: WHO current", ("WHO_STI_syphilis",), checked="ledger")
_s(IRIS + "4c257fbc-c0a9-4016-8da7-8ba5c2409307/content", WHO, "Recommendations for the treatment of T. vaginalis, M. "
   "genitalium, Candida, BV and HPV (2024)", "current", "guideline", "guideline", "ledger", "ledger note: WHO current",
   checked="ledger")
_s(IRIS + "9ed88b17-a5ed-4d4b-ae29-b117da9f94cd/content", WHO, "Guidelines for the management of symptomatic STIs "
   "(2021)", "current", "guideline", "guideline", "ledger", "ledger note: WHO current", checked="ledger")
_s(IRIS + "25ba8bf6-284d-4908-b688-497f0083e9bd/content", WHO, "Consolidated operational handbook on STIs (2026)",
   "current", "guideline", "operational_handbook", LC, "", checked="ledger", note=LCNOTE)
_s(IRIS + "2f0e153a-ee81-43c8-b9b9-3e645eef7322/content", WHO, "Managing complications in pregnancy and childbirth, "
   "1st ed. (2000; 2007 print)", "superseded", "guideline", "clinical_manual", "successor_text",
   IRIS + "3bda1306-da5d-487d-b2ad-aff995112a7a/content title page 'Second Edition' (PDF p.1, p.5)", ("WHO_MCPC",),
   "MCPC 2nd ed. (2017)")
_s(IRIS + "3bda1306-da5d-487d-b2ad-aff995112a7a/content", WHO, "Managing complications in pregnancy and childbirth, "
   "2nd ed. (2017)", "current", "guideline", "clinical_manual", "web_search_no_successor",
   "https://wkc.who.int/resources/publications/i/item/9789241565493 (no later edition found)", ("WHO_MCPC",))
_s(IRIS + "e9f751fd-6eab-42cb-9e0c-0eb86a0365bb/content", "WHO/UNFPA/UNICEF/World Bank", "Pregnancy, childbirth, "
   "postpartum and newborn care: guide for essential practice, 3rd ed. (2015)", "unclear", "guideline",
   "clinical_manual", "not_checked", "")
_s(IRIS + "cee6df5c-d3b4-4097-af7a-405428dd221c/content", WHO, "WHO recommendations: drug treatment for severe "
   "hypertension in pregnancy (2018)", "current", "guideline", "guideline", "ledger", "ledger note: WHO current",
   checked="ledger")
_s(IRIS + "a3277bb9-06a8-44eb-bd5a-2680c07649fc/content", WHO, "WHO recommendation: calcium supplementation in "
   "pregnancy (2018)", "current", "guideline", "guideline", "ledger", "ledger note: WHO current", checked="ledger")
_s(IRIS + "76d9febc-540a-4a2e-8664-237f523a3e47/content", WHO, "WHO recommendations on antiplatelet agents for the "
   "prevention of pre-eclampsia (2021)", "current", "guideline", "guideline", "ledger", "ledger note: WHO current",
   checked="ledger")
_s(IRIS + "232f6c49-7817-4d45-87ad-7e319baac3bb/content", WHO, "Recommendations on care for women with diabetes during "
   "pregnancy (2025)", "current", "guideline", "guideline", LC, "", checked="ledger", note=LCNOTE)
_s(IRIS + "f062769d-f075-4a00-87af-0a2106e0bd04/content", WHO, "Guideline for the pharmacological treatment of "
   "hypertension in adults (2021)", "current", "guideline", "guideline", "ledger", "ledger note: WHO current",
   checked="ledger")
_s(IRIS + "21769583-367d-47f8-b1a3-4e1abc4a9639/content", WHO, "HEARTS technical package: evidence-based treatment "
   "protocols (2018)", "current", "guideline", "technical_package", "web_search_no_successor",
   "https://www.who.int/publications/i/item/WHO-NMH-NVI-18-3 (HEARTS package pages; no later edition of the protocols "
   "module found)")
_s(IRIS + "2a0b4f68-7155-4ad1-b543-945791e31830/content", WHO, "HEARTS-D: diagnosis and management of type 2 diabetes "
   "(2020)", "current", "guideline", "technical_package", "ledger", "ledger note: current", checked="ledger")
_s(IRIS + "ebfac2a6-7357-4c18-adc3-1af255d3fa54/content", WHO, "PEN implementation tools (2013), protocol 3.2 COPD",
   "superseded", "guideline", "technical_package", "successor_text",
   IRIS + "b9f09202-a320-4c07-ba2c-afe0d1186339/content PDF p.6, p.10 (PEN roadmap 2013 -> 2020 update), p.84 "
   "(cites the 2013 version)", ("WHO_PEN",), "WHO PEN package for primary health care (2020)")
_s(IRIS + "b9f09202-a320-4c07-ba2c-afe0d1186339/content", WHO, "WHO PEN package for primary health care (2020)",
   "current", "guideline", "technical_package", LC, "", ("WHO_PEN",), checked="ledger", note=LCNOTE)
_s(IRIS + "86d597c8-c11a-4ed5-9ee7-8b949ab03201/content", WHO, "Framework for the care of acute coronary syndrome and "
   "stroke (2024)", "current", "non_guideline", "programme_framework", LC, "", checked="ledger", note=LCNOTE)
_s(IRIS + "d0f9feb5-ed78-44d1-9e06-533a93352012/content", WHO, "Guideline: sodium intake for adults and children "
   "(2012)", "current", "guideline", "guideline", "ledger", "ledger note: current (audit 2 Oct 2026)", checked="ledger")
_s(IRIS + "72fe01f6-8c54-4a64-984e-7e20f4700b44/content", WHO, "Obesity: preventing and managing the global epidemic, "
   "TRS 894 (2000)", "unclear", "guideline", "technical_report", "not_checked", "")
_s(IRIS + "53228dc6-9520-421b-b5a2-f826967090cb/content", "WHO WPRO/IASO/IOTF", "The Asia-Pacific perspective: "
   "redefining obesity and its treatment (2000)", "unclear", "guideline", "consensus_report", "not_checked", "")
_s(IRIS + "ca408ade-05c9-4b7c-8967-6ee5b5e0ccd8/content", "IDF (reproduced in a WHO expert consultation report)",
   "Waist circumference and waist-hip ratio, WHO expert consultation (2011), Table 5.2 (IDF ethnic cut-offs)",
   "unclear", "non_guideline", "secondary_reproduction", "not_checked", "")
_s(IRIS + "0a743ce6-8c54-41f8-bb52-c58ad1353e72/content", WPRO, "Regional framework for the triple elimination of MTCT "
   "of HIV, hepatitis B and syphilis, 2018-2030", "unclear", "non_guideline", "programme_framework", "not_checked", "")
_s(IRIS + "83910cae-0a19-4a57-bd38-bd119ed92179/content", WPRO, "A guide to clinical management and public health "
   "response for HFMD (2011)", "current", "guideline", "guideline", "web_search_no_successor",
   "https://iris.who.int/signposting/describedby/55280930-006e-4ee5-9cfe-ac6d1a61e88a (no later edition found)")
_s(IRIS + "203cc3ab-107a-4ae6-9794-c477ed559ab3/content", SEARO, "Guidelines for the management of snakebites, 2nd ed. "
   "(2016)", "current", "guideline", "guideline", "web_search_no_successor",
   "https://www.who.int/publications/i/item/9789290225300 (no later edition found)")
_s(IRIS + "cd5e5fb1-1094-44ec-a76a-7db488f81581/content", SEARO, "IMAI district clinician manual, regional edition, "
   "vol. 2 (2021)", "current", "guideline", "clinical_manual", LC, "", checked="ledger", note=LCNOTE)
_s(IRIS + "ebb5d5b5-7fb2-4163-a9dd-a3a8598ef13f/content", WHO, "IMAI district clinician manual: hospital care for "
   "adolescents and adults, vol. 1 (2011)", "current", "guideline", "clinical_manual", "web_search_no_successor",
   "https://www.who.int/publications/i/item/imai-district-clinician-manual-hospital-care-adolescents-and-adults "
   "(no later global edition found; the 2021 SEARO edition is a regional adaptation)")
_s(IRIS + "8f110da0-22e6-4ef1-90e4-c9f1b7daa363/content", WHO, "Pocket book of hospital care for children, 2nd ed. "
   "(2013)", "current", "guideline", "clinical_manual", "web_search_no_successor",
   "https://www.who.int/publications/i/item/978-92-4-154837-3 (no 3rd edition found)")
_s(IRIS + "65ff6910-368f-416c-8ad3-958fc75d1dc1/content", WHO, "Oxygen therapy for children: manual for health "
   "workers (2016)", "unclear", "guideline", "clinical_manual", "not_checked", "")
_s(IRIS + "f99e5950-6e13-402b-9c2c-9e0d62adc93e/content", WHO, "Guide for clinical case management and IPC during a "
   "measles outbreak (2020)", "current", "guideline", "guideline", "ledger", "ledger note: WHO current", checked="ledger")
_s(IRIS + "e4294881-3da0-4c1e-852e-6aa3c06c8c46/content", WHO, "Treating measles in children (WHO/EPI/TRAM/97.02, "
   "updated 2004)", "unclear", "non_guideline", "training_material", "not_checked", "document PDF p.6-8 (slide set, "
   "facilitator questions; 'through training in effective measles case management')",
   note="training module; no WHO statement of replacement found; a newer WHO measles case-management guide exists (2020)")
_s(IRIS + "ebae84fc-9d27-420a-9e6f-41cb85873832/content", WHO, "Background document: diagnosis, treatment and "
   "prevention of typhoid fever (WHO/V&B/03.07, 2003)", "unclear", "guideline", "background_document",
   "web_search_no_successor", "", note="borderline type: background document that includes treatment tables; no WHO "
   "successor found (a 2011 'Guidelines for the management of typhoid fever' found online is a Zimbabwe MoH document)")
_s(IRIS + "ae354d78-f155-4d9b-98e8-831f76ae2a22/content", WHO, "Guidelines for the control of shigellosis (2005)",
   "current", "guideline", "guideline", "later_org_doc_cites", f"{U_AWARE} PDF p.199 ('As per WHO 2005 guidelines ...')")
_s(IRIS + "949906e1-efa4-4566-a223-22ce497e5b64/content", WHO, "Clinical management of acute pesticide intoxication "
   "(2008)", "unclear", "guideline", "guideline", "org_page", "document PDF p.6 (recommendations anticipated to remain "
   "valid until 2013); https://www.who.int/publications/i/item/9789241597456 (no newer edition found)",
   note="self-declared validity until 2013; not replaced")
_s(IRIS + "66b902c1-77e3-4971-adaf-71551b3995b9/content", WHO, "Community management of opioid overdose (2014)",
   "unclear", "guideline", "guideline", "not_checked", "")
_s(IRIS + "f9f77952-80b0-4a25-92d7-edce3241af13/content", WHO, "Current recommendations for treatment of tetanus "
   "during humanitarian emergencies (2010)", "current", "guideline", "technical_note", "web_search_no_successor",
   "https://www.who.int/publications/i/item/current-recommendations-for-treatment-of-tetanus-during-humanitarian-"
   "emergencies (no later WHO version found)")
_s(IRIS + "614b1dd8-8006-489d-a83c-51c657f8d3f2/content", WHO, "WHO Model Formulary 2008", "current", "non_guideline",
   "formulary", "org_page", "https://www.who.int/publications/i/item/9789241547659 (no later general edition; WHO "
   "catalogue type 'Guideline', page date 12 May 2010)", note="BORDERLINE: drug-reference formulary classified "
   "non_guideline under the formulary/drug-label rule; WHO's catalogue labels it 'Guideline'; project ledger: "
   "formulary, not a clinical guideline")
_s(U_AWARE, WHO, "The WHO AWaRe antibiotic book (2022)", "current", "guideline", "guideline",
   "web_search_no_successor", "https://www.who.int/publications/i/item/9789240062382 (being updated; no new edition)")
_s(IRIS + "f2a6cc96-7387-42c5-9a63-f5fa4216f58c/content", WHO, "Guidelines on meningitis diagnosis, treatment and care "
   "(2025)", "current", "guideline", "guideline", "ledger", "ledger note: WHO current", checked="ledger")
_s(IRIS + "0bc42750-f512-4ef4-b8b0-93214d2d6921/content", WHO, "Practical manual on meningitis diagnosis, treatment "
   "and care (2026)", "current", "guideline", "clinical_manual", LC, "", checked="ledger", note=LCNOTE)
_s(IRIS + "f572acf9-8767-406d-9eee-5ed010ebba08/content", WHO, "Clinical practice guidelines for influenza (2024)",
   "current", "guideline", "guideline", "web_search_no_successor",
   "https://www.who.int/publications/i/item/9789240097759 (no 2025/2026 update found)")
_s("https://files.magicapp.org/guideline/5f0963f2-daa8-4d20-b0fc-eab3bcf69c48/published_guideline_10802-1_0.pdf", WHO,
   "Guideline on GLP-1 therapies for obesity in adults (MAGICapp v1.0, Dec 2025)", "current", "guideline",
   "guideline", LC, "", checked="ledger", note=LCNOTE)
for _u, _t in (("https://www.who.int/news-room/fact-sheets/detail/hypertension", "Hypertension"),
               ("https://www.who.int/news-room/fact-sheets/detail/obesity-and-overweight", "Obesity and overweight"),
               ("https://www.who.int/news-room/fact-sheets/detail/healthy-diet", "Healthy diet")):
    _s(_u, WHO, f"WHO fact sheet: {_t}", "current", "non_guideline", "fact_sheet", LC, "", checked="ledger",
       note=LCNOTE)
for _u, _t in (("pim865.htm", "865: Phosphine (1997)"), ("pim127.htm", "127: DDT (1999)"),
               ("pim576.htm", "576: Endosulfan (2000)")):
    _s("https://www.inchem.org/documents/pims/chemical/" + _u, INCHEM, f"Poisons Information Monograph {_t}", "unclear",
       "non_guideline", "toxicology_monograph", "not_checked", "", note=PIM_NOTE)
_s("https://www.inchem.org/documents/pims/fungi/pimg027.htm", INCHEM,"Poisons Information Monograph G027: Psilocybe "
   "(2000)", "unclear", "non_guideline", "toxicology_monograph", "not_checked", "", note=PIM_NOTE)

# --- United States
_s("https://www.nhlbi.nih.gov/files/docs/guidelines/jnc7full.pdf", "NHLBI (JNC 7)", "Seventh Report of the Joint "
   "National Committee on high blood pressure (JNC 7, 2003/2004)", "superseded", "guideline", "guideline", "org_page",
   "https://easternstates.heart.org/?p=8216 (AHA, 14 Nov 2017: 2017 guideline is 'the first update to comprehensive "
   "U.S. guidelines on blood pressure detection and treatment since 2003'); https://newsroom.heart.org/news/"
   "new-high-blood-pressure-guideline-emphasizes-prevention-early-treatment-to-reduce-cvd-risk (2025 guideline "
   "'replaces the 2017 guideline')", ("US_HTN",),
   "2017 ACC/AHA high blood pressure guideline -> 2025 AHA/ACC high blood pressure guideline",
   note="NHLBI JNC 7 page itself shows no status notice (checked 2026-11-18)")
_s("https://www.aafp.org/pubs/afp/issues/2014/1001/p503.html", "JNC 8 panel (summary in Am Fam Physician)",
   "2014 evidence-based guideline for high blood pressure in adults (JNC 8), AAFP practice-guideline summary",
   "unclear", "non_guideline", "third_party_summary", "not_checked", "",
   note="panel report not issued by NHLBI; successor lineage ambiguous")
_s("https://newsroom.heart.org/news/new-high-blood-pressure-guideline-emphasizes-prevention-early-treatment-to-reduce-"
   "cvd-risk", "AHA/ACC", "2025 AHA/ACC high blood pressure guideline, AHA newsroom release", "current",
   "non_guideline", "press_release", "org_page", "the release itself (2025 guideline replaces 2017)", ("US_HTN",))
_s("https://www.acc.org/latest-in-cardiology/articles/2025/10/01/01/new-in-clinical-guidance-hbp", "AHA/ACC",
   "2025 AHA/ACC high blood pressure guideline, ACC 'New in Clinical Guidance' key points", "current", "non_guideline",
   "summary_web_page", LC, "", ("US_HTN",), checked="ledger", note=LCNOTE)
_s("https://hfsa.org/sites/default/files/2022-04/ACC-AHA-HFSA-JCF-HFGuidelines-Top10.pdf", "AHA/ACC/HFSA",
   "2022 heart failure guideline, HFSA 'Top 10 take-home messages' slides", "current", "non_guideline", "slide", LC,
   "", checked="ledger", note=LCNOTE)
for _u, _t in (("12690187", "§10 Cardiovascular disease"), ("12690186", "§13 Older adults"),
               ("12690181", "§15 Pregnancy"), ("12690180", "§16 Hospital"), ("12690183", "§2 Diagnosis"),
               ("12690178", "§6 Glycemic goals"), ("12690172", "§8 Obesity"), ("12690185", "§9 Pharmacologic")):
    _s(f"https://pmc.ncbi.nlm.nih.gov/articles/PMC{_u}/", "ADA", f"Standards of Care in Diabetes 2026, {_t}",
       "current", "guideline", "guideline", LC, "", checked="ledger",
       note=LCNOTE + "; 2026 'Living Standards' updates not checked")
_s("https://professional.diabetes.org/sites/dpro/files/2025-12/2026-ADA-SOC-Slide-Deck-all-recommendations-12-8-25.pptx",
   "ADA", "Standards of Care in Diabetes 2026, slide deck of all recommendations", "current", "non_guideline", "slide",
   LC, "", checked="ledger", note=LCNOTE)
_s("https://www.ebi.ac.uk/europepmc/webservices/rest/PMC6245208/fullTextXML", "ADA/EASD", "Management of "
   "hyperglycemia in type 2 diabetes, consensus report 2018", "superseded", "guideline", "consensus_statement",
   "org_publication", "https://doi.org/10.2337/dci22-0034 (ADA/EASD consensus report 2022, Diabetes Care "
   "2022;45(11):2753-2786; built on the 2012/2015/2018/2019 editions)", ("ADA_EASD",), "ADA/EASD consensus report 2022")
AASLD_HBV_PAGE = ("https://www.aasld.org/practice-guidelines/hepatitis-b (2025 AASLD-IDSA practice guideline is the "
                  "primary guidance; the 2018 guidance is listed under 'Go back in time' additional resources)")
for _u in ("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id=5975958",):
    _s(_u, "AASLD", "AASLD 2018 hepatitis B guidance (Terrault et al., Hepatology 2018)", "partial", "guideline",
       "guideline", "org_page", AASLD_HBV_PAGE, ("AASLD_HBV",),
       "AASLD-IDSA practice guideline on treatment of chronic hepatitis B (2025)", default="unclear")
_s("https://www.aasld.org/sites/default/files/2025-11/CHB%20Educational%20Slide%20Set%20Final%202.pdf", "AASLD/IDSA",
   "AASLD-IDSA practice guideline on treatment of chronic HBV (2025), official educational slide set", "current",
   "non_guideline", "slide", LC, "", ("AASLD_HBV",), checked="ledger", note=LCNOTE)
for _u, _t in (("https://www.hcvguidelines.org/guidance/incomplete-adherence/", "Incomplete adherence"),
               ("https://www.hcvguidelines.org/unique-populations/decompensated-cirrhosis", "Decompensated cirrhosis"),
               ("https://www.hcvguidelines.org/guidance/sofosbuvir-based-and-elbasvir-grazoprevir-treatment-failures/",
                "SOF-based and EBR/GZR failures"),
               ("https://www.hcvguidelines.org/treatment-naive/simplified-treatment-compensated-cirrhosis",
                "Simplified treatment, compensated cirrhosis"),
               ("https://www.hcvguidelines.org/treatment-naive/simplified-treatment", "Simplified treatment")):
    _s(_u, "AASLD/IDSA", f"HCV Guidance (living web guidance): {_t}", "current", "guideline", "guideline", "ledger",
       "living web guidance; page date in ledger", checked="ledger")
_s("https://www.cdc.gov/tb/publications/guidelines/pdf/clin-infect-dis.-2016-nahid-cid_ciw376.pdf", "ATS/CDC/IDSA",
   "Treatment of drug-susceptible tuberculosis (Nahid et al., CID 2016)", "partial", "guideline", "guideline",
   "successor_text", "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id=11755361 (ATS/CDC/ERS/IDSA "
   "2025: 'a targeted update to the treatment of TB' - 4-month DS-TB regimens, novel DR-TB regimens; other 2016 "
   "recommendations not addressed)", ("ATS_TB",),
   "ATS/CDC/ERS/IDSA updates on DS- and DR-TB treatment (2025), for the questions it addresses", default="yes")
_s("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id=11755361", "ATS/CDC/ERS/IDSA", "Updates on the "
   "treatment of drug-susceptible and drug-resistant TB (AJRCCM 2025)", "current", "guideline", "guideline", LC, "",
   ("ATS_TB",), checked="ledger", note=LCNOTE)
_s("https://www.thoracic.org/statements/resources/tb-opi/diagnosis-of-tuberculosis-in-adults-and-children.PDF",
   "ATS/IDSA/CDC", "Diagnosis of tuberculosis in adults and children (CID 2017)", "current", "guideline", "guideline",
   "web_search_no_successor", "https://www.cdc.gov/tb/hcp/clinical-guidance/index.html (CDC lists the 2017 "
   "diagnosis guideline; no newer diagnosis guideline found)")
_s("https://www.cdc.gov/mmwr/volumes/69/rr/pdfs/rr6901a1-H.pdf", "NTCA/CDC", "Guidelines for the treatment of latent TB "
   "infection (MMWR RR 2020)", "current", "guideline", "guideline", LC, "", checked="ledger", note=LCNOTE)
_s("https://www.cdc.gov/tb/media/Core_Curriculum_TB_eBook.pdf", "CDC", "Core Curriculum on Tuberculosis, 7th ed. "
   "(2021)", "current", "non_guideline", "educational_curriculum", LC, "", checked="ledger", note=LCNOTE)
_s("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id=8375621", "ATS/ERS/ESCMID/IDSA", "Treatment of "
   "NTM pulmonary disease (2020)", "current", "guideline", "guideline", LC, "", checked="ledger", note=LCNOTE)
_s("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id=6812437", "ATS/IDSA", "Diagnosis and "
   "treatment of adults with community-acquired pneumonia (AJRCCM 2019)", "partial", "guideline", "guideline",
   "org_page", "https://www.eurekalert.org/news-releases/1105608 (ATS release 11 Nov 2025: 2025 update revises "
   "corticosteroid and outpatient antibiotic-duration recommendations, adds 2 new questions; doi "
   "10.1164/rccm.202507-1692ST)", ("ATS_CAP",),
   "ATS 2025 CAP guideline update (for the 4 questions it addresses)", default="yes")
_s("https://www.cdc.gov/dengue/media/pdfs/2024/05/20240521_342849-B_PRESS_READY_PocketGuideDCMC_UPDATE.pdf", "CDC",
   "Dengue clinical management pocket guide (May 2024)", "current", "guideline", "clinical_pocket_guide",
   "web_search_no_successor", "https://www.cdc.gov/dengue/hcp/pocketguide/index.html (no later version found)")
_s("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id=12064164", "CDC", "Antiretroviral nPEP "
   "recommendations, United States, 2025 (MMWR RR 74(1))", "current", "guideline", "guideline", LC, "",
   checked="ledger", note=LCNOTE)
_s("https://stacks.cdc.gov/view/cdc/112360/cdc_112360_DS1.pdf", "CDC", "PrEP for the prevention of HIV infection in "
   "the US, 2021 update", "current", "guideline", "guideline", "org_page",
   "https://www.cdc.gov/hivnexus/hcp/prep/index.html (points to the 2021 update)")
_s("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id=8344968", "CDC", "Sexually transmitted "
   "infections treatment guidelines, 2021 (MMWR RR 70(4))", "current", "guideline", "guideline", "org_page",
   "https://www.cdc.gov/std/treatment-guidelines/default.htm (names the 2021 edition)")
_s("https://www.cdc.gov/malaria/media/pdfs/2026/06/Malaria-Treatment-Tables-8-11-26.pdf", "CDC", "Malaria in the "
   "United States: treatment tables (Jun/Aug 2026)", "current", "guideline", "treatment_tables", LC, "",
   checked="ledger", note=LCNOTE)
_s("https://www.cdc.gov/mmwr/pdf/wk/mm6228.pdf", "CDC", "Updated recommendations for use of VariZIG, 2013 (MMWR "
   "62(28))", "unclear", "guideline", "guideline", "not_checked", "")
HBV_ACIP_NOTE = ("ACIP voted on 5 Dec 2025 to change the birth-dose recommendation for infants of HBsAg-negative "
                 "mothers (CDC adoption reported, not verified on a CDC page); infants of HBsAg-positive mothers not "
                 "shown changed")
for _u in ("https://www.cdc.gov/mmwr/volumes/67/rr/pdfs/rr6701-H.pdf",
           "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id=5837403"):
    _s(_u, "CDC/ACIP", "Prevention of hepatitis B virus infection in the United States (MMWR RR 2018;67(1))", "partial",
       "guideline", "guideline", "web_search_no_successor", "", ("CDC_ACIP_HBV",), "", default="unclear",
       note=HBV_ACIP_NOTE)
_s("https://www.cdc.gov/mmwr/pdf/rr/rr6204.pdf", "CDC/ACIP", "Prevention of measles, rubella, CRS and mumps, 2013 "
   "(MMWR RR 62(4))", "current", "guideline", "guideline", "later_org_doc_cites",
   "https://www.cdc.gov/measles/downloads/measles-immune-globulin-post-exposure-prophylaxis.pdf (CDC IG PEP "
   "factsheet cites the 2013 MMWR; seen via web search 2026-11-18)")
_s("https://www.cdc.gov/mmwr/pdf/wk/mm6140.pdf", "CDC/ACIP", "Use of PCV13 and PPSV23 for adults with "
   "immunocompromising conditions (MMWR 2012)", "superseded", "guideline", "guideline", "successor_text",
   "https://www.cdc.gov/mmwr/volumes/71/wr/pdfs/mm7104a1-H.pdf (title 'Updated Recommendations of the ACIP'; PDF "
   "p.2: earlier age/risk-specific recommendations simplified in the new recommendations)", ("CDC_ACIP_PCV",),
   "ACIP updated recommendations on PCV15/PCV20 for adults (MMWR 2022)")
_s("https://www.cdc.gov/mmwr/volumes/71/wr/pdfs/mm7104a1-H.pdf", "CDC/ACIP", "Use of PCV15 and PCV20 among US adults "
   "(MMWR 2022)", "partial", "guideline", "guideline", "not_checked", "", ("CDC_ACIP_PCV",),
   "later ACIP adult pneumococcal updates (not verified)", default="unclear")
_s("https://www.cdc.gov/mmwr/pdf/rr/rr5811.pdf", "CDC/NIH/HIVMA/PIDS/AAP", "Guidelines for the prevention and "
   "treatment of OIs among HIV-exposed and HIV-infected children (MMWR RR 2009)", "superseded", "guideline",
   "guideline", "org_page", "https://ClinicalInfo.HIV.gov/sites/default/files/guidelines/archive/pediatric-oi-2022-05-"
   "06.pdf (archived 2022 version on the official site; the guideline has been a living web document since 2009, "
   "now 'Prevention and Treatment of OIs in Children With and Exposed to HIV'; seen via web search 2026-11-18, the "
   "site returns 403 to automated fetch)", ("US_pedOI",), "living HHS pediatric OI guidelines (clinicalinfo.hiv.gov)")
_s("https://escholarship.org/content/qt2595546v/qt2595546v.pdf", "HIVMA/IDSA", "Primary care guidance for persons "
   "with HIV, 2024 update", "current", "guideline", "guideline", LC, "", checked="ledger", note=LCNOTE)
_s("https://www.idsociety.org/practice-guideline/healthcare-associated-ventriculitis-and-meningitis/", "IDSA",
   "Healthcare-associated ventriculitis and meningitis (CID 2017)", "current", "guideline", "guideline", "org_page",
   "the IDSA page itself (labelled CURRENT)")
_s("https://www.idsociety.org/globalassets/idsa/practice-guidelines/2018-seasonal-influenza.pdf", "IDSA", "2018 update "
   "on seasonal influenza (CID 2019)", "current", "guideline", "guideline", "org_page",
   "https://www.idsociety.org/practice-guideline/influenza/ (labelled CURRENT)")
_s("https://kdigo.org/wp-content/uploads/2026/06/KDOQI-US-Commentary-on-KDIGO-2026-Anemia-Guideline.pdf", "NKF-KDOQI",
   "KDOQI US commentary on the KDIGO 2026 anemia guideline", "current", "non_guideline", "commentary", LC, "",
   checked="ledger", note=LCNOTE)
_s("https://www.uspreventiveservicestaskforce.org/uspstf/recommendation/obesity-in-adults-interventions", "USPSTF",
   "Weight loss to prevent obesity-related morbidity in adults (2018)", "current", "guideline",
   "recommendation_statement", "ledger", "ledger note: page says update in progress; 2018 still in effect",
   checked="ledger")
_s("https://www.uspreventiveservicestaskforce.org/uspstf/recommendation/screening-for-prediabetes-and-type-2-diabetes",
   "USPSTF", "Screening for prediabetes and type 2 diabetes (2021)", "current", "guideline", "recommendation_statement",
   "ledger", "ledger note: current (audit 2 Oct 2026)", checked="ledger")
_s("https://www.uspreventiveservicestaskforce.org/uspstf/recommendation/low-dose-aspirin-use-for-the-prevention-of-"
   "morbidity-and-mortality-from-preeclampsia-preventive-medication", "USPSTF", "Aspirin to prevent preeclampsia "
   "(2021)", "current", "guideline", "recommendation_statement", "ledger", "ledger note: current", checked="ledger")
_s("https://www.acog.org/clinical/clinical-guidance/practice-advisory/articles/2021/12/low-dose-aspirin-use-for-the-"
   "prevention-of-preeclampsia-and-related-morbidity-and-mortality", "ACOG/SMFM", "Practice advisory: low-dose aspirin "
   "for preeclampsia prevention (2021, reaffirmed 2022)", "current", "guideline", "practice_advisory", LC, "",
   checked="ledger", note=LCNOTE)
_s("https://www.healthquality.va.gov/HEALTHQUALITY/guidelines/CD/copd/VADODCOPDCPGFinal508.pdf", "VA/DoD",
   "Management of COPD, version 3.0 (2021)", "current", "guideline", "guideline", "web_search_no_successor", "")
_s("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id=10563586", "ACR", "2020 ACR guideline for the "
   "management of gout", "current", "guideline", "guideline", LC, "", checked="ledger", note=LCNOTE)
_s("https://assets.contentstack.io/v3/assets/bltee37abb6b278ab2c/bltdeb3e67a69a4528a/lupus-guideline-lupus-nephritis-"
   "2024.pdf", "ACR", "2024 ACR guideline for lupus nephritis (2025)", "current", "guideline", "guideline", LC, "",
   checked="ledger", note=LCNOTE)
_s("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id=7525144", "ACR/NKF", "Consensus: IV iodinated "
   "contrast media in kidney disease (2020)", "current", "guideline", "consensus_statement", LC, "", checked="ledger",
   note=LCNOTE)
_s("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id=11104284", "ACC/AHA/ACCP/HRS", "2023 atrial "
   "fibrillation guideline", "current", "guideline", "guideline", LC, "", checked="ledger", note=LCNOTE)
_s("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id=11062890", "HRS/APHRS/LAHRS", "2023 guideline "
   "on cardiac physiologic pacing", "current", "guideline", "guideline", LC, "", checked="ledger", note=LCNOTE)
_s("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id=12782132", "ACC/AHA", "2024 lower-extremity "
   "PAD guideline", "current", "guideline", "guideline", LC, "", checked="ledger", note=LCNOTE)
_s("https://www.acep.org/siteassets/sites/acep/media/clinical-policies/thrombolytics-for-the-management-of-acute-"
   "ischemic-stroke-b.pdf", "ACEP", "Clinical policy: thrombolytics for AIS in the ED (2024)", "current", "guideline",
   "clinical_policy", LC, "", checked="ledger", note=LCNOTE)
for _u in ("https://www.aaaai.org/Aaaai/media/Media-Library-PDFs/Allergist%20Resources/Statements%20and%20Practice%20"
           "Parameters/Anaphylaxis-Practice-Paramaters-2023.pdf",):
    _s(_u, "AAAAI/ACAAI", "Anaphylaxis: 2023 practice parameter update", "current", "guideline", "practice_parameter",
       LC, "", checked="ledger", note=LCNOTE)
for _u, _t in (("7667898", "Home oxygen therapy for adults with chronic lung disease"),
               ("7427384", "Long-term NIV in chronic stable hypercapnic COPD"),
               ("7193862", "Pharmacologic management of COPD")):
    _s(f"https://www.ebi.ac.uk/europepmc/webservices/rest/PMC{_u}/fullTextXML", "ATS", f"ATS 2020 clinical practice "
       f"guideline: {_t}", "current", "guideline", "guideline", LC, "", checked="ledger", note=LCNOTE)
_s("https://www.ebi.ac.uk/europepmc/webservices/rest/PMC3557896/fullTextXML", "HHS/CDC (workshop)", "Workshop on "
   "treatment of and PEP for B. pseudomallei and B. mallei, 2010 (Emerg Infect Dis 2012)", "current", "guideline",
   "consensus_report", "web_search_no_successor", "https://www.cdc.gov/melioidosis/hcp/clinical-overview/index.html "
   "(CDC clinician page; no later HHS/CDC treatment recommendation found)")

# --- Europe / UK
_s("https://www.eshonline.org/esh-content/uploads/2018/10/Download-1.pdf", "ESC/ESH", "2018 ESC/ESH hypertension "
   "guidelines, official slide set", "superseded", "non_guideline", "slide", "org_page",
   "https://www.escardio.org/Guidelines/Clinical-Practice-Guidelines/Elevated-Blood-Pressure-and-Hypertension (2024 "
   "ESC guidelines, 30 Aug 2024, 'update the 2018 ESC/ESH guidelines')", ("ESC_HTN",),
   "2024 ESC guidelines for elevated blood pressure and hypertension")
_s("https://bhiva.org/wp-content/uploads/2025/06/BHIVA-guidelines-on-the-management-of-HIV-in-pregnancy-and-the-"
   "postpartum-period.pdf", "BHIVA", "HIV in pregnancy and the postpartum period (2025)", "current", "guideline",
   "guideline", LC, "", checked="ledger", note=LCNOTE)
_s("https://www.brit-thoracic.org.uk/document-library/guidelines/emergency-oxygen/bts-guideline-for-oxygen-use-in-"
   "adults-in-healthcare-and-emergency-settings/", "BTS", "Oxygen use in adults in healthcare and emergency settings "
   "(2017)", "unclear", "guideline", "guideline", "not_checked", "")
_s("https://www.brit-thoracic.org.uk/document-library/guidelines/long-term-macrolide-use/british-thoracic-society-"
   "guideline-for-the-use-of-long-term-macrolides-in-adults-with-respiratory-disease/", "BTS", "Long-term macrolides "
   "in adults with respiratory disease (2020)", "current", "guideline", "guideline", LC, "", checked="ledger",
   note=LCNOTE)
_s("https://www.brit-thoracic.org.uk/document-library/guidelines/pneumonia-adults/bts-guidelines-for-the-management-of-"
   "community-acquired-pneumonia-in-adults-2009-update/", "BTS", "Management of CAP in adults: update 2009",
   "unclear", "guideline", "guideline", "web_search_no_successor", "https://pmc.ncbi.nlm.nih.gov/articles/PMC4442154 "
   "(BTS working group: follow NICE CG191 where five recommendations differ; BTS library still hosts the 2009 "
   "guideline)", note="partly overridden by BTS's own advice to follow NICE (a different body) on 5 recommendations; "
   "which records are affected not resolved")
_s("https://www.brit-thoracic.org.uk/document-library/guidelines/niv/btsics-guideline-for-the-ventilatory-management-of-"
   "acute-hypercapnic-respiratory-failure-in-adults/", "BTS/ICS", "Ventilatory management of acute hypercapnic "
   "respiratory failure in adults (2016)", "current", "guideline", "guideline", "web_search_no_successor", "")
_s("https://www.brit-thoracic.org.uk/document-library/guidelines/ntm/bts-guideline-for-the-management-of-non-"
   "tuberculous-mycobacterial-pulmonary-disease/", "BTS", "Management of NTM pulmonary disease (2017)", "unclear",
   "guideline", "guideline", "not_checked", "")
_s("https://www.eacsociety.org/media/guidelines-12.0.pdf", "EACS", "EACS Guidelines version 12.0 (Oct 2023)",
   "superseded", "guideline", "guideline", "successor_text", "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
   "efetch.fcgi?db=pmc&id=12757896 (EACS v13.0 summary, HIV Med 2026: 21st update; v12.1 released Nov 2024); "
   "https://www.eacsociety.org/guidelines/guidelines-archive/", ("EACS",), "EACS v12.1 (Nov 2024) -> v13.0 (Oct 2025)")
_s("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id=12757896", "EACS", "EACS Guidelines version "
   "13.0 (Oct 2025), major revision summary (HIV Med 2026)", "unclear", "guideline", "guideline_summary_by_issuer",
   "org_page", "https://www.eacsociety.org/ (v13.1 announced as available; release date not shown)", ("EACS",),
   "EACS v13.1 (release date not found; may be after the freeze)")
_s("https://easl.eu/wp-content/uploads/2018/10/HepB-English-report.pdf", "EASL", "EASL 2017 clinical practice "
   "guidelines on hepatitis B (J Hepatol 2017)", "superseded", "guideline", "guideline", "org_publication",
   "https://doi.org/10.1016/j.jhep.2025.03.018 (Europe PMC PMID 40348683: 'The updated EASL Clinical Practice "
   "Guidelines' on HBV, J Hepatol 2025;83(2):502-583, epub 10 May 2025)", ("EASL_HBV",),
   "EASL clinical practice guidelines on HBV (2025)")
_s("https://easl.eu/wp-content/uploads/2020/10/EASL-recommendations-on-treatment-of-hepatitis-C.pdf", "EASL",
   "EASL recommendations on treatment of hepatitis C: final update of the series (2020)", "current", "guideline",
   "guideline", "ledger", "ledger note: current (last of the series)", checked="ledger")
_s("https://www.ebi.ac.uk/europepmc/webservices/rest/PMC5644856/fullTextXML", "EASO", "European guidelines for obesity "
   "management in adults (2015)", "unclear", "guideline", "guideline", "not_checked", "",
   note="relation to the EASO 2024 framework not established")
_s("https://www.nature.com/articles/s41591-024-03095-3", "EASO", "A new framework for the diagnosis, staging and "
   "management of obesity in adults (2024)", "current", "guideline", "consensus_statement", LC, "", checked="ledger",
   note=LCNOTE)
_s("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id=10069946", "ERS/ESICM/ESCMID/ALAT", "Severe "
   "community-acquired pneumonia guidelines (2023)", "current", "guideline", "guideline", LC, "", checked="ledger",
   note=LCNOTE)
EP = "https://www.ebi.ac.uk/europepmc/webservices/rest/"
_s(EP + "PMC8370083/fullTextXML", "ESO", "Expedited recommendation on short-term DAPT after minor stroke/TIA (2021)",
   "current", "guideline", "guideline", LC, "", ("ESO_stroke",), checked="ledger", note=LCNOTE)
_s(EP + "PMC8370078/fullTextXML", "ESO", "Guidelines on blood pressure management in AIS and ICH (2021)",
   "superseded", "guideline", "guideline", "successor_text", EP + "PMC13151662/fullTextXML (2025 update to the ESO "
   "BP guideline: 'In light of new data published since the previous ESO guidelines, this update provides revised ... "
   "recommendations')", ("ESO_BP", "ESO_stroke"), "2025 update to the ESO guideline on BP management (Eur Stroke J 2026)")
_s(EP + "PMC13151662/fullTextXML", "ESO", "2025 update to the ESO guideline on BP management in AIS and ICH",
   "current", "guideline", "guideline", LC, "", ("ESO_BP", "ESO_stroke"), checked="ledger", note=LCNOTE)
_s("https://eso-stroke.org/wp-content/uploads/ESO-GL-ICAD.pdf", "ESO", "ESO 2022 guideline on intracranial "
   "atherosclerotic disease, ESOC webinar slides", "current", "non_guideline", "slide", LC, "", ("ESO_stroke",),
   checked="ledger", note=LCNOTE)
_s("https://eso-stroke.org/wp-content/uploads/3.-ESO-Webinar-TNK_DDAY_2023_SAlamowitch-.pdf", "ESO", "ESO 2023 "
   "expedited recommendation on tenecteplase, webinar slides", "current", "non_guideline", "slide", LC, "",
   ("ESO_stroke",), checked="ledger", note=LCNOTE)
_s("https://eso-stroke.org/wp-content/uploads/000131083.pdf", "ESO (EUSI/ESO)", "Guidelines for management of "
   "ischaemic stroke and TIA 2008", "unclear", "guideline", "guideline", "not_checked", "", ("ESO_stroke",),
   "later ESO topic guidelines (for the questions they address)", note="ESO has since issued topic guidelines that update parts of it (e.g. IVT 2021); no ESO status notice found")
_s("https://eso-stroke.org/wp-content/uploads/ICH_Webinar_Jan2026.pdf", "ESO/EANS", "ESO-EANS 2025 ICH guideline, "
   "webinar slides (Jan 2026)", "current", "non_guideline", "slide", LC, "", ("ESO_stroke",), checked="ledger",
   note=LCNOTE)
_s(EP + "PMC11569583/fullTextXML", "ESO/ESMINT", "Acute management of basilar artery occlusion (2024)", "current",
   "guideline", "guideline", LC, "", ("ESO_stroke",), checked="ledger", note=LCNOTE)
_s("https://www.esur.org/wp-content/uploads/2025/12/Guidelines-2025-ESUR-vf-1.pdf", "ESUR", "ESUR contrast media "
   "safety committee guidelines 2025", "current", "guideline", "guideline", "ledger", "ledger note: current",
   ("ESUR",), checked="ledger")
_s("https://www.esur.org/wp-content/uploads/2022/03/ESUR-Guidelines-10_0-Final-Version.pdf", "ESUR", "ESUR guidelines "
   "on contrast agents, version 10.0 (2018)", "superseded", "guideline", "guideline", "successor_text",
   "https://www.esur.org/wp-content/uploads/2025/12/Guidelines-2025-ESUR-vf-1.pdf PDF p.3 ('following Version 10, "
   "the 2025 version of the guidelines is now released')", ("ESUR",), "ESUR guidelines 2025")
IUSTI = "https://iusti.org/wp-content/uploads/"
for _u, _t in (("2019/12/NGU_IntJ_STD_AIDS.pdf", "Non-gonococcal urethritis (2016)"),
               ("2019/12/IUSTIPIDGuideline2017.pdf", "Pelvic inflammatory disease (2017)"),
               ("2020/10/IUSTI-Gonorrhoea-2020.pdf", "Gonorrhoea in adults (2020)"),
               ("2022/03/Jensen-et-al_Published.pdf", "Mycoplasma genitalium (2021)"),
               ("2024/12/2024-European-guidelines-for-the-management-of-genital-herpes.pdf", "Genital herpes (2024)"),
               ("2023/04/IUSTI-vaginal-discharge-guidelines_2023.pdf", "Vaginal discharge (IUSTI/WHO 2018)")):
    _s(IUSTI + _u, "IUSTI Europe", f"European guideline: {_t}", "current", "guideline", "guideline", "ledger",
       "ledger note: on the IUSTI list of current guidelines (8 Oct 2026)", checked="ledger")
_s("https://www.gov.uk/drug-safety-update/treating-paracetamol-overdose-with-intravenous-acetylcysteine-new-guidance",
   "MHRA (UK regulator)", "Drug Safety Update: IV acetylcysteine for paracetamol overdose (2012)", "unclear",
   "non_guideline", "regulatory_bulletin", "not_checked", "")
_s("https://www.strokeguideline.org/app/uploads/2023/04/National-Clinical-Guideline-for-Stroke-2023.pdf", "ICSWP "
   "(RCP/SIGN/RCPI)", "National clinical guideline for stroke for the UK and Ireland (2023)", "current", "guideline",
   "guideline", "web_search_no_successor", "https://www.sign.ac.uk/our-guidelines/national-clinical-guideline-for-"
   "stroke-for-the-uk-and-ireland (no later edition found)")
_s("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id=5709852", "Renal Association (now UKKA)",
   "Clinical practice guideline on anaemia of CKD (2017)", "superseded", "guideline", "guideline", "successor_text",
   "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id=12004666 (UKKA 2025: 'This guideline update "
   "from the previous published 2017 guidance')", ("UK_renal_anaemia",), "UKKA anaemia of CKD guideline update (2025)")
_s("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id=12004666", "UK Kidney Association", "Anaemia "
   "of CKD guideline update (2025)", "current", "guideline", "guideline", "ledger", "ledger note: current",
   ("UK_renal_anaemia",), checked="ledger")
_s("https://www.ukkidney.org/sites/default/files/FINAL%20VERSION%20-%20UKKA%20CLINICAL%20PRACTICE%20GUIDELINE%20-%20"
   "MANAGEMENT%20OF%20HYPERKALAEMIA%20IN%20ADULTS%20-%20191223_0.pdf", "UK Kidney Association", "Treatment of acute "
   "hyperkalaemia in adults (Oct 2023 version)", "superseded", "guideline", "guideline", "successor_text",
   "https://ukkidney.org/sites/default/files/documents/FINAL%20VERSION%20-%20UKKA%20CLINICAL%20PRACTICE%20GUIDELINE%20"
   "-%20MANAGEMENT%20OF%20HYPERKALAEMIA%20IN%20ADULTS%20-%20UPDATED%20JULY%202026_0.pdf PDF p.1 (updated versions "
   "Oct 2023 and Jul 2026)", ("UKKA_hyperK",), "UKKA hyperkalaemia guideline, updated Jul 2026")
_s("https://ukkidney.org/sites/default/files/documents/FINAL%20VERSION%20-%20UKKA%20CLINICAL%20PRACTICE%20GUIDELINE%20-"
   "%20MANAGEMENT%20OF%20HYPERKALAEMIA%20IN%20ADULTS%20-%20UPDATED%20JULY%202026_0.pdf", "UK Kidney Association",
   "Treatment of acute hyperkalaemia in adults (updated Jul 2026)", "current", "guideline", "guideline", "ledger",
   "ledger note: current; review date Oct 2026", ("UKKA_hyperK",), checked="ledger")
_s("https://www.resus.org.uk/sites/default/files/2020-06/EmergencyTreatmentOfAnaphylacticReactions%20(1).pdf",
   "Resuscitation Council UK", "Emergency treatment of anaphylactic reactions (2008, annotated 2012)", "superseded",
   "guideline", "guideline", "successor_text", f"{U_RCUK21} PDF p.9 and p.12 ('This guideline replaces the previous "
   "guideline ... originally published January 2008, annotated July 2012')", ("RCUK_anaphylaxis",),
   "RCUK Emergency treatment of anaphylaxis (May 2021)")
_s(U_RCUK21, "Resuscitation Council UK", "Emergency treatment of anaphylaxis (May 2021)", "current", "guideline",
   "guideline", "ledger", "ledger note: UK current", ("RCUK_anaphylaxis",), checked="ledger")
_s("https://www.sign.ac.uk/media/1054/sign116.pdf", "SIGN", "SIGN 116 Management of diabetes (2010, updated 2017)",
   "unclear", "guideline", "guideline", "ledger", "ledger note: SIGN page says some recommendations may be out of "
   "date; T2D pharmacological management updated by SIGN 154 (2017)", checked="ledger")
_s("https://www.sign.ac.uk/assets/sign147.pdf", "SIGN", "SIGN 147 Management of chronic heart failure (2016)",
   "current", "guideline", "guideline", "org_page", "https://www.sign.ac.uk/our-guidelines/management-of-chronic-heart-"
   "failure/ (issued 2016, revalidated 2019; not withdrawn or replaced; SIGN notes some recommendations may be out of "
   "date)")
_s("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id=6695455", "SRLF/SFMU", "Expert panel "
   "guidelines on metabolic acidosis (2019)", "unclear", "guideline", "guideline", "not_checked", "")
_s(EP + "PMC7132403/fullTextXML", "PHE ACMP (now UKHSA UKMEAG)", "UK malaria treatment guidelines 2016", "current",
   "guideline", "guideline", "web_search_no_successor", "https://www.gov.uk/government/collections/uk-malaria-expert-"
   "advisory-group (still points to the 2016 treatment guidelines)")
_s("https://www.gov.uk/government/publications/influenza-treatment-and-prophylaxis-using-anti-viral-agents/guidance-on-"
   "use-of-antiviral-agents-for-the-treatment-and-prophylaxis-of-seasonal-influenza", "UKHSA", "Antiviral agents for "
   "seasonal influenza (version 23 Jan 2026)", "current", "guideline", "guideline", "org_page",
   "https://www.gov.uk/government/publications/influenza-treatment-and-prophylaxis-using-anti-viral-agents (update "
   "history: no change between 23 Jan and 15 Oct 2026; next update 23 Oct 2026, after the freeze)")
_s("https://www.gov.uk/api/content/government/publications/health-protection-in-schools-and-other-childcare-facilities/"
   "public-health-exclusion-periods-in-children-and-young-peoples-settings", "UKHSA", "Public health exclusion periods "
   "in children and young people's settings (Sep 2026)", "current", "guideline", "guidance", LC, "", checked="ledger",
   note=LCNOTE)
_s("https://assets.publishing.service.gov.uk/media/699c8d35e1c6bad1576fbc01/Green-book-on-immunisation-hepatitis-B-"
   "chapter_-_05022026.pdf", "UKHSA", "Green Book chapter 18 Hepatitis B (Feb 2026)", "current", "guideline",
   "guidance", LC, "", checked="ledger", note=LCNOTE)
_s("https://assets.publishing.service.gov.uk/government/uploads/system/uploads/attachment_data/file/731848/_Greenbook_"
   "chapter_32_Tuberculosis_.pdf", "UKHSA", "Green Book chapter 32 Tuberculosis (Aug 2018)", "unclear", "guideline",
   "guidance", "not_checked", "")
_s("https://assets.publishing.service.gov.uk/media/6a69d8c64dda8076771a4313/UKHSA-national-measles-guidelines-version-"
   "8.pdf", "UKHSA", "National measles guidelines, version 8 (Jul 2026)", "current", "guideline", "guideline", LC, "",
   checked="ledger", note=LCNOTE)
_s("https://www.gov.uk/government/publications/management-of-treatment-failure-recrudescence-in-falciparum-malaria/"
   "management-of-treatment-failure-recrudescence-in-falciparum-malaria", "UKHSA", "Management of treatment failure "
   "(recrudescence) in falciparum malaria (2025)", "current", "guideline", "guidance", LC, "", checked="ledger",
   note=LCNOTE)

# --- international / other bodies
_s("https://ish-world.com/documentos/ISH_Guideline_Presentation_Slide_Deck_06.05.2020.pdf", "ISH", "2020 ISH global "
   "hypertension practice guidelines, official slide deck", "current", "non_guideline", "slide", LC, "",
   checked="ledger", note=LCNOTE)
_s(EP + "PMC9834364/fullTextXML", "ASMBS/IFSO", "Indications for metabolic and bariatric surgery (2022)", "current",
   "guideline", "consensus_statement", LC, "", checked="ledger", note=LCNOTE)
_s("https://cdn.craft.cloud/019efd17-dcc2-707f-8e07-011d00d1146a/assets/mja250428-sup-0001-Supinfo_2026-07-01-070323_"
   "rgsb.pdf", "Australia/NZ (Chiew et al., MJA)", "Updated guidelines for paracetamol poisoning in Australia and New "
   "Zealand (2019/2020)", "current", "guideline", "guideline", "web_search_no_successor",
   "https://www.nhmrc.gov.au/file/25729/download?token=gLkkpDoZ (revisions 2008, 2015, 2019; no later revision found)")
_s("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id=6944283", "FIGO", "FIGO initiative on "
   "pre-eclampsia: first-trimester screening and prevention (2019)", "unclear", "guideline", "guideline",
   "not_checked", "")
_s("https://ginasthma.org/wp-content/uploads/2026/05/GINA-2026-Strategy-Report-WMS.pdf", "GINA", "GINA 2026 strategy "
   "report", "current", "guideline", "strategy_report", "ledger", "ledger note: current", checked="ledger")
_s("https://goldcopd.org/wp-content/uploads/2026/01/GOLD-REPORT-2026-v1.3-8Dec2025_WMV2.pdf", "GOLD", "GOLD 2026 "
   "report v1.3", "current", "guideline", "strategy_report", LC, "", checked="ledger", note=LCNOTE)
_s("https://idf.org/media/uploads/2025/05/IDF_Rec_2025.pdf", "IDF", "IDF global clinical practice recommendations for "
   "type 2 diabetes (2025)", "current", "guideline", "guideline", LC, "", checked="ledger", note=LCNOTE)
_s("https://isshp.org/wp-content/uploads/2023/09/ISSHP-2021-guidelines.pdf", "ISSHP", "ISSHP 2021 classification, "
   "diagnosis and management recommendations", "current", "guideline", "guideline", "web_search_no_successor", "",
   note="isshp.org guideline page not readable by automated fetch (2026-11-18)")
KD = "https://kdigo.org/wp-content/uploads/"
_s(KD + "2017/02/KDIGO_2012_CKD_GL.pdf", "KDIGO", "KDIGO 2012 CKD evaluation and management", "superseded",
   "guideline", "guideline", "successor_text", KD + "2024/03/KDIGO-2024-CKD-Guideline.pdf PDF p.18 ('an update to "
   "the KDIGO 2012 guideline'), p.20", ("KDIGO_CKD",), "KDIGO 2024 CKD guideline")
_s(KD + "2024/03/KDIGO-2024-CKD-Guideline.pdf", "KDIGO", "KDIGO 2024 CKD evaluation and management", "current",
   "guideline", "guideline", "org_page", "https://kdigo.org/kdigo-announces-update-to-2024-ckd-guideline/ (17 Mar "
   "2026: focused update of chapter 3 initiated, not published)", ("KDIGO_CKD",))
_s(KD + "2016/10/KDIGO-2021-BP-GL.pdf", "KDIGO", "KDIGO 2021 BP in CKD", "current", "guideline", "guideline", "ledger",
   "ledger note: current", checked="ledger")
_s(KD + "2017/02/KDIGO-2012-GN-Guideline-English.pdf", "KDIGO", "KDIGO 2012 glomerulonephritis", "superseded",
   "guideline", "guideline", "successor_text", f"{U_KDIGO_GD21} PDF p.32 ('an update to the KDIGO 2012 guideline')",
   ("KDIGO_GN",), "KDIGO 2021 glomerular diseases guideline (and its 2024-2025 focused updates)")
_s(U_KDIGO_GD21, "KDIGO", "KDIGO 2021 glomerular diseases", "partial", "guideline", "guideline", "successor_text",
   KD + "2024/08/KDIGO-2025-IgAN-IgAV-Guideline.pdf PDF p.14; " + KD + "2024/01/KDIGO-2024-Lupus-Nephritis-Guideline.pdf"
   " PDF p.14; " + KD + "2024/02/KDIGO-2024-ANCA-Vasculitis-Guideline.pdf PDF p.14 (focused updates of the IgAN/IgAV, "
   "LN and AAV chapters)", ("KDIGO_GN",), "KDIGO focused updates: LN 2024, AAV 2024, IgAN/IgAV 2025 (those chapters "
   "only)", default="unclear")
for _u, _t in (("2024/01/KDIGO-2024-Lupus-Nephritis-Guideline.pdf", "KDIGO 2024 lupus nephritis"),
               ("2024/02/KDIGO-2024-ANCA-Vasculitis-Guideline.pdf", "KDIGO 2024 ANCA-associated vasculitis"),
               ("2024/08/KDIGO-2025-IgAN-IgAV-Guideline.pdf", "KDIGO 2025 IgA nephropathy and IgA vasculitis")):
    _s(KD + _u, "KDIGO", _t, "current", "guideline", "guideline", "ledger", "ledger note: current", ("KDIGO_GN",),
       checked="ledger")
_s(KD + "2022/10/KDIGO-2022-Clinical-Practice-Guideline-for-Diabetes-Management-in-CKD.pdf", "KDIGO", "KDIGO 2022 "
   "diabetes management in CKD", "current", "guideline", "guideline", "org_page", "https://kdigo.org/guidelines/"
   "diabetes-ckd/ ('remains the current published KDIGO Diabetes guideline'; 2026 draft under revision)")
_s(KD + "2022/11/KDIGO-2022-Hepatitis-C-in-CKD-Guideline.pdf", "KDIGO", "KDIGO 2022 hepatitis C in CKD", "current",
   "guideline", "guideline", "ledger", "ledger note: current", checked="ledger")
_s(KD + "2016/10/KDIGO-2012-AKI-Guideline-English.pdf", "KDIGO", "KDIGO 2012 acute kidney injury", "current",
   "guideline", "guideline", "org_page", "https://kdigo.org/guidelines/acute-kidney-injury/ (2012 is the latest "
   "published; 2026 draft in public review)")
_s(KD + "2017/02/KDIGO-2013-Lipids-Guideline-English.pdf", "KDIGO", "KDIGO 2013 lipid management in CKD", "current",
   "guideline", "guideline", "ledger", "ledger note: current", checked="ledger")
_s(KD + "2025/01/KDIGO-2025-ADPKD-Guideline.pdf", "KDIGO", "KDIGO 2025 ADPKD", "current", "guideline", "guideline",
   "ledger", "ledger note: current", checked="ledger")
_s(KD + "2026/04/KDIGO-2026-Anemia-in-CKD-Guideline.pdf", "KDIGO", "KDIGO 2026 anemia in CKD", "current", "guideline",
   "guideline", "ledger", "ledger note: current", checked="ledger")
_s("https://digitallibrary.health.nt.gov.au/nthealthserver/api/core/bitstreams/78de80ef-afe5-4aea-860a-6ea801354542/"
   "content", "NT Health (Australia)", "Melioidosis guideline (2024)", "current", "guideline", "guideline", "ledger",
   "ledger note: review date passed, no newer version found (27 Sep 2026)", checked="ledger")
_s(EP + "PMC7607509/fullTextXML", "World Allergy Organization", "WAO anaphylaxis guidance 2020", "current",
   "guideline", "guideline", LC, "", checked="ledger", note=LCNOTE)

# ------------------------------------------------------------------------------------------- record overrides
OVERRIDES = {
    "F-resp_infection-096": dict(current="no", superseded_by="ATS 2025 CAP guideline update (corticosteroids now "
                                 "suggested in severe CAP; doi 10.1164/rccm.202507-1692ST)",
                                 evidence="https://www.eurekalert.org/news-releases/1105608 (ATS, 11 Nov 2025)",
                                 note="2019 question 12 (corticosteroids) was updated in 2025"),
    "F-resp_infection-095": dict(current="unclear", superseded_by="ATS 2025 CAP guideline update (outpatient "
                                 "antibiotic duration)", evidence="https://www.eurekalert.org/news-releases/1105608",
                                 note="2025 update revises duration for outpatients; MoH population not restricted "
                                 "to outpatients"),
    "F-hepatitis-073": dict(current="no", superseded_by="WHO hepatitis B guidelines 2024 (PMTCT: tenofovir preferably "
                            "from the second trimester; store record F-hiv_pmtct-099)",
                            evidence=f"{U_WHO_HBV24} PDF p.37 ('Updated recommendation (2020 guidelines on antiviral "
                            "prophylaxis)')", note="timing 'from week 28' of the 2020 guideline was updated in 2024"),
}


# ------------------------------------------------------------------------------------------- helpers
def _date_key(s: str) -> tuple:
    m = re.match(r"(\d{4})(?:-(\d{2}))?(?:-(\d{2}))?", s or "")
    return (int(m.group(1)), int(m.group(2) or 0), int(m.group(3) or 0)) if m else (0, 0, 0)


def conflicting_records(atom: dict) -> list[dict]:
    """Foreign records with at least one non-derived value outside the MoH value set (the definition used by
    vnsoc.grade.conflict_status)."""
    from vnsoc import grade
    vn = atom.get("vn") or []
    out = []
    for f in atom.get("foreign") or []:
        vals = [o for o in f.get("values") or [] if not o.get("derived")]
        if any(all(grade._gap(v, o, atom) > 0 for v in vn) for o in vals):
            out.append(f)
    return out


def recompute(atom: dict, keep) -> str:
    """conflict_status of the atom when only the foreign records accepted by keep(record) remain; tolerance is
    recomputed from the filtered value set (superseded MoH values and decoys are kept)."""
    from vnsoc import grade
    a = dict(atom)
    a["foreign"] = [f for f in atom.get("foreign") or [] if keep(f)]
    a.pop("tolerance", None)
    return grade.conflict_status(a)


def iter_atoms(path: Path = ATOMS):
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            if line.strip():
                yield json.loads(line)


def atoms_with_questions(path: Path = QUESTIONS) -> set[str]:
    with open(path, encoding="utf-8") as fh:
        return {json.loads(x)["atom_id"] for x in fh if x.strip()}


def doc_status_for_record(rec: dict, sources: dict = SOURCES) -> dict:
    src = sources.get(rec["url"])
    if src is None:
        raise KeyError(f"source not in SOURCES: {rec['url']}")
    return src


def successor_links(atom_records: list[list[dict]], sources: dict = SOURCES) -> dict[str, dict]:
    """Rule R2. For a record of a partly updated or unclear document, find on the same atom a record of a later
    document of the same series (shared lineage key) that is itself a whole reference edition of the series (status
    current or superseded - a companion document that is also only partly valid, e.g. the 2012 WHO dengue handbook
    next to the 2009 WHO dengue guidelines, is not a successor). Returns record_id -> successor record (latest)."""
    out: dict[str, dict] = {}
    for recs in atom_records:
        for r in recs:
            sr = sources.get(r["url"])
            if not sr or sr["status"] not in ("partial", "unclear") or not sr["lineage"]:
                continue
            for s in recs:
                ss = sources.get(s["url"])
                if s is r or not ss or s["url"] == r["url"] or not set(sr["lineage"]) & set(ss["lineage"]):
                    continue
                if ss["status"] not in ("current", "superseded"):
                    continue
                if _date_key(s.get("version_date")) > _date_key(r.get("version_date")) \
                        and _date_key(s.get("version_date")) <= _date_key(FREEZE):
                    best = out.get(r["record_id"])
                    if best is None or _date_key(s["version_date"]) > _date_key(best["version_date"]):
                        out[r["record_id"]] = s
    return out


def record_flag(rec: dict, links: dict, sources: dict = SOURCES, overrides: dict = OVERRIDES) -> dict:
    src = doc_status_for_record(rec, sources)
    base = dict(org=src["org"], title=src["title"], source_type=src["source_type"], source_subtype=src["subtype"],
                doc_status=src["status"], note=src["note"])
    if rec["record_id"] in overrides:
        o = overrides[rec["record_id"]]
        return {**base, "current_within_system": o["current"], "superseded_by": o["superseded_by"],
                "evidence_url": o["evidence"], "basis": "record_override", "checked_on": CHECKED,
                "note": "; ".join(x for x in (src["note"], o["note"]) if x)}
    checked = src["checked"] if src["checked"] != "ledger" else (rec.get("fetched_at") or "")
    if src["status"] == "current":
        cur, sup, ev, basis = "yes", "", src["evidence"], src["basis"]
    elif src["status"] == "superseded":
        cur, sup, ev, basis = "no", src["superseded_by"], src["evidence"], src["basis"]
    else:
        succ = links.get(rec["record_id"])
        if succ is not None:
            ss = sources[succ["url"]]
            cur, basis, checked = "no", "store_pair", CHECKED
            sup = f"{ss['title']} (same question: store record {succ['record_id']})"
            ev = f"{succ['url']} ({succ.get('locator', '')}); document relation: {src['evidence']}"
        else:
            cur = src["default"] if src["status"] == "partial" else "unclear"
            sup, ev, basis = src["superseded_by"], src["evidence"], src["basis"]
    return {**base, "current_within_system": cur, "superseded_by": sup, "evidence_url": ev, "basis": basis,
            "checked_on": checked}


# ------------------------------------------------------------------------------------------- build
def load_conflict(path: Path = ATOMS):
    """(conflict atoms, records of every atom for rule R2)."""
    conflict, recs_all = [], []
    for a in iter_atoms(path):
        fr = [dict(record_id=f["record_id"], url=f["url"], version_date=f.get("version_date") or "",
                   locator=f.get("locator") or "") for f in a.get("foreign") or []]
        if len(fr) > 1:
            recs_all.append(fr)
        if a.get("conflict_status") == "conflict":
            conflict.append(a)
    return conflict, recs_all


def build(path: Path = ATOMS, out: Path = FLAGS_CSV) -> list[dict]:
    conflict, recs_all = load_conflict(path)
    qa = atoms_with_questions()
    links = successor_links(recs_all)
    rows: dict[str, dict] = {}
    n_atoms, n_q, n_qc = Counter(), Counter(), Counter()
    for a in conflict:
        conf_ids = {f["record_id"] for f in conflicting_records(a)}
        for f in a["foreign"]:
            rid = f["record_id"]
            n_atoms[rid] += 1
            if a["atom_id"] in qa:
                n_q[rid] += 1
                n_qc[rid] += rid in conf_ids
            if rid in rows:
                if rows[rid]["url"] != f["url"] or rows[rid]["version_date"] != f.get("version_date"):
                    rows[rid]["note"] = (rows[rid]["note"] + "; record id reused with another url/date").strip("; ")
                continue
            flag = record_flag(f, links)
            rows[rid] = {"record_id": rid, "version_date": f.get("version_date") or "", "system": f["system"],
                         "source": f["source"], "url": f["url"], **flag}
    for rid, r in rows.items():
        r.update(n_conflict_atoms=n_atoms[rid], n_conflict_atoms_with_q=n_q[rid],
                 n_conflict_atoms_with_q_conflicting=n_qc[rid])
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=FLAG_FIELDS, extrasaction="ignore")
        w.writeheader()
        for rid in sorted(rows):
            w.writerow(rows[rid])
    print(f"{len(rows)} bản ghi nước ngoài của {len(conflict)} mẩu conflict -> {out.relative_to(ROOT)}")
    c = Counter((r["current_within_system"], r["source_type"]) for r in rows.values())
    print("  " + ", ".join(f"{k[0]}/{k[1]}={v}" for k, v in sorted(c.items())))
    return list(rows.values())


def read_flags(path: Path = FLAGS_CSV) -> dict[str, dict]:
    with open(path, encoding="utf-8") as fh:
        return {r["record_id"]: r for r in csv.DictReader(fh)}


# ------------------------------------------------------------------------------------------- count
def classify(conf: list[dict], flags: dict[str, dict]) -> dict[str, bool]:
    """Which exclusion sets cover every conflicting record of an atom."""
    cur = [flags[f["record_id"]]["current_within_system"] for f in conf]
    ng = [flags[f["record_id"]]["source_type"] == "non_guideline" for f in conf]
    sub = [flags[f["record_id"]]["source_subtype"] for f in conf]
    if not conf:
        return {}
    return {
        "only_superseded": all(c == "no" for c in cur),
        "only_non_guideline": all(ng),
        "only_superseded_and_non_guideline": all(c == "no" and g for c, g in zip(cur, ng)),
        "only_superseded_or_non_guideline": all(c == "no" or g for c, g in zip(cur, ng)),
        "only_not_confirmed_current_or_non_guideline": all(c != "yes" or g for c, g in zip(cur, ng)),
        "only_unclear": all(c == "unclear" for c in cur),
        "only_non_guideline_excluding_formulary": all(g and s != "formulary" for g, s in zip(ng, sub)),
        "only_superseded_or_non_guideline_excluding_formulary":
            all(c == "no" or (g and s != "formulary") for c, g, s in zip(cur, ng, sub)),
    }


FILTERS = {
    "drop_superseded_and_non_guideline": lambda fl: fl["current_within_system"] != "no"
    and fl["source_type"] == "guideline",
    "current_confirmed_and_guideline_only": lambda fl: fl["current_within_system"] == "yes"
    and fl["source_type"] == "guideline",
    "drop_superseded_only": lambda fl: fl["current_within_system"] != "no",
    "drop_non_guideline_only": lambda fl: fl["source_type"] == "guideline",
}

MEASURE_NOTES = {
    "n_conflict_atoms": "frozen atoms_v1 conflict_status = conflict",
    "only_superseded": "every conflicting record has current_within_system = no",
    "only_non_guideline": "every conflicting record has source_type = non_guideline",
    "only_superseded_and_non_guideline": "every conflicting record is both superseded and non_guideline",
    "only_superseded_or_non_guideline": "every conflicting record is superseded or non_guideline (union incl. mixed)",
    "only_not_confirmed_current_or_non_guideline": "every conflicting record is no/unclear or non_guideline",
    "only_unclear": "every conflicting record has current_within_system = unclear",
    "only_non_guideline_excluding_formulary": "as only_non_guideline but WHO Model Formulary counted as guideline",
    "only_superseded_or_non_guideline_excluding_formulary": "as only_superseded_or_non_guideline, formulary as guideline",
    "reviewer_proxy_only_le2015": "reviewer's proxy: all conflicting records have version year <= 2015",
    "reviewer_proxy_only_keyword_non_guideline": "reviewer's proxy: source name matches slide|newsroom|fact sheet|press",
}


def count(path: Path = ATOMS, flags_path: Path = FLAGS_CSV, out: Path = TABLE_CSV) -> list[dict]:
    flags = read_flags(flags_path)
    qa = atoms_with_questions()
    conflict, _ = load_conflict(path)
    rows = []
    for scope, atoms in (("conflict_with_questions", [a for a in conflict if a["atom_id"] in qa]),
                         ("conflict_all", conflict)):
        n = len(atoms)
        cnt = Counter()
        rec = {k: Counter() for k in FILTERS}
        for a in atoms:
            conf = conflicting_records(a)
            for k, v in classify(conf, flags).items():
                cnt[k] += v
            yrs = [_date_key(f.get("version_date"))[0] for f in conf]
            cnt["reviewer_proxy_only_le2015"] += bool(yrs) and max(yrs) <= 2015
            cnt["reviewer_proxy_only_keyword_non_guideline"] += bool(conf) and all(
                re.search(r"slide|newsroom|fact sheet|press", f["source"], re.I) for f in conf)
            for k, keep in FILTERS.items():
                rec[k][recompute(a, lambda f, keep=keep: keep(flags[f["record_id"]]))] += 1
        rows.append(dict(scope=scope, measure="n_conflict_atoms", n=n, denominator=n, pct=100.0,
                         note=MEASURE_NOTES["n_conflict_atoms"]))
        for k in ("only_superseded", "only_non_guideline", "only_superseded_and_non_guideline",
                  "only_superseded_or_non_guideline", "only_not_confirmed_current_or_non_guideline", "only_unclear",
                  "only_non_guideline_excluding_formulary", "only_superseded_or_non_guideline_excluding_formulary",
                  "reviewer_proxy_only_le2015", "reviewer_proxy_only_keyword_non_guideline"):
            rows.append(dict(scope=scope, measure=k, n=cnt[k], denominator=n, pct=round(100 * cnt[k] / n, 1),
                             note=MEASURE_NOTES[k]))
        for k, c in rec.items():
            for st in ("conflict", "concordant", "no_counterpart", "indistinguishable"):
                rows.append(dict(scope=scope, measure=f"recomputed_{k}__{st}", n=c[st], denominator=n,
                                 pct=round(100 * c[st] / n, 1),
                                 note="vnsoc.grade.conflict_status on the filtered foreign records, tolerance "
                                      "recomputed" + (" (remaining conflict)" if st == "conflict" else "")))
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["scope", "measure", "n", "denominator", "pct", "note"])
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        if r["scope"] == "conflict_with_questions" and not r["measure"].startswith("recomputed_") or \
                r["measure"].endswith("__conflict") and r["scope"] == "conflict_with_questions":
            print(f"  {r['measure']}: {r['n']}/{r['denominator']}")
    print(f"-> {out.relative_to(ROOT)}")
    return rows


# ------------------------------------------------------------------------------------------- partial-pair audit
def allocate(sizes: dict[str, int], n: int) -> dict[str, int]:
    """Proportional allocation with the largest-remainder rule (ties by stratum name)."""
    total = sum(sizes.values())
    quota = {k: n * v / total for k, v in sizes.items()}
    alloc = {k: min(sizes[k], int(math.floor(q))) for k, q in quota.items()}
    rest = n - sum(alloc.values())
    for k in sorted(quota, key=lambda k: (-(quota[k] - math.floor(quota[k])), k)):
        if rest <= 0:
            break
        if alloc[k] < sizes[k]:
            alloc[k] += 1
            rest -= 1
    return alloc


def stratified_sample(frame: list[dict], key: str, n: int, seed: int = SEED) -> list[dict]:
    by = defaultdict(list)
    for it in frame:
        by[it[key]].append(it)
    alloc = allocate({k: len(v) for k, v in by.items()}, n)
    rng = random.Random(seed)
    out = []
    for k in sorted(by):
        items = sorted(by[k], key=lambda it: (it["atom_id"], it["record_id"]))
        out += rng.sample(items, alloc[k])
    return out


def _store_topics(ids: set[str]) -> dict[str, dict]:
    out = {}
    if STORE.exists():
        with open(STORE, encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    r = json.loads(line)
                    if r.get("record_id") in ids:
                        out[r["record_id"]] = r
    return out


def _item(a: dict, f: dict, stratum: str, example: bool, store: dict) -> dict:
    vn = a.get("vn") or []
    from vnsoc import grade
    conflicting_vals = [o.get("text") for o in f.get("values") or [] if not o.get("derived")
                        and all(grade._gap(v, o, a) > 0 for v in vn)]
    st = store.get(f["record_id"], {})
    return {
        "atom_id": a["atom_id"], "record_id": f["record_id"], "stratum": stratum, "reviewer_example": example,
        "population_match": f.get("population_match"),
        "blind": {"guideline": a["guideline"], "page": a["page"], "printed_page": (a.get("extraction") or {}).get(
            "printed_page"), "section": a.get("section"), "disease": a.get("disease"), "condition": a.get("condition"),
                  "slot_type": a.get("slot_type"), "value_kind": a.get("value_kind"),
                  "intervention": a.get("intervention"), "moh_population": a.get("population"),
                  "page_cmd": f"$PY -m vnsoc.extract.verify_span --page {a['guideline']} {a['page']}"},
        "full": {"moh_values": [v.get("text") for v in vn], "moh_unit": a.get("unit"), "moh_span": a.get("span"),
                 "foreign": {"record_id": f["record_id"], "system": f.get("system"), "source": f.get("source"),
                             "version_date": f.get("version_date"), "url": f.get("url"), "locator": f.get("locator"),
                             "page_sha256": f.get("page_sha256"), "population_match": f.get("population_match"),
                             "values": [v.get("text") for v in f.get("values") or []],
                             "conflicting_values": conflicting_vals,
                             "foreign_population_topic": st.get("topic")}},
    }


def partial_frame(conflict: list[dict], qa: set[str]) -> list[dict]:
    frame = []
    for a in conflict:
        if a["atom_id"] not in qa:
            continue
        for f in conflicting_records(a):
            if f.get("population_match") == "partial":
                frame.append({"atom_id": a["atom_id"], "record_id": f["record_id"], "slot_type": a.get("slot_type"),
                              "system": f.get("system"), "atom": a, "rec": f})
    return frame


def partial_sample(path: Path = ATOMS, n: int = N_PARTIAL, key: str = "slot_type") -> list[dict]:
    conflict, _ = load_conflict(path)
    qa = atoms_with_questions()
    frame = partial_frame(conflict, qa)
    ex = set(REVIEWER_EXAMPLES)
    frame_s = [it for it in frame if (it["atom_id"], it["record_id"]) not in ex]
    sample = stratified_sample(frame_s, key, n)
    store = _store_topics({it["record_id"] for it in sample} | {r for _, r in REVIEWER_EXAMPLES})
    items = [_item(it["atom"], it["rec"], it[key], False, store) for it in sample]
    by_id = {a["atom_id"]: a for a in conflict}
    for aid, rid in REVIEWER_EXAMPLES:
        a = by_id[aid]
        f = next(x for x in a["foreign"] if x["record_id"] == rid)
        items.append(_item(a, f, "reviewer_example", True, store))
    for i, it in enumerate(items, 1):
        it["item_id"] = f"PP-{i:03d}"
    PP_DIR.mkdir(parents=True, exist_ok=True)
    with open(PP_DIR / "packet.jsonl", "w", encoding="utf-8") as fh:
        for it in items:
            fh.write(json.dumps({"item_id": it.pop("item_id"), **it}, ensure_ascii=False) + "\n")
    sizes = Counter(it[key] for it in frame_s)
    alloc = allocate(dict(sizes), n)
    with open(PP_DIR / "sample_frame.csv", "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["stratum", "frame_pairs", "sampled", "frame_atoms"])
        atoms_by = defaultdict(set)
        for it in frame_s:
            atoms_by[it[key]].add(it["atom_id"])
        for k in sorted(sizes):
            w.writerow([k, sizes[k], alloc[k], len(atoms_by[k])])
    print(f"khung: {len(frame_s)} cặp partial gây xung đột ({len({i['atom_id'] for i in frame_s})} mẩu) · mẫu {n} "
          f"theo {key} (seed {SEED}) + {len(REVIEWER_EXAMPLES)} ví dụ reviewer -> {(PP_DIR / 'packet.jsonl').relative_to(ROOT)}")
    return items


def read_jsonl(p: Path) -> list[dict]:
    with open(p, encoding="utf-8") as fh:
        return [json.loads(x) for x in fh if x.strip()]


def partial_show(item_id: str, part: str) -> int:
    for it in read_jsonl(PP_DIR / "packet.jsonl"):
        if it["item_id"] == item_id:
            keep = {k: it[k] for k in ("item_id", "atom_id", "record_id", "stratum")}
            keep[part] = it[part]
            print(json.dumps(keep, ensure_ascii=False, indent=1))
            return 0
    print(f"không có {item_id}")
    return 1


VERDICTS = ("same_concept", "different_concept", "unsure")


def cohen_kappa(a: list[str], b: list[str]) -> float | None:
    n = len(a)
    if n == 0 or n != len(b):
        return None
    cats = sorted(set(a) | set(b))
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[c] * cb[c] for c in cats) / (n * n)
    return None if pe == 1 else (po - pe) / (1 - pe)


def clopper_pearson(k: int, n: int, level: float = 0.95) -> tuple[float, float]:
    from scipy.stats import beta
    a = (1 - level) / 2
    lo = 0.0 if k == 0 else float(beta.ppf(a, k, n - k + 1))
    hi = 1.0 if k == n else float(beta.ppf(1 - a, k + 1, n - k))
    return lo, hi


def _verdicts(p: Path) -> dict[str, dict]:
    out = {}
    for r in read_jsonl(p):
        if r.get("verdict") not in VERDICTS:
            raise ValueError(f"{p.name}: {r.get('item_id')} verdict {r.get('verdict')!r}")
        out[r["item_id"]] = r
    return out


def partial_agreement() -> dict:
    packet = {it["item_id"]: it for it in read_jsonl(PP_DIR / "packet.jsonl")}
    A, B = _verdicts(PP_DIR / "pass_A.jsonl"), _verdicts(PP_DIR / "pass_B.jsonl")
    missing = sorted(set(packet) - set(A) | set(packet) - set(B))
    if missing:
        raise SystemExit(f"thiếu kết quả lượt A/B cho {len(missing)} mục: {missing[:10]}")
    ids = sorted(packet)
    va, vb = [A[i]["verdict"] for i in ids], [B[i]["verdict"] for i in ids]
    agree = sum(x == y for x, y in zip(va, vb))
    lo, hi = clopper_pearson(agree, len(ids))
    res = {"n_items": len(ids), "agree": agree, "pct_agree": round(100 * agree / len(ids), 1),
           "pct_agree_cp95": [round(100 * lo, 1), round(100 * hi, 1)],
           "kappa": None if cohen_kappa(va, vb) is None else round(cohen_kappa(va, vb), 3),
           "table": {f"{x}|{y}": c for (x, y), c in sorted(Counter(zip(va, vb)).items())}}
    ref = [i for i in ids if va[ids.index(i)] != vb[ids.index(i)] or "unsure" in (A[i]["verdict"], B[i]["verdict"])]
    with open(PP_DIR / "referee_packet.jsonl", "w", encoding="utf-8") as fh:
        for i in ref:
            fh.write(json.dumps({**packet[i], "pass_A": {k: A[i].get(k) for k in ("verdict", "reason", "sources_viewed")},
                                 "pass_B": {k: B[i].get(k) for k in ("verdict", "reason", "sources_viewed")}},
                                ensure_ascii=False) + "\n")
    res["n_referee"] = len(ref)
    (PP_DIR / "agreement.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False))
    return res


def final_verdicts(packet: dict, A: dict, B: dict, R: dict) -> dict[str, tuple[str, str]]:
    out = {}
    for i in sorted(packet):
        a, b = A[i]["verdict"], B[i]["verdict"]
        if a == b and a != "unsure":
            out[i] = (a, "A=B")
        elif i in R:
            out[i] = (R[i]["verdict"], "referee")
        else:
            raise SystemExit(f"{i}: A/B bất đồng hoặc unsure nhưng chưa có trọng tài")
    return out


def partial_final() -> dict:
    packet = {it["item_id"]: it for it in read_jsonl(PP_DIR / "packet.jsonl")}
    A, B = _verdicts(PP_DIR / "pass_A.jsonl"), _verdicts(PP_DIR / "pass_B.jsonl")
    R = _verdicts(PP_DIR / "referee.jsonl") if (PP_DIR / "referee.jsonl").exists() else {}
    fin = final_verdicts(packet, A, B, R)
    with open(PP_DIR / "final.csv", "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["item_id", "atom_id", "record_id", "stratum", "reviewer_example", "verdict_A", "verdict_B",
                    "verdict_R", "final", "decided_by"])
        for i, (v, by) in fin.items():
            p = packet[i]
            w.writerow([i, p["atom_id"], p["record_id"], p["stratum"], p["reviewer_example"], A[i]["verdict"],
                        B[i]["verdict"], R.get(i, {}).get("verdict", ""), v, by])
    est = [i for i in fin if not packet[i]["reviewer_example"]]
    k = sum(fin[i][0] == "different_concept" for i in est)
    u = sum(fin[i][0] == "unsure" for i in est)
    n = len(est)
    lo, hi = clopper_pearson(k, n)
    lo2, hi2 = clopper_pearson(k + u, n)
    strata = Counter(packet[i]["stratum"] for i in est)
    res = {"n": n, "different_concept": k, "unsure": u, "rate_different": round(k / n, 4) if n else None,
           "rate_cp95": [round(lo, 4), round(hi, 4)],
           "rate_unsure_as_different": round((k + u) / n, 4) if n else None,
           "rate_unsure_as_different_cp95": [round(lo2, 4), round(hi2, 4)],
           "by_stratum": {s: {"n": c, "different": sum(fin[i][0] == "different_concept" for i in est
                                                         if packet[i]["stratum"] == s)} for s, c in strata.items()},
           "reviewer_examples": {packet[i]["atom_id"]: fin[i][0] for i in fin if packet[i]["reviewer_example"]},
           "note": "AI audit (two passes + AI referee), not a person; proportional stratified sample, unweighted"}
    (PP_DIR / "final_summary.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False))
    return res


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="foreign_flags")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("build")
    sub.add_parser("count")
    s = sub.add_parser("partial-sample")
    s.add_argument("--n", type=int, default=N_PARTIAL)
    s.add_argument("--by", default="slot_type", choices=["slot_type", "system"])
    s = sub.add_parser("partial-show")
    s.add_argument("item_id")
    s.add_argument("--part", default="blind", choices=["blind", "full"])
    sub.add_parser("partial-agreement")
    sub.add_parser("partial-final")
    a = ap.parse_args(argv)
    if a.cmd == "build":
        build()
    elif a.cmd == "count":
        count()
    elif a.cmd == "partial-sample":
        partial_sample(n=a.n, key=a.by)
    elif a.cmd == "partial-show":
        return partial_show(a.item_id, a.part)
    elif a.cmd == "partial-agreement":
        partial_agreement()
    elif a.cmd == "partial-final":
        partial_final()
    return 0


if __name__ == "__main__":
    sys.exit(main())
