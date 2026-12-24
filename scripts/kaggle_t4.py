"""Build the private code bundle and render Kaggle T4 kernels for the follow-up runs (new files only; no registered
file is read for writing).

  $PY scripts/kaggle_t4.py bundle --out <folder outside the repository> [--commit HEAD] [--user <kaggle user>]
  $PY scripts/kaggle_t4.py render-smoke --bundle <that folder> --user <kaggle user> [--max-min 40]
  $PY scripts/kaggle_t4.py render-cue --bundle <that folder> --user <kaggle user> [--mode check|run] [--max-min N]
                                      [--slug vnsoc-cue-t4] [--resume-kernel <user>/<kernel>] [--resume-dataset <id>]

`bundle` packs a fixed list of paths AS THEY ARE IN A GIT COMMIT (never the working tree, never an ignored file) into
one deterministic archive `vnsoc_bundle.tgz` with an inner SHA256SUMS, plus the `dataset-metadata.json` of a PRIVATE
Kaggle dataset. Of configs/ it packs only the files the runner and the smoke kernel read (CONFIG_FILES), and it
refuses any file that holds an e-mail address. `render-smoke` writes
kaggle/jobs/vnsoc-smoke-t4/{run.py,kernel-metadata.json}; the kernel checks the bundle against the hashes fixed in
run.py. `render-cue` does the same for the cue session (kaggle/cue_kernel.py ->
kaggle/jobs/vnsoc-cue-t4/). Its default mode `check` sends no study question. Mode `run` is refused unless, in the
bundle, the author has approved the new sentences (configs/cuespec.yaml) and the plan record
(experiments/cue/plan_filed.json) is present and passes the runner's own gate. Pushing is a separate, explicit step
(`kaggle datasets create`, `kaggle kernels push`); this script never contacts Kaggle.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import json
import os
import re
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# The config files that experiments/cue/run_cue.py and kaggle/smoke_t4.py read, and no other file of configs/:
# configs/project.yaml holds the authors' e-mail addresses and must not travel (review of 24 December 2026).
CONFIG_FILES = ["configs/cuespec.yaml", "configs/models.yaml", "configs/conditions.yaml", "configs/posctl.yaml",
                "configs/ollama/vistral-7b-chat-vnsoc.json"]
BUNDLE_PATHS = ["src/vnsoc", *CONFIG_FILES, "data/kaggle_requests/smoke.jsonl", "data/kaggle_requests/cal_v1.jsonl",
                "data/kaggle_requests/long_v1.jsonl", "kaggle/smoke_partb.py",
                "experiments/cue/inputs", "experiments/cue/run_cue.py"]        # the cue session: request files, runner
CUE_FOLDER = "experiments/cue"                       # the plan text of the cue session is one file under it
CUE_RECORD = "experiments/cue/plan_filed.json"       # written by the author only; packed when the commit has it
CUE_RUNNER = "experiments/cue/run_cue.py"
CUE_KERNEL = "kaggle/cue_kernel.py"
CUE_JOB = "vnsoc-cue-t4"
CUE_MAX_MIN = {"check": 40.0, "run": 330.0}          # default time budget of the kernel, minutes
MAX_JOB_MIN = 600.0                                  # one Kaggle job stays within 10 hours
# Nothing under these prefixes may ever enter a bundle: model outputs, raw documents, passages, state, secrets.
FORBIDDEN = ("data/runs/", "data/raw/", "data/interim/", "data/processed/", "data/frozen/", "state/", ".env",
             "review/", "manuscript/", "results/", "docs/", "prereg/")
EMAIL = re.compile(rb"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")
ARCHIVE = "vnsoc_bundle.tgz"


class BundleError(RuntimeError):
    pass


def check_paths(names: list[str], files: dict[str, bytes] | None = None) -> None:
    """Refuse paths that may not leave the laptop and, when the contents are given (`files`), any file that holds
    something shaped like an e-mail address. The message names the files, never the addresses."""
    bad = [n for n in names if n.startswith(FORBIDDEN) or n.endswith((".pdf", ".gz", ".parquet"))
           or any(part.startswith(".env") for part in n.split("/"))]
    if bad:
        raise BundleError(f"paths that may not leave the laptop: {bad[:5]}")
    mail = sorted(n for n, data in (files or {}).items() if EMAIL.search(data))
    if mail:
        raise BundleError(f"files that hold an e-mail address may not leave the laptop: {mail[:5]}")


def git(*args: str, root: Path = ROOT) -> bytes:
    r = subprocess.run(["git", "-C", str(root), *args], capture_output=True)
    if r.returncode:
        raise BundleError(f"git {' '.join(args)}: {r.stderr.decode('utf-8', 'replace')[:300]}")
    return r.stdout


def commit_files(commit: str, paths: list[str], root: Path = ROOT) -> dict[str, bytes]:
    """{repo-relative path: bytes} of `paths` in `commit` (git archive: tracked content only)."""
    raw = git("archive", "--format=tar", commit, "--", *paths, root=root)
    out = {}
    with tarfile.open(fileobj=io.BytesIO(raw)) as t:
        for m in t.getmembers():
            if m.isfile():
                out[m.name] = t.extractfile(m).read()
    check_paths(sorted(out), out)
    return out


def in_commit(commit: str, path: str, root: Path = ROOT) -> bool:
    return subprocess.run(["git", "-C", str(root), "cat-file", "-e", f"{commit}:{path}"], capture_output=True).returncode == 0


def is_file_in_commit(commit: str, path: str, root: Path = ROOT) -> bool:
    """`path` is one file (a blob) in `commit`: not a folder, not absent."""
    r = subprocess.run(["git", "-C", str(root), "cat-file", "-t", f"{commit}:{path}"], capture_output=True)
    return r.returncode == 0 and r.stdout.decode("utf-8", "replace").strip() == "blob"


def default_paths(commit: str, root: Path = ROOT) -> list[str]:
    """BUNDLE_PATHS plus, when the commit has it, the plan record of the cue session and the plan text it names. The
    plan text must be ONE FILE of the commit under experiments/cue/: a record cannot pull a folder, or a file from
    elsewhere in the repository, into the dataset."""
    paths = list(BUNDLE_PATHS)
    if in_commit(commit, CUE_RECORD, root):
        paths.append(CUE_RECORD)
        try:
            plan = json.loads(git("show", f"{commit}:{CUE_RECORD}", root=root).decode("utf-8")).get("plan")
        except (ValueError, AttributeError):
            plan = None                                  # an unreadable record is refused later, by the runner's gate
        if plan is not None:
            parts = plan.split("/") if isinstance(plan, str) else []
            if not (isinstance(plan, str) and plan.startswith(CUE_FOLDER + "/") and plan != CUE_RECORD
                    and all(x and x not in (".", "..") and "\\" not in x and ":" not in x for x in parts)):
                raise BundleError(f"{CUE_RECORD} names the plan text {str(plan)[:80]!r}: it must be one file under "
                                  f"{CUE_FOLDER}/")
            if not is_file_in_commit(commit, plan, root):
                raise BundleError(f"{CUE_RECORD} names the plan text {plan!r}, which is not a file in commit "
                                  f"{commit[:10]}")
            if not any(plan == p or plan.startswith(p + "/") for p in paths):
                paths.append(plan)
    return paths


def sums_text(files: dict[str, bytes]) -> str:
    return "".join(f"{hashlib.sha256(files[n]).hexdigest()}  {n}\n" for n in sorted(files))


def pack(files: dict[str, bytes]) -> bytes:
    """Deterministic .tgz: sorted names, fixed times, owner and mode, inner SHA256SUMS last."""
    members = dict(files)
    members["SHA256SUMS"] = sums_text(files).encode("utf-8")
    buf = io.BytesIO()
    with gzip.GzipFile(fileobj=buf, mode="wb", mtime=0) as gz, tarfile.open(fileobj=gz, mode="w", format=tarfile.PAX_FORMAT) as t:
        for name in [*sorted(files), "SHA256SUMS"]:
            info = tarfile.TarInfo(name)
            info.size, info.mtime, info.mode, info.uid, info.gid, info.uname, info.gname = len(members[name]), 0, 0o644, 0, 0, "", ""
            t.addfile(info, io.BytesIO(members[name]))
    return buf.getvalue()


def bundle(out: Path, commit: str, user: str, paths: list[str] | None = None, root: Path = ROOT) -> dict:
    out = out.resolve()
    if root.resolve() in [out, *out.parents]:
        raise BundleError("write the bundle outside the repository (drive D: is nearly full; the folder is uploaded whole)")
    sha = git("rev-parse", commit, root=root).decode().strip()
    files = commit_files(sha, paths or default_paths(sha, root), root)
    data = pack(files)
    out.mkdir(parents=True, exist_ok=True)
    extra = [p.name for p in out.iterdir() if p.name not in (ARCHIVE, "dataset-metadata.json")]
    if extra:
        raise BundleError(f"the bundle folder must hold nothing else (everything in it is uploaded): {extra[:5]}")
    (out / ARCHIVE).write_bytes(data)
    meta = {"title": "vnsoc-bundle", "id": f"{user}/vnsoc-bundle", "licenses": [{"name": "other"}],
            "description": f"vn-soc-audit code bundle, git commit {sha}"}
    (out / "dataset-metadata.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    return {"commit": sha, "files": len(files), "bytes": len(data), "bundle_sha256": hashlib.sha256(data).hexdigest(),
            "sums_sha256": hashlib.sha256(sums_text(files).encode("utf-8")).hexdigest(), "dataset": meta["id"]}


def read_bundle(folder: Path) -> dict:
    data = (folder / ARCHIVE).read_bytes()
    with tarfile.open(fileobj=io.BytesIO(data)) as t:
        sums = t.extractfile("SHA256SUMS").read()
        names = [m.name for m in t.getmembers()]
        held = {m.name: t.extractfile(m).read() for m in t.getmembers() if m.isfile()}
    check_paths(names, held)
    meta = json.loads((folder / "dataset-metadata.json").read_text(encoding="utf-8"))
    return {"bundle_sha256": hashlib.sha256(data).hexdigest(), "sums_sha256": hashlib.sha256(sums).hexdigest(),
            "dataset": meta["id"], "files": len(names) - 1,
            "commit": meta.get("description", "").rsplit(" ", 1)[-1]}


def kernel_meta(user: str, name: str, dataset: str, gpu: bool = True) -> dict:
    return {"id": f"{user}/{name}", "title": name, "code_file": "run.py", "language": "python",
            "kernel_type": "script", "is_private": True, "enable_gpu": gpu, "enable_internet": True,
            "machine_shape": "NvidiaTeslaT4" if gpu else "None", "dataset_sources": [dataset] if dataset else [],
            "kernel_sources": [], "competition_sources": [], "model_sources": []}


def render(bundle_dir: Path, user: str, commit: str, template: str, job: str, fill: dict[str, str],
           root: Path = ROOT, meta: dict | None = None, record: dict | None = None) -> Path:
    """Fill a kernel template and write kaggle/jobs/<job>/{run.py,kernel-metadata.json,bundle.json}. Refuses a
    template that is not the committed one and a bundle that was not built from `commit`."""
    info = read_bundle(bundle_dir)
    src = (root / template).read_text(encoding="utf-8").replace("\r\n", "\n")
    committed = git("show", f"{commit}:{template}", root=root).decode("utf-8").replace("\r\n", "\n")
    if committed != src:
        raise BundleError(f"{template} differs from commit {commit[:10]}: commit it, then render")
    if info["commit"] != commit:
        raise BundleError(f"the bundle was built from {info['commit'][:10]}, the kernel is stamped {commit[:10]}")
    fill = {"__SUMS_SHA256__": info["sums_sha256"], "__BUNDLE_SHA256__": info["bundle_sha256"],
            "__GIT_COMMIT__": commit, **fill}
    for k, v in fill.items():
        if src.count(f'"{k}"') != 1:
            raise BundleError(f"placeholder {k} must occur exactly once in {template}")
        src = src.replace(f'"{k}"', f'"{v}"')
    compile(src, "run.py", "exec")
    d = root / "kaggle" / "jobs" / job
    d.mkdir(parents=True, exist_ok=True)
    (d / "run.py").write_text(src, encoding="utf-8", newline="\n")
    (d / "kernel-metadata.json").write_text(json.dumps(kernel_meta(user, job, info["dataset"]) | (meta or {}), indent=1),
                                            encoding="utf-8")
    (d / "bundle.json").write_text(json.dumps(dict(info, commit=commit) | (record or {}), indent=1), encoding="utf-8")
    return d


def render_smoke(bundle_dir: Path, user: str, commit: str, max_min: float, root: Path = ROOT) -> Path:
    return render(bundle_dir, user, commit, "kaggle/smoke_t4.py", "vnsoc-smoke-t4", {"__MAX_MIN__": str(max_min)}, root)


def bundle_files(folder: Path) -> dict[str, bytes]:
    with tarfile.open(fileobj=io.BytesIO((Path(folder) / ARCHIVE).read_bytes())) as t:
        return {m.name: t.extractfile(m).read() for m in t.getmembers() if m.isfile()}


def cue_run_gate(files: dict[str, bytes], commit: str, root: Path = ROOT) -> None:
    """Refuse a study-run kernel unless the BUNDLE (the files Kaggle will get) holds the author's approval of the new
    sentences and the plan record, the record is in the bundle's commit, and the bundle's own runner passes its gate
    (`run_cue.py --gate`: approval, plan record, request files; no server, nothing sent)."""
    import yaml

    cfg = yaml.safe_load(files["configs/cuespec.yaml"].decode("utf-8"))
    if cfg.get("sentences_approved") is not True:
        raise BundleError("mode run refused: configs/cuespec.yaml in the bundle says sentences_approved is not true "
                          "(only the author approves GI, EX and EN; then commit and build the bundle again)")
    if CUE_RECORD not in files or not in_commit(commit, CUE_RECORD, root):
        raise BundleError(f"mode run refused: {CUE_RECORD} is not in commit {commit[:10]} and its bundle (only the "
                          "author files the plan and writes the record; then commit and build the bundle again)")
    with tempfile.TemporaryDirectory(prefix="vnsoc_cue_gate_") as tmp:
        for name, data in files.items():
            p = Path(tmp) / name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(data)
        env = {k: v for k, v in os.environ.items() if k not in ("VNSOC_ROOT", "CLAUDE_PROJECT_DIR", "PYTHONPATH")}
        r = subprocess.run([sys.executable, str(Path(tmp) / CUE_RUNNER), "--gate"], capture_output=True, text=True,
                           encoding="utf-8", errors="replace", env=dict(env, PYTHONUTF8="1"), cwd=tmp)
    if r.returncode:
        raise BundleError("mode run refused by the bundle's runner: "
                          + ((r.stderr or "").strip().splitlines() or ["no message"])[-1][:400])


def render_cue(bundle_dir: Path, user: str, commit: str, mode: str = "check", max_min: float | None = None,
               root: Path = ROOT, slug: str = CUE_JOB, resume_kernels: list[str] | None = None,
               resume_datasets: list[str] | None = None) -> Path:
    """Kernel of the cue session. `check` (default) sends no study question; `run` needs `cue_run_gate`. Earlier
    outputs to continue from are attached as kernel or dataset sources (the kernel copies them before it starts)."""
    if mode not in CUE_MAX_MIN:
        raise BundleError(f"mode must be one of {sorted(CUE_MAX_MIN)}")
    if not re.fullmatch(r"vnsoc-cue-[a-z0-9-]+", slug):
        raise BundleError(f"kernel name {slug!r}: must start with 'vnsoc-cue-' (lower case, digits, hyphens)")
    max_min = CUE_MAX_MIN[mode] if max_min is None else float(max_min)
    if not 10 <= max_min <= MAX_JOB_MIN:
        raise BundleError(f"--max-min {max_min}: must be between 10 and {MAX_JOB_MIN:.0f} minutes")
    files = bundle_files(bundle_dir)
    need = [CUE_RUNNER, "experiments/cue/inputs/SHA256SUMS", *CONFIG_FILES, "src/vnsoc/run/cuegate.py"]
    gone = [n for n in need if n not in files]
    if gone:
        raise BundleError(f"the bundle does not hold {gone}: build it again from a commit that has the cue runner")
    if mode == "run":
        cue_run_gate(files, commit, root)
    info = read_bundle(bundle_dir)
    meta = {"kernel_sources": list(resume_kernels or []),
            "dataset_sources": [info["dataset"], *(resume_datasets or [])]}
    return render(bundle_dir, user, commit, CUE_KERNEL, slug, {"__MAX_MIN__": str(max_min), "__MODE__": mode}, root,
                  meta=meta, record={"mode": mode, "max_min": max_min, "kernel": f"{user}/{slug}"})


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="kaggle_t4")
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("bundle")
    b.add_argument("--out", required=True)
    b.add_argument("--commit", default="HEAD")
    b.add_argument("--user", required=True)
    r = sub.add_parser("render-smoke")
    r.add_argument("--bundle", required=True)
    r.add_argument("--user", required=True)
    r.add_argument("--commit", default="HEAD")
    r.add_argument("--max-min", type=float, default=40.0)
    c = sub.add_parser("render-cue")
    c.add_argument("--bundle", required=True)
    c.add_argument("--user", required=True)
    c.add_argument("--commit", default="HEAD")
    c.add_argument("--mode", choices=sorted(CUE_MAX_MIN), default="check")
    c.add_argument("--max-min", type=float, default=None, help="default: 40 (check), 330 (run); at most 600")
    c.add_argument("--slug", default=CUE_JOB, help="kernel name (a session that continues another may need its own)")
    c.add_argument("--resume-kernel", action="append", help="<user>/<kernel> whose output holds earlier rows")
    c.add_argument("--resume-dataset", action="append", help="<user>/<dataset> that holds earlier rows")
    a = ap.parse_args(argv)
    if a.cmd == "bundle":
        print(json.dumps(bundle(Path(a.out), a.commit, a.user), indent=1))
    elif a.cmd == "render-smoke":
        sha = git("rev-parse", a.commit).decode().strip()
        print(render_smoke(Path(a.bundle), a.user, sha, a.max_min))
    else:
        sha = git("rev-parse", a.commit).decode().strip()
        print(render_cue(Path(a.bundle), a.user, sha, a.mode, a.max_min, slug=a.slug, resume_kernels=a.resume_kernel,
                         resume_datasets=a.resume_dataset))
    return 0


if __name__ == "__main__":
    sys.exit(main())
