```yaml
reviewer: rev-novelty (AI, không phải người) — phản biện "Reviewer 2" trước lượt chạy chính, 27/11/2026
milestone: M2   # gói premain_2026-11-27: sau M2 vòng 2, trước yêu cầu chạy chính đầu tiên; chưa có kết quả chính
recommendation: major
scores: {importance: 6, novelty: 5, rigor: 6, feasibility: 7, q1_likelihood: 4, fit: 7}
fatal_flaws: []   # không có lỗi chết người nếu sửa #1–#6 (chỉ là câu chữ); ứng viên lỗi chết người ở §3 của nhận xét
required_changes:
  - id: 1
    severity: major
    where: "manuscript/main.md Introduction đoạn 3 (dòng 46); appendix_1 §1.2 (dòng 15)"
    what: >-
      Tuyên bố mới lạ về A3 bị AusClinBench phản bác (PDF v1, §3.8: "Twenty-five gave the earlier Australian rule.
      With the clause supplied, all 28 were right"; "8 of 28 models gave the antibiotic dose recommended in guidance
      from another country. With the guideline supplied, 27 of 28 were right"). Appendix 1 §2 đã gọi AusClinBench
      "a design close to our A1 and A3", còn main.md gọi ChronoEvo là "the closest design": mâu thuẫn nội bộ.
      OLD (main.md): "the closest design, ChronoEvo's full-evidence condition, has no national standard or competing
      jurisdiction [@zeng2026chronoevo], and to our knowledge, whether a model keeps a foreign or superseded value when
      given the correct national passage has not been measured value by value."
      NEW: "AusClinBench supplied the governing national clause for every question and reported single items on which
      answers giving an older Australian rule or another country's antibiotic dose disappeared once the clause or
      guideline was supplied [@epstein2026ausclinbench], and ChronoEvo's full-evidence condition supplies updated
      evidence without a national standard or competing jurisdiction [@zeng2026chronoevo]; to our knowledge, the rate
      at which models keep a foreign or superseded value when given the correct national passage has not been
      estimated across a corpus of conflicting recommendations."
      OLD (appendix_1): "The closest design is the full-evidence condition of ChronoEvo, which supplies the updated
      evidence but judges free-text answers with an LLM and has no national standard or competing jurisdiction
      [@zeng2026chronoevo]; to our knowledge, whether a model keeps a foreign or superseded value when given the
      correct national passage has not been measured value by value."
      NEW: "The closest designs are AusClinBench, which supplied the governing national clause and reported single
      items on which older-rule or foreign-dose answers disappeared once it was supplied [@epstein2026ausclinbench],
      and the full-evidence condition of ChronoEvo, which supplies the updated evidence but judges free-text answers
      with an LLM and has no national standard or competing jurisdiction [@zeng2026chronoevo]; to our knowledge, the
      rate at which models keep a foreign or superseded value when given the correct national passage has not been
      estimated across a corpus of conflicting recommendations."
    acceptance: "grep -c 'measured value by value' trả 0 ở main.md và appendix_1; cả hai tệp nêu cùng AusClinBench là thiết kế gần nhất cho A3."
  - id: 2
    severity: major
    where: "main.md dòng 46 và 66; appendix_1 dòng 15; main.md Discussion 'Comparison With Prior Work' (dòng 362)"
    what: >-
      Mô tả sai phạm vi GT-FENG và chưa nêu thứ tự thời gian. Tóm tắt GT-FENG (arXiv 2611.18279): "the first general
      framework to unify contextual/temporal correctness and rule-based error attribution across law, policy, and other
      rule-governed domains"; Rule 7 là định nghĩa chung, chỉ phần áp dụng (Medicaid) là phi lâm sàng, và Table 3 của
      nó chỉ báo O, không báo N hay E. v1 đăng 13/11/2026 (arXiv API), sau bản đăng ký OSF 8/10/2026 có mồi và H1.
      OLD (main.md:46): "Clinical studies report answers that follow another country's or an older rule as examples or
      as shares of the classified wrong answers [@epstein2026ausclinbench; @zhou2026localization;
      @turksayar2026cirse], and none compares such matches with chance agreement with an arbitrary value, a baseline so
      far defined only for non-clinical rules [@feng2026gtfeng]."
      NEW: "Clinical studies report answers that follow another country's or an older rule as examples or as shares of
      the classified wrong answers [@epstein2026ausclinbench; @zhou2026localization; @turksayar2026cirse];
      TempoMed-Bench shows how often models chose an outdated option and plausible distractors side by side
      [@guan2026temporal], but none tests such matches against a pre-specified chance comparator. A local-perturbation
      chance baseline has been defined for rule-governed domains in general but applied only to Medicaid thresholds,
      without reporting its result [@feng2026gtfeng]."
      OLD (main.md:66): "a chance baseline for such attribution in non-clinical rule domains [@feng2026gtfeng]"
      NEW: "a general chance baseline for such attribution, so far applied only to non-clinical rules [@feng2026gtfeng]"
      OLD (appendix_1:15): "and defines a local-perturbation chance baseline, for non-clinical rule domains
      [@feng2026gtfeng]."
      NEW: "and defines a local-perturbation chance baseline for law, policy and other rule-governed domains,
      instantiated only on Medicaid thresholds without reporting that baseline [@feng2026gtfeng]."
      OLD (main.md:362): "and tested in the primary hypothesis."
      NEW: "and tested in the primary hypothesis; the decoy and H1 were registered (October {{=8}}, 2026) before that
      framework was posted."
    acceptance: "grep 'defined only for non-clinical' và 'for non-clinical rule domains' trả 0; câu về thứ tự đăng ký có ở Discussion; references.yaml ghi ngày v1 của feng2026gtfeng."
  - id: 3
    severity: major
    where: "appendix_1 §1.2 (dòng 15); main.md Methods 'Question Sets' (dòng 100)"
    what: >-
      "None compares" bị TempoMed-Bench phản bác (HTML §3.1: "two clinically plausible distractor options that align
      with neither of the two"; Table 1 báo cột Outdated và Distractor, ví dụ Llama-3.1-8B 25,29% và 14,01%), và câu
      hỏi trắc nghiệm cài phương án của đề tài là thiết kế của TempoMed thêm một phương án nước ngoài nhưng không trích.
      OLD (appendix_1): "none compares such matches with chance agreement with an arbitrary value."
      NEW: "none tests such matches against a pre-specified chance comparator."
      OLD (main.md:100): "Eligible atoms also have a four-option multiple-choice question (MoH, foreign, superseded or
      filler, and decoy values) in two option orders."
      NEW: "Eligible atoms also have a four-option multiple-choice question (MoH, foreign, superseded or filler, and
      decoy values) in two option orders, a format that adds a foreign option to the up-to-date, outdated and
      distractor options of TempoMed-Bench [@guan2026temporal]."
    acceptance: "grep 'none compares' trả 0 ở main.md và appendix_1; Methods trích guan2026temporal ở câu trắc nghiệm."
  - id: 4
    severity: major
    where: "main.md Abstract Methods (dòng 28), Methods 'Decoys' (dòng 96); appendix_3 §4.1 (dòng 67)"
    what: >-
      Mô tả mồi mâu thuẫn với quy tắc sinh lại: 44/242 mồi H1 (decoy.h1_borrowed_n) là giá trị nước ngoài của một mẩu
      khác (appendix_3 §4.2: "borrowing, by code, the foreign value of another atom"), tức có nguồn ghi nhận.
      OLD (abstract): "and a decoy belonging to no source."
      NEW: "and a decoy value that no recorded source gives for that recommendation."
      OLD (Methods): "that belongs to no recorded source; it measures how often an answer hits a non-MoH value by
      chance."
      NEW: "that no recorded source gives for this recommendation; it measures how often an answer hits such a value
      by chance. For {{decoy.h1_borrowed_n|en}} H1 atoms, the decoy is the foreign value of another recommendation of
      the same kind and unit (borrowed by the regeneration rule): a documented value, but not for this recommendation."
      OLD (appendix_3): "that belongs to no recorded source (including MoH values of neighboring contexts)"
      NEW: "that no recorded source gives for this recommendation (including MoH values of neighboring contexts)"
    acceptance: "Abstract, Methods, appendix_3 dùng cùng định nghĩa; số mồi mượn trong tập H1 được nêu ở main text."
  - id: 5
    severity: major
    where: "main.md Limitations đoạn 4 (dòng 378) và đoạn 5 (dòng 380); Table 4; appendix_1 §3"
    what: >-
      Chưa nêu cách giải thích thay thế mạnh nhất của H1: mồi theo định nghĩa không có tài liệu cho khuyến cáo đó, nên
      mô hình chỉ cần ưa con số từng gặp là π_f > π_d. Và kho tham chiếu thiếu hướng dẫn hội chuyên ngành Việt Nam
      (không phải văn bản Bộ Y tế), vốn có thể dùng giá trị nước ngoài; trùng với chúng sẽ bị gắn L4.
      OLD (dòng 378): "and a decoy less attractive than the foreign value would bias H1 toward support."
      NEW: "and a decoy less attractive than the foreign value would bias H1 toward support. Because a decoy is a value
      that no recorded guideline gives for the recommendation, a model that favors any value it has seen in medical
      text would also give foreign values more often than decoys; H1 therefore shows an excess of guideline-documented
      over matched undocumented values, and only H2 and H1 with borrowed decoys, which are documented values, bear on
      whether the excess is specific to foreign systems."
      Sau câu (dòng 380) "one of the two biases for which the symmetric strict-L4 and errata analyses enter the
      reporting rule." thêm: "Guidance from Vietnamese professional societies, which is not MoH guidance and was not
      recorded, may adopt foreign values, so a match to it is also labeled foreign [TODO-CITE: Vietnamese-language
      guideline in the national cardiology journal, doi 10.58354/jvc.101.2022.1387, HG7.3]."
      Table 4: thêm dòng "H1 by decoy origin (rule-generated, borrowed, agent-proposed)".
    acceptance: "Hai câu mới có ở main.md và appendix_1 §3; Table 4 có dòng theo nguồn gốc mồi; mục trích mới qua verify_citations.py hoặc HG7.3."
  - id: 6
    severity: major
    where: "main.md Discussion Option B (dòng 356); Limitations đoạn 5 (dòng 380)"
    what: >-
      Lỗi logic: độ nhạy ghép nước ngoài trên mẩu thí điểm chỉ 38,9% (31,2%–46,9%) (matchsens.attached.pilot.recall),
      nên L5 chứa giá trị nước ngoài chưa ghi và tỉ lệ quy nguồn là cận dưới. Option B kết luận ngược lại.
      OLD: "For these models, deviation from MoH guidance is therefore dominated by values that match neither a foreign
      guideline nor a superseded MoH version, rather than by foreign defaults."
      NEW: "For these models, most deviations matched no recorded foreign or superseded value; because the foreign
      store recovered only {{matchsens.attached.pilot.recall|en}} of the foreign values known for the pilot atoms, part
      of them may be unrecorded foreign values, and this does not show that foreign defaults are rare."
      Sau câu "Some conflicts rest on superseded or non-guideline foreign sources or on partial population matches."
      thêm: "The foreign store recovered {{matchsens.attached.pilot.recall|en}}
      ({{matchsens.attached.pilot.recall_ci|en}}) of the foreign values known for the pilot atoms, so the attributable
      share is a lower bound and L5 contains unrecorded foreign values."
    acceptance: "Option B và Limitations có câu mới; Conclusions Option B ('mostly matched no recorded source') giữ chữ 'recorded'."
  - id: 7
    severity: major
    where: "prereg/addenda Addendum 4 (trước HG4.14), appendix_6 §13, results/run_plan.json"
    what: >-
      Ghi trước, nhãn khám phá, hai phép thử rẻ: (a) mốc Rule 7 của GT-FENG trên cùng câu sai A1-VI ở tập H1 (tập
      bước nhảy cố định theo độ mịn của mẩu, bỏ bước trúng giá trị Bộ Y tế), báo O, N, E cạnh Δ, để chặn đòn "mốc tự chế";
      (b) đối chứng dương: câu ngắn VI trên 242 mẩu H1 với gợi ý gọi tên hệ thống của giá trị nước ngoài gần nhất,
      3 mô hình, 726 yêu cầu (0,9% của 78.360; khoảng 0,3 USD theo dự báo 28,66 USD), báo π_f dưới gợi ý nước ngoài và H1
      chỉ trên mẩu mà mô hình đưa đúng giá trị nước ngoài khi được hỏi. Không đổi H1–H4.
    acceptance: "Văn bản Addendum, mã, khóa registry và dòng run_plan có trước yêu cầu chính đầu tiên; nếu không làm, Limitations ghi 'no positive control showed that the design detects foreign values that the models know' và Rule 7 không được tính."
  - id: 8
    severity: major
    where: "HGM2 (phầnD); Addendum 4 Annex A; main.md Methods dòng 141; Limitations dòng 376"
    what: >-
      Phía nước ngoài, nguồn lỗi lớn nhất (cận trên lỗi ghép b20.u_pairs 0,176 so với lỗi trích xuất 0,113; κ quần thể
      hai lượt AI 0,07; độ chính xác cặp 0,900, 0,824–0,951), không có người kiểm: "cover no foreign value or
      MoH–foreign pairing" (dòng 141). π_d được kiểm bộ chấm trên 1 lần trùng mồi trong 466 nhãn tham chiếu (gvref.decoy_n).
      Chọn phầnD=có (khoảng 30 bản ghi nước ngoài H1: giá trị, đơn vị, quần thể theo URL đã lưu) và, sau mở khóa, cho
      hai đồng tác giả gắn nhãn mù khoảng 20 câu trả lời thuộc tầng cờ mồi hoặc L4 của mẫu kiểm nhãn.
    acceptance: "Annex A có phần D trước HG4.14; kết quả báo riêng ở Data Quality kèm n; câu dòng 141 và 376 cập nhật. Không làm thì giữ câu hiện tại và nêu số 1/466 ở Limitations."
  - id: 9
    severity: minor
    where: "main.md Discussion dòng 362; appendix_1 §2 (dòng 19)"
    what: >-
      Quy mô trục phiên bản bị nói quá: 18 văn bản có điều khoản thay thế, nhưng chỉ 15 văn bản cũ cấp giá trị cho 66
      mẩu (frozen.n_superseded_docs, frozen.n_atoms_superseded).
      OLD: "and spans {{corpus.n_with_predecessor|en}} MoH supersession chains"
      NEW: "and covers {{frozen.n_atoms_superseded|en}} atoms with values from {{frozen.n_superseded_docs|en}}
      superseded MoH documents"
      OLD (appendix_1): "our version axis replaces one guideline system with {{corpus.n_with_predecessor|en}} named MoH
      supersession chains"
      NEW: "our version axis replaces one guideline system with values from {{frozen.n_superseded_docs|en}} superseded
      MoH documents for {{frozen.n_atoms_superseded|en}} atoms"
    acceptance: "Hai câu dùng khóa frozen.*; không còn câu nào lấy 18 làm quy mô trục phiên bản."
  - id: 10
    severity: minor
    where: "main.md Introduction dòng 46"
    what: >-
      Tuyên bố "đầu tiên" cho RQ3 chỉ đúng nhờ cụm "against a national guideline"; ProbeGuard đã có LTT phân tầng cho
      QA y khoa với Qwen3-8B.
      OLD: "to our knowledge, general disagreement signals have not been used to define the groups of a certified
      abstention layer against a national guideline."
      NEW: "we apply such general disagreement signals to define the groups of a certified abstention layer against a
      national guideline, where a consistent foreign default would fall in the agreement group [@wang2026probeguard]."
    acceptance: "Không còn 'to our knowledge' cho RQ3 ở main.md; appendix_1 §1.2 sửa tương ứng."
  - id: 11
    severity: minor
    where: "main.md tiêu đề (dòng 3, 6) và Objective (dòng 26); quyết định HGM2"
    what: >-
      "Attributing … to Foreign and Superseded Sources" mâu thuẫn với "attribution is value-level coincidence beyond
      chance, not evidence that a model learned a value from the matched source" (dòng 380) và Proposition 3 của GT-FENG.
      Đề xuất tên 2′: "Whose Standard of Care? Foreign and Superseded Guideline Values in the Answers of Small
      Open-Weight Language Models Asked to Follow Vietnamese Ministry of Health Guidelines: Preregistered Audit Study".
      OLD (Objective): "attribute them to named foreign or superseded MoH sources beyond chance"
      NEW: "test whether they match values of named foreign systems or superseded MoH versions more often than a
      matched decoy value"
    acceptance: "Tên chọn ở HGM2 và ghi Addendum 4 §16 trước khi chạy; Objective dùng câu mới."
  - id: 12
    severity: minor
    where: "main.md Conclusions (dòng 386)"
    what: >-
      Khẳng định phương pháp "reusable" mà chưa có đối chứng dương.
      OLD: "Value-level attribution with a decoy control is a reusable way to audit LLMs against a national standard,
      and the atoms, questions, grader and outputs are released for that purpose."
      NEW: "Value-level matching against a pre-specified decoy is one way to audit LLMs against a national standard;
      its validity rests on the decoy being as attractive as the foreign value, and the atoms, questions, grader and
      outputs are released so that others can test it."
    acceptance: "Câu mới ở Conclusions."
  - id: 13
    severity: minor
    where: "main.md Abstract Results (dòng 30)"
    what: >-
      Giá trị phương pháp của mồi chỉ thấy được khi đặt cạnh bản không hiệu chỉnh.
      OLD: "({{h1.as_strict|en}} excluding values the MoH uses elsewhere)"
      NEW: "({{h1.as_strict|en}} excluding values the MoH uses elsewhere; {{h1.as_c|en}} after chance correction)"
    acceptance: "Abstract có h1.as_c và vẫn trong giới hạn từ của JMIR."
  - id: 14
    severity: minor
    where: "main.md Table 1 dòng 52; mục mới 'Prior presentation'; references.yaml"
    what: >-
      (a) Table 1 ô National standard của 'This study' thiếu "other international bodies" so với Methods dòng 90.
      (b) Không khai báo poster FMC 2026 (thí điểm, hội nghị 12/12/2026) là trình bày trước. (c) Tùy chọn trích:
      Polus 2026 doi 10.7759/cureus.104111 (thiên lệch theo hướng điều trị tích cực, cơ sở cho S1); arXiv 2609.15964
      (trích nguyên văn từ CPG thường không chứng minh khẳng định, tín hiệu thứ ba của H4); arXiv 2606.15910 (LTT
      y khoa không cấp chứng nhận ở 10%, kỳ vọng DR4/DR5); arXiv 2510.15418 (RAG trên CPG Malaysia, câu benchmark quốc gia).
    acceptance: "Table 1 thêm cụm từ; có câu Prior presentation [TODO chi tiết hội nghị]; mục trích tùy chọn nếu thêm phải 'ok' trong citations_verified.json."
```

## Nhận xét

**Phạm vi tìm (27/11/2026).** arXiv API, DataCite `client-id=arxiv.content`, PubMed E-utilities (edat 2025/01/01–2026/11/27), Crossref (có truy vấn tiếng Việt); Semantic Scholar trả HTTP 429. Không thấy bài nào (a) so LLM với hướng dẫn Bộ Y tế (PubMed LLM và Vietnam 2025–2026: 28 bài, không bài nào); (b) kiểm toán LLM theo hướng dẫn quốc gia ASEAN khác (chỉ có RAG trên CPG Malaysia); (c) so khớp từng giá trị với nguồn nước ngoài có tên, kèm mồi, trong y khoa. Tuyên bố "đầu tiên với Bộ Y tế" đứng được. Ba tuyên bố khác thì không.

### 1. Ba đòn mạnh nhất

**Đòn 1: mốc ngẫu nhiên đã có.** GT-FENG định nghĩa mốc local-perturbation cho "law, policy, and other rule-governed domains". TempoMed-Bench đặt phương án bản cũ cạnh phương án nhiễu và báo cả hai tỉ lệ. Bản thảo trả lời: "none compares such matches with chance agreement with an arbitrary value, a baseline so far defined only for non-clinical rules" (main.md:46). Câu này sai về phạm vi của GT-FENG, và chữ "none compares" bị TempoMed phản bác. Câu trả lời sẽ thuyết phục nếu: nêu thứ tự thời gian (mồi đăng ký 8/10, GT-FENG v1 13/11); giải thích rằng mồi đo sức hút của mô hình tới một giá trị cố định, còn Rule 7 đo mật độ giá trị có tài liệu quanh câu trả lời; tính Rule 7 trên chính các câu trả lời đó (#2, #3, #7a).

**Đòn 2: việc giữ giá trị khi có đoạn văn đúng đã được đo.** Câu "has not been measured value by value" (main.md:46) trái với AusClinBench §3.8. Bài này có từng mục: vắc-xin 25/28 trả quy tắc cũ, có điều khoản thì 28/28 đúng; liều kháng sinh nước ngoài 8/28, có hướng dẫn thì 27/28 đúng. Appendix 1 §2 tự gọi AusClinBench là "a design close to our A1 and A3". Cần thu hẹp tuyên bố thành tỉ lệ ước lượng trên một kho mẩu xung đột (#1).

**Đòn 3: H1 gần như đúng do cách dựng.** Mồi, theo định nghĩa, là giá trị không có tài liệu cho khuyến cáo đó. Mô hình chỉ cần ưa con số từng gặp là π_f > π_d. Thêm vào đó:
- 85/242 mồi H1 do AI đề xuất;
- ở thí điểm chỉ 9/23 mồi được AI chấm là hợp lý;
- 78/242 mẩu có giá trị nước ngoài trùng giá trị Bộ Y tế cùng tham số, so với 12 mồi;
- hướng dẫn của hội chuyên ngành Việt Nam không có trong kho.

Bản thảo chặn một phần, qua câu "a decoy less attractive … would bias H1 toward support" (main.md:378) và S1–S3. Câu trả lời sẽ thuyết phục nếu: gọi đúng tên điều H1 chứng minh; dùng 44 mồi mượn (là giá trị có tài liệu) làm phép thử cách giải thích thay thế; thêm đối chứng dương (#5, #7b).

### 2. Bài cần trích (đã kiểm ID)

- AusClinBench §3.8 (đã có trong references): trích cho câu về A3.
- Polus 2026 (PMID 41890463, doi 10.7759/cureus.104111): mô hình "default to intensive intervention". Đây là cơ sở cho S1, vì mồi phản chiếu nằm ở phía kém hấp dẫn.
- arXiv 2609.15964: tín hiệu "cited passage contains the value" của H4.
- arXiv 2606.15910: "Neither procedure yields a pooled certificate at 10%". Dùng khi bàn kỳ vọng DR4/DR5.
- arXiv 2510.15418: đặt ở câu về benchmark quốc gia.
- doi 10.58354/jvc.101.2022.1387 (Crossref ghi 2026, DOI ghi 2022; cần HG7.3): đặt ở Limitations (#5).

### 3. Ứng viên lỗi chết người

(a) **Phía nước ngoài không có người kiểm.** κ quần thể 0,07; độ chính xác cặp 0,900; cận trên lỗi ghép 0,176. Khai báo không làm giá trị đúng hơn; chưa chặn trước. Cách sửa: phầnD=có (#8).

(b) **π_d chưa được kiểm thực chất.** Đây là vế so sánh của giả thuyết chính, nhưng chỉ có 1 lần trùng mồi trong 466 nhãn tham chiếu. Bộ chấm hụt ngưỡng (cận dưới 0,848 < 0,85). Lượt kiểm nhãn sau chạy, cũng bằng AI, chỉ chặn được một phần (#8).

(c) **Option B sai logic khi độ nhạy ghép là 38,9%.** Chưa được chặn trước (#6).

(d) **Mô hình nhỏ 4-bit, lực thấp.** Lực H1 0,594; lực H2 0,070; kích thước H1 0,076 khi các câu phụ thuộc theo văn bản. Đã chặn tốt bằng quy tắc diễn đạt §16 và B.10. H2 gần như không kiểm định được, nên vế "song ngữ" trong tuyên bố kết hợp yếu.

(e) **Claude vừa dựng chuẩn vừa bị đánh giá.** Đã chặn (nhánh khám phá).

### 4. Thứ tự sửa

#1, #2, #3, #6, #5, #4, #8, #7, rồi #9–#14. #1–#6 chỉ sửa câu chữ; #7–#8 phải vào Addendum 4 trước HG4.14, nếu không thì ghi "không làm".
