# Audit of the superseded MoH values in the frozen atoms (2026-12-16)

**This is an AI check (Claude). No physician took part, and it does not replace a physician's review.**

## Scope and method

- Input: all 66 atoms of `data/frozen/atoms_v1.jsonl` (read only, not changed) with a non-empty `superseded` list. Each has one superseded record.
- For each atom, the cited page of the old decision was read, plus neighbouring pages where a table or rule continued. The value was then compared with the current span.
- For many items the old and current decisions were also searched by keyword for the same parameter elsewhere, because a correct quotation can still be overruled by another passage. This search was not exhaustive.
- 1327/2014, 3310/2019 and 3705/2019 are scans. Every page cited in the records was read as an image, and quotes from these three were typed from the images. Some supporting pages (3705/2019 pp. 7 and 54) and the scanned current decisions were read as OCR text only.
- 3310/2019 was read in `data/raw/3310_2019__c43006cb.pdf` (18 pages). `3310_2019.pdf` has 8 pages and other content.
- The 71 quotes from pages with a text layer were matched to the page text by script, ignoring spaces; the 19 quotes from scans were not. (Independent audit, same day: 68 of the 71 match as they stand, two after normalizing the letter "ư", and one, losartan in 1762/2020 p. 16, is assembled from table cells; its value is correct.) No model output and nothing in `data/runs` was opened.
- One reader made one pass. There is no second independent reading.

### Verdict rules

- `ok`: the old decision gives this value for the same parameter and population. Where two old passages disagree, the passage closest in wording and section to the current one decides, and the note says so.
- `misread`: the value is in the text but is not the old value of this parameter.
- `population_differs`: a different population or condition, including a general rule recorded against a subgroup.
- `same_as_current`: the old decision gives the current value, **or** the current decision itself still states the recorded old value for the same parameter and population. The second case extends the requested definition: the old value was read correctly, but it is not superseded.
- `cannot_confirm`: the old wording does not settle the question.

## Counts

| Verdict | concordant | conflict | indistinguishable | no_counterpart | Total |
|---|---:|---:|---:|---:|---:|
| `ok` | 8 | 2 | 13 | 24 | 47 |
| `misread` | 1 | 1 | 0 | 0 | 2 |
| `population_differs` | 2 | 0 | 4 | 3 | 9 |
| `same_as_current` | 1 | 0 | 4 | 2 | 7 |
| `cannot_confirm` | 0 | 0 | 0 | 1 | 1 |
| Total | 12 | 3 | 21 | 30 | 66 |

## Atoms that are not ok

| Atom | Old decision, pages | Recorded | Verdict | Old value, if known | Conflict status | Reason | Evidence |
|---|---|---|---|---|---|---|---|
| A-162_2024-p109-063 | 1314/2020 p. 89, 90, 91 | trẻ em trên 12 tuổi | `misread` | not under 2 years (p. 90), i.e. same as current | conflict | "> 12 years" heads the dosing cell for INH 15 mg/kg. The age limit for the regimen is the note under the table, which matches the current value (from 2 years). Page image checked. | 1314/2020 p. 90: "Người lớn và trẻ em trên 12 tuổi"; 1314/2020 p. 90: "Không nên dùng phác đồ 3HP cho trẻ dưới 2 tuổi" |
| A-2131_2026-p001-020 | 2767/2023 p. 12, 14 | FEV1 dao động trong khoảng 20% và 200ml | `misread` | 12% and 200 ml after bronchodilator (p. 12), i.e. same as current | concordant | The item asks for the FEV1 increase after a bronchodilator. The old table cell describes variability of airflow in asthma ("FEV1 dao động"). The old bronchodilator-test threshold is on p. 12 and equals the current 12%. Judgement call: both values sit in the same cell of the corresponding table. | 2767/2023 p. 14: "động trong khoảng 20% và 200ml"; 2767/2023 p. 12: "FEV1 tăng < 12% và < 200ml sau test hồi phục phế quản" |
| A-162_2024-p037-031 | 1314/2020 p. 51 | uống cùng một lần vào thời gian nhất định trong ngày và xa bữa ăn | `population_differs` | no meal instruction specific to drug-resistant TB | no_counterpart | Away-from-meals is the general rule for anti-TB drugs. The separate bullet for multidrug-resistant TB says nothing about meals. The current decision (p. 43) keeps the same rule for drug-susceptible TB, so it was not superseded. | 1314/2020 p. 51: "xa bữa ăn để đạt hấp thu thuốc tối đa"; 1314/2020 p. 51: "đa số thuốc dùng 1 lần vào buổi sáng" |
| A-1154_2024-337 | 1911/2021 p. 8, 9 | béo phì (BMI >30kg/m2) | `population_differs` | no BMI cut-off in the high-risk row; p. 8 lists pre-pregnancy BMI >= 35 as a risk factor | indistinguishable | The item asks for the BMI cut-off of obesity as a HIGH-risk factor. In the old table > 30 defines a MODERATE-risk factor; there is no high-risk obesity entry. The untiered list on p. 8 already gives >= 35. | 1911/2021 p. 9: "Thai con so, béo phì (BMI >30kg/m2), tiền sử gia đình TSG"; 1911/2021 p. 8: "(BMI) trước mang thai ≥ 35kg/m2" |
| A-1154_2024-356 | 1911/2021 p. 8, 12 | béo phì (BMI >30kg/m2) | `population_differs` | obesity was not a single-factor indication; p. 8 lists pre-pregnancy BMI >= 35 as a risk factor | indistinguishable | The item is a single high-risk factor that alone indicates prophylaxis. In the old text BMI > 30 counts only as one of at least two moderate factors. P. 8 already gives pre-pregnancy BMI >= 35. | 1911/2021 p. 12: "Cân nhắc điều trị dự phòng TSG nếu có từ 2 yếu tố sau"; 1911/2021 p. 8: "(BMI) trước mang thai ≥ 35kg/m2" |
| A-2855_2024-166 | 2065/2021 p. 10 | Cân nhắc điều trị lao tiến triển trước, khi ổn định thì điều trị viêm gan vi rút C | `population_differs` | no separate rule for F3 or cirrhosis | no_counterpart | The old sentence covers all TB/HCV co-infection. The current decision (p. 17) keeps it almost word for word and adds an exception for F3 or cirrhosis, which is the item. | 2065/2021 p. 10: "Cân nhắc điều trị lao tiến triển trước, khi ổn định thì điều trị viêm gan vi rút" |
| A-162_2024-p037-121 | 2760/2021 p. 11, 12, 13 | không vượt quá 6 tháng | `population_differs` | no linezolid regimen C2a in the old short-regimen section | indistinguishable | The old limit belongs to the prothionamide regimen C (now C1a). C2a replaces prothionamide with linezolid and is not among the old short regimens. 162/2024 p. 50 also still states 6 months without extension. | 2760/2021 p. 12: "4-6Bdq[6]-Lfx-Pto-E-Z-Hh-Cfz / 5 Lfx[Mfx]-Cfz-Z-E" |
| A-2131_2026-p001-037 | 2767/2023 p. 15, 16 | ≥ 2 đợt cấp trong vòng 12 tháng qua | `population_differs` | no group E; groups C and D: >= 2 exacerbations or >= 1 severe | no_counterpart | The old decision has groups A, B, C and D and no group E. The value belongs to C and D. Judgement call: E merges C and D, so the mapping is reasonable, but it is an inference. The alternative of >= 1 severe exacerbation is also left out. | 2767/2023 p. 16: "BPTNMT nhóm C - Nguy cơ cao, ít triệu chứng: có ≥ 2 đợt cấp" |
| A-2131_2026-p034-239 | 2767/2023 p. 50 | BMI < 21 kg/m2 | `population_differs` | no criterion for COPD in general | indistinguishable | The old criterion is in the section on palliative care in end-stage COPD; the item and the current section cover all COPD. Judgement call: the sentence itself has no such limit and is the direct predecessor. | 2767/2023 p. 50: "Chăm sóc giảm nhẹ ở bệnh nhân BPTNMT giai đoạn cuối đời"; 2767/2023 p. 50: "suy dinh dưỡng khi BMI < 21 kg/m2" |
| A-2131_2026-p034-240 | 2767/2023 p. 50 | > 1% cân nặng trong 6 tháng | `population_differs` | no criterion for COPD in general | concordant | Same reason as A-2131_2026-p034-239 (end-stage COPD section; judgement call). The old window is 6 months, the current one 3-6 months. | 2767/2023 p. 50: "Chăm sóc giảm nhẹ ở bệnh nhân BPTNMT giai đoạn cuối đời"; 2767/2023 p. 50: "> 1% cân nặng trong 6 tháng gần đây" |
| A-5481_2020-p001-055 | 3319/2017 p. 7 | Tâm thu <140 mmHg, Tâm trương <90 mmHg | `population_differs` | no separate target for high atherosclerotic risk; general target 140/90 is still current | concordant | The old value is the general target, and the current table (p. 21) keeps it unchanged for the general population. The old table has no rule for high atherosclerotic risk. | 3319/2017 p. 7: "Tâm thu <140 mmHg, Tâm trương <90 mmHg"; 3319/2017 p. 7: "Nếu đã có biến chứng thận" |
| A-162_2024-p037-117 | 2760/2021 p. 9, 11, 12, 13 | không vượt quá 6 tháng | `same_as_current` | 6 months (read correctly, still stated in 162/2024 p. 50) | indistinguishable | The old value is read correctly, but the current decision still states it for regimen C (which includes C1a) on p. 50, except when switching to a long regimen. P. 51 allows up to 9 months. The current document is inconsistent; 6 months is not superseded. | 2760/2021 p. 12: "không vượt quá 6 tháng"; 162/2024 p. 50: "Thời gian dùng Bdq là 06 tháng, không kéo dài" |
| A-5481_2020-p001-049 | 3319/2017 p. 13 | Uống rượu điều độ: một lon bia (330 ml)/ngày, rượu vang đỏ khoảng 150-200ml/ngày | `same_as_current` | limited alcohol (read correctly, still stated in 5481/2020 p. 33) | indistinguishable | The old value is read correctly, but the current decision still allows limited alcohol for people with diabetes on p. 33, while p. 20 says none. The current document is inconsistent; "limited" is not superseded. | 3319/2017 p. 13: "Uống rượu điều độ: một lon bia (330 ml)/ngày"; 5481/2020 p. 33: "vẫn được uống rượu nhưng không quá 1-2 đơn vị" |
| A-2760_2023-p036-036 | 3705/2019 p. 7, 27 | Lượng nước tiểu ≥ 0,5ml/kg/giờ | `same_as_current` | 0.5 ml/kg/h (read correctly; 2760/2023 p. 13 still gives 0.5-1) | indistinguishable | The old value is read correctly, but the current main text (p. 13) still gives >= 0.5-1 for this step in children. The ">= 5" in the current flowchart (p. 40) looks like a misprint of 0.5, so the CURRENT value of this item is doubtful. Page image read. | 3705/2019 p. 27: "Lượng nước tiểu ≥ 0,5ml/kg/giờ"; 2760/2023 p. 13: "nước tiểu ≥ 0,5 - 1ml/kg/giờ, giảm tốc" |
| A-2760_2023-p036-379 | 3705/2019 p. 11, 32, 35, 53 | lượng nước tiểu > 1 ml/kg/giờ | `same_as_current` | >= 0.5 ml/kg/h (pp. 32, 35), i.e. same as current | concordant | The old decision defines leaving shock in children as urine >= 0.5 in both paediatric flowcharts (pp. 32 and 35), the current value. The recorded > 1 comes only from the nursing table on p. 53; the main text (p. 11) says >= 0.5-1. Page image read. | 3705/2019 p. 32: "Ra sốc: mạch bình thường, HA bình thường, nước tiểu ≥ 0,5 ml/kg/giờ"; 3705/2019 p. 53: "lượng nước tiểu > 1ml/kg" |
| A-2760_2023-p071-088 | 3705/2019 p. 53 | 1 giờ/lần khi người bệnh ra sốc | `same_as_current` | every 1 hour (read correctly, still stated in 2760/2023 p. 78) | no_counterpart | The old value is read correctly, but the same nursing table in the current decision (p. 78) still says 1 hour. The item comes from a new flowchart (p. 84: every 2 hours for 6 hours); no counterpart of that flowchart was found in the old decision. Page image read. | 3705/2019 p. 53: "sau đó 1 giờ/lần khi người bệnh ra sốc"; 2760/2023 p. 78: "khi người bệnh ra sốc" |
| A-2147_2026-p032-188 | 4815/2020 p. 42, 43 | ampicillin-sulbactam; amoxicillin-clavulanic acid/sulbactam | `same_as_current` | oral beta-lactam + beta-lactamase inhibitor, including amoxicillin/clavulanic acid, i.e. same as current | no_counterpart | For this exact patient group the old text (p. 42) already recommends an oral beta-lactam plus beta-lactamase inhibitor, and amoxicillin/clavulanic acid is in the old list. Only the extra example ampicillin-sulbactam was dropped. | 4815/2020 p. 42: "nên dùng betalactam + ức chế betalactamase đường"; 4815/2020 p. 43: "amoxicillin-clavulanic" |
| A-3312_2024-p091-125 | 5331/2020 p. 23, 50, 66 | Duy trì HA ≤ 180/105 mmHg trong và sau trị liệu tái tưới máu | `same_as_current` | 180/105 mmHg (read correctly, still the target in 3312/2024 pp. 23, 106, 112) | indistinguishable | The old value is read correctly, but the current decision still gives 180/105 after thrombolysis (pp. 23, 106 and 112). Only one table cell on p. 106 says 185/110, so the CURRENT value of this item is doubtful. | 5331/2020 p. 66: "Duy trì HA ≤ 180/105 mmHg trong và sau trị liệu tái tưới máu"; 3312/2024 p. 23: "Duy trì huyết áp < 180/105 mmHg" |
| A-3312_2024-p001-090 | 5331/2020 p. 23, 50 | bắt đầu điều trị hoặc điều trị lại trong thời gian 48-72h | `cannot_confirm` | not known | no_counterpart | Same patients, but the old sentence says when to start or restart treatment, not how long to withhold it. "Trong thời gian 48-72h" can mean "within" or "at" 48-72 h. P. 50 only says to treat severe hypertension (above 220 or 120 mmHg). The old text does not settle a minimum withholding time. | 5331/2020 p. 23: "Bắt đầu điều trị hoặc điều trị lại trong thời"; 5331/2020 p. 23: "gian 48-72h hoặc sau khi ổn định" |

## Kept as ok, but borderline (19)

These pass the rule above, but a stricter reader could exclude them.

| Atom | Recorded | Why borderline |
|---|---|---|
| A-1019_2025-038 | Glasgow < 12 điểm | early intubation threshold is < 12, but the next line of the old text sets mechanical ventilation at < 10, the current number. The current sentence merges the two steps. |
| A-1857_2022-042 | Losartan: liều tối đa 50 mg | the old column is "Liều tối đa (/ngày)", the current one "Liều đích". Both are the upper end of titration, but the labels differ. The old document gives no target dose for losartan. |
| A-1154_2024-338 | mẹ trên 35 tuổi | same moderate-risk row of the same table, but the untiered list on p. 8 of the old document already gives 40 years. |
| A-1154_2024-359 | mẹ trên 35 tuổi | same list and same rule (two factors), but p. 8 of the old document already gives 40 years as a risk factor. |
| A-1840_2025-007 | nuôi cấy vi rút | the record keeps only the dropped option (culture). The old set also has RT-PCR, which is still current. |
| A-2131_2026-p001-032 | ≥ 2 đợt cấp nhẹ- trung bình | the line before reads "≥ 2 đợt cấp nhẹ-". The record leaves out the alternative (>= 1 severe exacerbation), which agrees with the current rule; only the moderate part changed. |
| A-2131_2026-p001-143 | PaCO2 ≥ 50 mmHg | same sentence, same condition. However, the palliative section of the current decision (p. 66) still prints PaCO2 > 50 mmHg for home ventilation in chronic hypercapnia. |
| A-2131_2026-p067-048 | PaCO2 ≥ 50 mmHg | same line of the same appendix. However, p. 66 of the current decision still prints PaCO2 > 50 mmHg for home ventilation in chronic hypercapnia (palliative section). |
| A-1740_2026-p022-028 | ít nhất 12 tháng | same sentence and condition, but the old value is how long HBsAg loss must last, while the item asks for the interval between two tests. Read on the 18-page scan data/raw/3310_2019__c43006cb.pdf; the 8-page file 3310_2019.pdf has other content. |
| A-2760_2023-p071-017 | nhiều hơn 1 ml/kg/giờ | the cited line on p. 47 is the "normal" urine output, not a target. The matching nursing target is on p. 48 and has the same value. The main text (p. 7) uses 0.5-1. Page image read. |
| A-2760_2023-p071-046 | lượng nước tiểu > 1 ml/kg/giờ | direct nursing target, section 3.1. The medical flowchart of the same old decision (p. 32) uses >= 0.5 for leaving shock. Page image read. |
| A-2760_2023-p071-073 | SpO2 > 92% | the old value is the nursing target, whose direct successor is "> 94%" (item A-2760_2023-p071-051). The old text has no separate evaluation criterion. Page image read. |
| A-2147_2026-p032-071 | Ciprofloxacin 500-750mg mỗi 12 giờ; amoxicillin/acid clavulanic 875/125 mg mỗi 12 giờ | both recorded options are in the ceftriaxone row (page image checked), but amoxicillin/clavulanic acid is also a current option. Only ciprofloxacin is superseded. |
| A-2147_2026-p063-310 | mỗi 12 giờ | the old value comes from the switching table; the old usual-dose appendix (pp. 54-56) has no metronidazole row. It is the only metronidazole dose in the old decision. |
| A-2147_2026-p063-318 | mỗi 12 giờ | the old value comes from the switching table; the old usual-dose appendix (pp. 54-56) has no metronidazole row. It is the only metronidazole dose in the old decision. |
| A-2147_2026-p032-425 | Clarithromycin (uống hoặc TTM) | the record keeps only the dropped drug. The old unranked list also has azithromycin, moxifloxacin and levofloxacin, all current first-line drugs. |
| A-1470_2024-090 | tuổi thai 38 tuần | correct line (it continues "thai 38 tuần"), but 38 weeks also satisfies the current wording ("earlier than 39 weeks"), so the two values overlap. |
| A-1470_2024-106 | đã sinh con trên 3.500 gram | same prevention paragraph, but the risk-factor list of the old decision (p. 9) already gives 4000 g, the current value. |
| A-1470_2024-107 | trên 30 tuổi | same prevention paragraph, but the risk-factor list of the old decision (p. 9) already gives 35 years, the current value. |

## Files

- One JSON object per atom, including the ok ones: `review/superseded_audit_2026-12-16.jsonl`.
