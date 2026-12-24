"""Kaggle T4 smoke test: bundle builder, kernel template and the pure helpers of the scoring check (no network)."""
import glob
import hashlib
import importlib.util
import io
import json
import math
import os
import subprocess
import sys
import tarfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def load(rel: str, name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


kt = load("scripts/kaggle_t4.py", "kaggle_t4")
pb = load("kaggle/smoke_partb.py", "smoke_partb")


def make_repo(tmp_path: Path) -> Path:
    repo = tmp_path / "repo"
    (repo / "src" / "vnsoc").mkdir(parents=True)
    (repo / "src" / "vnsoc" / "a.py").write_text("x = 1\n", encoding="utf-8")
    (repo / "data" / "runs").mkdir(parents=True)
    (repo / "data" / "runs" / "answers.jsonl").write_text("{}\n", encoding="utf-8")
    for cmd in (["init", "-q"], ["add", "-A"],
                ["-c", "user.name=t", "-c", "user.email=t@example.org", "commit", "-q", "-m", "x"]):
        subprocess.run(["git", "-C", str(repo), *cmd], check=True, capture_output=True)
    return repo


def test_bundle_is_deterministic_and_checks_itself(tmp_path):
    repo = make_repo(tmp_path)
    a = kt.bundle(tmp_path / "b1", "HEAD", "someone", ["src/vnsoc"], root=repo)
    b = kt.bundle(tmp_path / "b2", "HEAD", "someone", ["src/vnsoc"], root=repo)
    assert a["bundle_sha256"] == b["bundle_sha256"] and a["files"] == 1
    info = kt.read_bundle(tmp_path / "b1")
    assert info["sums_sha256"] == a["sums_sha256"] and info["dataset"] == "someone/vnsoc-bundle"
    assert info["commit"] == a["commit"] and len(info["commit"]) == 40
    with tarfile.open(fileobj=io.BytesIO((tmp_path / "b1" / kt.ARCHIVE).read_bytes())) as t:
        assert sorted(t.getnames()) == ["SHA256SUMS", "src/vnsoc/a.py"]


def test_bundle_refuses_outputs_and_repo_folder(tmp_path):
    repo = make_repo(tmp_path)
    with pytest.raises(kt.BundleError):
        kt.bundle(tmp_path / "b", "HEAD", "someone", ["data/runs"], root=repo)
    with pytest.raises(kt.BundleError):
        kt.bundle(repo / "out", "HEAD", "someone", ["src/vnsoc"], root=repo)
    with pytest.raises(kt.BundleError):
        kt.check_paths(["src/vnsoc/a.py", "configs/.env.local"])
    (tmp_path / "c").mkdir()
    (tmp_path / "c" / "notes.txt").write_text("x", encoding="utf-8")
    with pytest.raises(kt.BundleError):
        kt.bundle(tmp_path / "c", "HEAD", "someone", ["src/vnsoc"], root=repo)


def test_working_tree_changes_do_not_enter_the_bundle(tmp_path):
    repo = make_repo(tmp_path)
    a = kt.bundle(tmp_path / "b1", "HEAD", "someone", ["src/vnsoc"], root=repo)
    (repo / "src" / "vnsoc" / "a.py").write_text("x = 2\n", encoding="utf-8")
    (repo / "src" / "vnsoc" / "new.py").write_text("y = 1\n", encoding="utf-8")
    b = kt.bundle(tmp_path / "b2", "HEAD", "someone", ["src/vnsoc"], root=repo)
    assert a["bundle_sha256"] == b["bundle_sha256"]


def test_kernel_metadata_is_private_t4():
    m = kt.kernel_meta("someone", "vnsoc-smoke-t4", "someone/vnsoc-bundle")
    assert m["is_private"] is True and m["machine_shape"] == "NvidiaTeslaT4" and m["kernel_type"] == "script"
    assert m["dataset_sources"] == ["someone/vnsoc-bundle"] and m["id"] == "someone/vnsoc-smoke-t4"


def test_kernel_template_compiles_and_has_each_placeholder_once():
    src = (ROOT / "kaggle" / "smoke_t4.py").read_text(encoding="utf-8")
    compile(src, "smoke_t4.py", "exec")
    for k in ("__SUMS_SHA256__", "__BUNDLE_SHA256__", "__GIT_COMMIT__", "__MAX_MIN__"):
        assert src.count(f'"{k}"') == 1
    # the kernel must not write answer text under /kaggle/working: only the report and env files go there
    assert src.count("OUT /") == 3 and "print(text" not in src


def test_non_study_inputs_are_well_formed():
    smoke = {json.loads(ln)["messages"][0]["content"].split("\n")[0]
             for ln in (ROOT / "data/kaggle_requests/smoke.jsonl").read_text(encoding="utf-8").splitlines() if ln.strip()}
    cal = [json.loads(ln) for ln in (ROOT / "data/kaggle_requests/cal_v1.jsonl").read_text(encoding="utf-8").splitlines()]
    assert len(cal) == 30 and len({c["cal_id"] for c in cal}) == 30
    for c in cal:
        vals = [c["truth"], *c["neighbours"]]
        assert len(set(vals)) == 5 and c["question"] not in smoke and c["content"].startswith(c["question"] + "\n")
        assert all(float(v.replace(",", ".")) < 1000 for v in vals)
    longs = [json.loads(ln) for ln in (ROOT / "data/kaggle_requests/long_v1.jsonl").read_text(encoding="utf-8").splitlines()]
    assert len(longs) == 10
    frozen = (ROOT / "data/frozen/questions_v1.jsonl")
    if frozen.exists():                       # no smoke, CAL or long prompt may be a study question
        text = frozen.read_text(encoding="utf-8")
        mine = sorted(smoke) + [c["question"] for c in cal] + [x["content"] for x in longs]
        assert len(mine) == 60 and not any(json.dumps(q, ensure_ascii=False)[1:-1] in text for q in mine)


def test_partb_helpers():
    assert pb.common_prefix([1, 2, 3], [1, 2, 4, 5]) == 2 and pb.common_prefix([], [1]) == 0
    assert pb.forms("7") == ["7"] and pb.forms("2,54") == ["2,54", "2.54"] and pb.forms("2.54") == ["2,54", "2.54"]
    assert pb.rank_of_truth({"7": -1.0, "6": -2.0, "8": -3.0}, "7") == 1
    assert pb.rank_of_truth({"7": -2.0, "6": -2.0, "8": -3.0}, "7") == 2          # a tie counts against the truth
    assert math.isclose(pb.logsumexp([math.log(0.2), math.log(0.3)]), math.log(0.5))
    lp = pb.log_softmax([0.0, 0.0, 0.0, 0.0])
    assert math.isclose(float(lp[0]), math.log(0.25))
    assert pb.NUM_FIRST.match(b" 7") and pb.NUM_FIRST.match(b"12") and not pb.NUM_FIRST.match(b"  7")
    assert pb.DIGIT_FIRST.match(b"0") and not pb.DIGIT_FIRST.match(b" 0")


class FakeLlama:
    """A 12-piece model whose next-token logits depend only on the previous token (so every row can be checked)."""
    PIECES = [b"<s>", b"Q", b":", b" 7", b" 6", b"0", b"x", b" ", b"7", b"6", b"\n", b"A"]

    def __init__(self, logits_all=True):
        import numpy as np
        self.np = np
        self.logits_all = logits_all
        self.scores = np.zeros((64, len(self.PIECES)), dtype=np.float32)
        self.n_tokens = 0
        rng = np.random.default_rng(0)
        self.table = rng.normal(size=(len(self.PIECES), len(self.PIECES))).astype(np.float32)
        self.table[2, 3] = 5.0                 # after ':' the piece ' 7' is by far the most likely

    def n_vocab(self):
        return len(self.PIECES)

    def tokenize(self, b, add_bos=False, special=True):
        out, i = ([0] if add_bos else []), 0
        while i < len(b):
            for k in sorted(range(1, len(self.PIECES)), key=lambda k: -len(self.PIECES[k])):
                if b.startswith(self.PIECES[k], i):
                    out.append(k)
                    i += len(self.PIECES[k])
                    break
            else:
                raise ValueError(b[i:])
        return out

    def reset(self):
        self.n_tokens = 0

    def eval(self, ids):
        for t in ids:
            self.scores[self.n_tokens] = self.table[t]
            self.n_tokens += 1
        if not self.logits_all:                # keep only the last row, like a build without logits_all
            last = self.scores[self.n_tokens - 1].copy()
            self.scores[: self.n_tokens - 1] = 0
            self.scores[self.n_tokens - 1] = last


@pytest.mark.parametrize("logits_all", [True, False])
def test_scorer_matches_a_direct_computation(logits_all):
    np = pytest.importorskip("numpy")
    llm = FakeLlama(logits_all)
    sc = pb.Scorer(llm, add_bos=False)
    masks = {"num": np.array([bool(pb.NUM_FIRST.match(p)) for p in llm.PIECES]),
             "digit": np.array([bool(pb.DIGIT_FIRST.match(p)) for p in llm.PIECES])}
    d = sc.score("Q:", " 70", masks)                        # tokens: Q : ' 7' '0'
    lp = [pb.log_softmax(llm.table[t]) for t in range(len(llm.PIECES))]
    want = float(lp[2][3] + lp[3][5])
    assert math.isclose(d["sum"], want, rel_tol=1e-6) and d["n_tokens"] == 2 and d["merged"] is False
    assert math.isclose(d["p_num_first"], float(np.exp(lp[2][masks["num"]]).sum()), rel_tol=1e-6)
    assert math.isclose(d["p_digit_next"], float(np.exp(lp[5][masks["digit"]]).sum()), rel_tol=1e-6)
    assert sc.incremental is (not logits_all)
    assert d["sum"] > sc.score("Q:", " 60", masks)["sum"]   # the planted preference is recovered


class RealShape(FakeLlama):
    """Shaped like the three real vocabularies: the space before a number is its own token, digits are single tokens."""
    PIECES = [b"<s>", b"Q", b":", b" ", b"7", b"6", b"0", b"x", b"\n", b"A"]

    def __init__(self):
        super().__init__(True)
        self.table[:] = -20.0
        self.table[2, 3] = 10.0                                   # ':' -> ' '
        self.table[3, 4], self.table[3, 5] = 10.0, 8.0            # ' ' -> '7' (likely) or '6'


def test_p_num_first_counts_the_space_then_digit_path():
    np = pytest.importorskip("numpy")
    llm = RealShape()
    masks = {"num": np.array([bool(pb.NUM_FIRST.match(p)) for p in llm.PIECES]),
             "digit": np.array([bool(pb.DIGIT_FIRST.match(p)) for p in llm.PIECES]),
             "blank": np.array([p == b" " for p in llm.PIECES])}
    d = pb.Scorer(llm, False).score("Q:", " 7", masks)
    assert d["n_tokens"] == 2 and d["p_num_first"] > 0.99          # about 0 when only the first row is summed


def test_byte_index_prefers_the_normal_piece_and_drops_empty_ones():
    pieces = [b"", b" ", b"7", b"ab", b" ", b"7", b""]             # ids 1 and 2 stand for byte-fallback tokens
    assert pb.byte_index(pieces, [False, True, True, False, False, False, False]) == {b" ": 4, b"7": 5, b"ab": 3}


def test_render_refuses_a_kernel_that_is_not_the_committed_one(tmp_path):
    repo = make_repo(tmp_path)
    (repo / "kaggle").mkdir()
    k = repo / "kaggle" / "smoke_t4.py"
    k.write_text('A = "__SUMS_SHA256__"\nB = "__BUNDLE_SHA256__"\nC = "__GIT_COMMIT__"\nD = "__MAX_MIN__"\n', encoding="utf-8")
    for cmd in (["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@example.org", "commit", "-q", "-m", "k"]):
        subprocess.run(["git", "-C", str(repo), *cmd], check=True, capture_output=True)
    sha = kt.git("rev-parse", "HEAD", root=repo).decode().strip()
    kt.bundle(tmp_path / "b", "HEAD", "someone", ["src/vnsoc"], root=repo)
    d = kt.render_smoke(tmp_path / "b", "someone", sha, 40.0, root=repo)
    run = (d / "run.py").read_text(encoding="utf-8")
    assert sha in run and "__" not in run and json.loads((d / "kernel-metadata.json").read_text())["is_private"] is True
    k.write_text(k.read_text(encoding="utf-8") + "E = 1\n", encoding="utf-8")
    with pytest.raises(kt.BundleError):
        kt.render_smoke(tmp_path / "b", "someone", sha, 40.0, root=repo)


# ------------------------------------------------------------------ review of the cue runner (24 December 2026)
def _commit_all(repo: Path, msg: str) -> str:
    for cmd in (["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@example.org", "commit", "-q", "-m", msg]):
        subprocess.run(["git", "-C", str(repo), *cmd], check=True, capture_output=True)
    return kt.git("rev-parse", "HEAD", root=repo).decode().strip()


def test_bundle_refuses_a_file_that_holds_an_email_address(tmp_path):
    """Finding 5: configs/project.yaml holds the authors' addresses and was packed with the whole configs/ folder."""
    repo = make_repo(tmp_path)
    (repo / "configs").mkdir()
    (repo / "configs" / "project.yaml").write_text("authors:\n  - email: someone@example.org\n", encoding="utf-8")
    (repo / "configs" / "models.yaml").write_text("local_engine: {}\n", encoding="utf-8")
    _commit_all(repo, "configs")
    with pytest.raises(kt.BundleError) as e:
        kt.bundle(tmp_path / "b", "HEAD", "someone", ["src/vnsoc", "configs"], root=repo)
    assert "files that hold an e-mail address may not leave the laptop: ['configs/project.yaml']" in str(e.value)
    assert "someone@example.org" not in str(e.value) and not (tmp_path / "b").exists()      # nothing was written
    a = kt.bundle(tmp_path / "b", "HEAD", "someone", ["src/vnsoc", "configs/models.yaml"], root=repo)
    assert a["files"] == 2 and sorted(kt.bundle_files(tmp_path / "b")) == ["SHA256SUMS", "configs/models.yaml",
                                                                         "src/vnsoc/a.py"]
    # an archive that holds such a file is refused when it is read, so no kernel can be rendered on it
    old = tmp_path / "old"
    old.mkdir()
    (old / kt.ARCHIVE).write_bytes(kt.pack({"src/vnsoc/a.py": b"x = 1\n", "notes.md": b"write to someone@example.org\n"}))
    (old / "dataset-metadata.json").write_text(json.dumps({"id": "someone/vnsoc-bundle", "description": "x"}), encoding="utf-8")
    with pytest.raises(kt.BundleError, match=r"e-mail address may not leave the laptop: \['notes.md'\]"):
        kt.read_bundle(old)


def test_bundle_paths_name_the_config_files_that_are_read_and_never_the_folder():
    import yaml

    conf = [p for p in kt.BUNDLE_PATHS if p.split("/")[0] == "configs"]
    assert conf == kt.CONFIG_FILES and "configs" not in conf and "configs/project.yaml" not in conf
    assert all((ROOT / p).is_file() for p in conf)
    # what the smoke kernel reads of configs/: models.yaml and the spec of every tag built with /api/create
    pins = yaml.safe_load((ROOT / "configs" / "models.yaml").read_text(encoding="utf-8"))["local_engine"]["pins"]
    assert {"configs/models.yaml"} | {p["create_from"] for p in pins.values() if p.get("create_from")} <= set(conf)
    src = (ROOT / "kaggle" / "smoke_t4.py").read_text(encoding="utf-8")
    assert src.count('BUNDLE / "configs"') == 1 and 'BUNDLE / "configs" / "models.yaml"' in src
    assert "configs" not in (ROOT / "kaggle" / "smoke_partb.py").read_text(encoding="utf-8")
    assert kt.FORBIDDEN[-2:] == ("docs/", "prereg/")
    for p in ("docs/HANDOFF.md", "prereg/addenda/a.md"):
        with pytest.raises(kt.BundleError, match="may not leave the laptop"):
            kt.check_paths([p])


def test_the_tracked_files_of_the_bundle_paths_hold_no_email_address():
    """The bundle of the repository's own HEAD passes the rule (git archive of the tracked files; nothing is written)."""
    files = kt.commit_files("HEAD", kt.BUNDLE_PATHS, ROOT)
    assert len(files) > 50 and not any(kt.EMAIL.search(data) for data in files.values())
    assert {n for n in files if n.startswith("configs/")} == set(kt.CONFIG_FILES)


def test_smoke_kernel_report_names_no_kaggle_account(tmp_path, monkeypatch):
    """Finding 10: files under /kaggle/input are named by their last two parts; the folders above them carry the name
    of the Kaggle account."""
    src = (ROOT / "kaggle" / "smoke_t4.py").read_text(encoding="utf-8")
    for k, v in zip(("__SUMS_SHA256__", "__BUNDLE_SHA256__", "__GIT_COMMIT__", "__MAX_MIN__"),
                    ("s" * 64, "b" * 64, "c" * 40, "40.0")):
        src = src.replace(f'"{k}"', f'"{v}"')
    (tmp_path / "smoke_t4.py").write_text(src, encoding="utf-8")
    spec = importlib.util.spec_from_file_location("smoke_t4_under_test", tmp_path / "smoke_t4.py")
    K = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(K)
    assert K.short("/kaggle/input/datasets/account-of-the-author/vnsoc-bundle/vnsoc_bundle.tgz") == "vnsoc-bundle/vnsoc_bundle.tgz"
    files = {"src/vnsoc/run/engine.py": b"x = 1\n", "configs/models.yaml": b"a: 1\n"}
    home = tmp_path / "input" / "datasets" / "account-of-the-author" / "vnsoc-bundle"
    for name, data in (files | {"SHA256SUMS": kt.sums_text(files).encode("utf-8"), "notes.txt": b"x\n"}).items():
        (home / name).parent.mkdir(parents=True, exist_ok=True)
        (home / name).write_bytes(data)
    fake = str(tmp_path / "input").replace("\\", "/")

    class Glob:
        @staticmethod
        def glob(pattern, recursive=False):
            assert pattern.startswith("/kaggle/input")
            return [p.replace("\\", "/") for p in glob.glob(fake + pattern[len("/kaggle/input"):], recursive=recursive)]

    monkeypatch.setattr(K, "glob", Glob)
    monkeypatch.setattr(K, "SUMS_SHA256", hashlib.sha256(kt.sums_text(files).encode("utf-8")).hexdigest())
    monkeypatch.setattr(K, "BUNDLE", tmp_path / "bundle")
    monkeypatch.setattr(sys, "path", list(sys.path))
    monkeypatch.setenv("VNSOC_ROOT", os.environ.get("VNSOC_ROOT", ""))
    with pytest.raises(RuntimeError) as e:                   # the extra file: Kaggle changed the bundle
        K.find_bundle()
    assert "extra=['notes.txt']" in str(e.value) and "vnsoc-bundle/notes.txt" in str(e.value)
    assert "account-of-the-author" not in str(e.value)
    (home / "notes.txt").unlink()
    info = K.find_bundle()
    assert info["form"] == "unpacked" and info["sums_ok"] and info["files"] == 2
    assert info["inputs"] == ["configs/models.yaml", "run/engine.py", "vnsoc-bundle/SHA256SUMS"]
    assert "account-of-the-author" not in json.dumps(info)
