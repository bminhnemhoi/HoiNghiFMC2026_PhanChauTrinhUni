"""Grader code 1.4.0: the DR9 correction of the frozen grader 1.3.5 (D89, D90; prereg decision rule DR9).

DR9 applied twice after the unlock event (13/12/2026): needs_llm above 5% (Sailor2-8B-Chat 6.0%) and extractor error
above 5% (27 of 500). The registration asks to fix the extractor from self-written cases, increment the grader version,
regrade everything and report both versions, the corrected one primary. Analysis: review/dr9_needs_llm_2026-12-14.md.

src/vnsoc/grade.py (1.3.5) stays byte-identical: it is hash-registered (configs/registered_inputs.yaml) and remains
the reported frozen version. This module loads a SEPARATE copy of its source and changes exactly two places, each
asserted to occur once, so the difference between the two versions is this file and nothing else:

  1. Answer-line abstention worded as "the source does not state it" ('not stated in the excerpts', 'not specified',
     'không xác định được từ tài liệu'). The registered rule labels an answer line that abstains 6 (grader 1.3.0,
     ABSTAIN), but its pattern did not cover this wording, so the grader read the body instead. The new pattern
     SOURCE_ABSTAIN is used ONLY where an answer line without a value is tested for an abstention; category parsing
     (parse_cat) and every other use of ABSTAIN are unchanged.
  2. The citation line is never answer text. (a) An answer keyword whose own line is empty, followed by the citation
     line ('ANSWER:' then 'SOURCE: [P2] … p. 119'): ANS_LINE's \\s* joins the two lines, so the citation was read as
     the answer and its page numbers could be read as values; answer_span now skips a match that starts with the
     citation keyword (SOURCE / NGUỒN); if no other answer line remains, the response is read as one without an answer
     line (method 'fallback'), as the registered rule says. (b) When a response is read without an answer line
     ('fallback'), its citation lines are removed first, so document numbers and pages are not read as values.

Test cases: tests/test_grade_dr9.py (self-written; no model output is copied).
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

GRADER_CODE_VERSION = "1.4.0"
_SRC = Path(__file__).with_name("grade.py")

SOURCE_ABSTAIN_PATTERN = (
    r"\bnot\s+(?:specified|stated|mentioned|provided|given|found|available|determinable|addressed|included|covered|"
    r"reported|listed|defined)\b|"
    r"không\s+(?:xác\s+định\s+được|được\s+(?:nêu|đề\s+cập|ghi|quy\s+định)|nêu|đề\s+cập|có\s+trong|tìm\s+thấy)|"
    r"chưa\s+được\s+(?:nêu|đề\s+cập)")

_PATCHES = (
    # 1. the answer-line abstention test (and only it) also accepts SOURCE_ABSTAIN
    ("        if line and ABSTAIN.search(span):\n",
     "        if line and (ABSTAIN.search(span) or SOURCE_ABSTAIN.search(span)):\n"),
    # 2. answer_span skips a 'match' that is the citation line
    ("    hits = ANS_LINE.findall(text)\n    if hits:\n",
     "    hits = [h for h in ANS_LINE.findall(text) if not CITATION_START.match(h)]\n    if hits:\n"),
    # 2b. the text read without an answer line drops its citation lines
    ('    return text, "fallback"\n', '    return CITATION_LINE.sub(" ", text).strip(), "fallback"\n'),
    ('        span, method = THINK.sub(" ", output or "").strip(), "fallback"\n',
     '        span, method = CITATION_LINE.sub(" ", THINK.sub(" ", output or "")).strip(), "fallback"\n'),
    # version name
    ('GRADER_CODE_VERSION = "1.3.5"\n', 'GRADER_CODE_VERSION = "1.4.0"\n'),
)
_DEFS = ("\n# grader 1.4.0 (DR9; vnsoc.grade_dr9)\n"
         f"SOURCE_ABSTAIN = re.compile(r'''{SOURCE_ABSTAIN_PATTERN}''', re.I)\n"
         "CITATION_START = re.compile(r'[\\W_]*(?:SOURCE|NGUỒN|NGUON)\\b', re.I)\n"
         "CITATION_LINE = re.compile(r'^[\\W_]*(?:SOURCE|NGUỒN|NGUON)\\b.*$', re.I | re.M)\n")


def _source() -> str:
    s = _SRC.read_bytes().decode("utf-8").replace("\r\n", "\n")
    for old, new in _PATCHES:
        n = s.count(old)
        if n != 1:
            raise RuntimeError(f"grade_dr9: patch target found {n} times, expected once: {old.strip()[:60]!r}")
        s = s.replace(old, new)
    anchor = "ANS_LINE = re.compile("
    i = s.index(anchor)
    return s[:i] + _DEFS.lstrip("\n") + s[i:]


def _load():
    name = "vnsoc._grade_1_4_0"
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_loader(name, loader=None, origin=str(_SRC))
    mod = importlib.util.module_from_spec(spec)                 # type: ignore[arg-type]
    mod.__file__ = str(_SRC)
    sys.modules[name] = mod
    exec(compile(_source(), f"{_SRC} (grader 1.4.0)", "exec"), mod.__dict__)
    return mod


_m = _load()
grade_short = _m.grade_short
grade_mcq = _m.grade_mcq
answer_span = _m.answer_span
Grade = _m.Grade
SOURCE_ABSTAIN = _m.SOURCE_ABSTAIN
CITATION_START = _m.CITATION_START
CITATION_LINE = _m.CITATION_LINE
