"""Build the private code bundle and render Kaggle T4 kernels for the follow-up runs (new files only; no registered
file is read for writing).

  $PY scripts/kaggle_t4.py bundle --out <folder outside the repository> [--commit HEAD] [--user <kaggle user>]
  $PY scripts/kaggle_t4.py render-smoke --bundle <that folder> --user <kaggle user> [--max-min 40]

`bundle` packs a fixed list of paths AS THEY ARE IN A GIT COMMIT (never the working tree, never an ignored file) into
one deterministic archive `vnsoc_bundle.tgz` with an inner SHA256SUMS, plus the `dataset-metadata.json` of a PRIVATE
Kaggle dataset. `render-smoke` writes kaggle/jobs/vnsoc-smoke-t4/{run.py,kernel-metadata.json}; the kernel checks the
bundle against the hashes fixed in run.py. Pushing is a separate, explicit step (`kaggle datasets create`, `kaggle
kernels push`); this script never contacts Kaggle.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import json
import subprocess
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUNDLE_PATHS = ["src/vnsoc", "configs", "data/kaggle_requests/smoke.jsonl", "data/kaggle_requests/cal_v1.jsonl",
                "data/kaggle_requests/long_v1.jsonl", "kaggle/smoke_partb.py"]
# Nothing under these prefixes may ever enter a bundle: model outputs, raw documents, passages, state, secrets.
FORBIDDEN = ("data/runs/", "data/raw/", "data/interim/", "data/processed/", "data/frozen/", "state/", ".env",
             "review/", "manuscript/", "results/")
ARCHIVE = "vnsoc_bundle.tgz"


class BundleError(RuntimeError):
    pass


def check_paths(names: list[str]) -> None:
    bad = [n for n in names if n.startswith(FORBIDDEN) or n.endswith((".pdf", ".gz", ".parquet"))
           or any(part.startswith(".env") for part in n.split("/"))]
    if bad:
        raise BundleError(f"paths that may not leave the laptop: {bad[:5]}")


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
    check_paths(sorted(out))
    return out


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
    files = commit_files(sha, paths or BUNDLE_PATHS, root)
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
    check_paths(names)
    meta = json.loads((folder / "dataset-metadata.json").read_text(encoding="utf-8"))
    return {"bundle_sha256": hashlib.sha256(data).hexdigest(), "sums_sha256": hashlib.sha256(sums).hexdigest(),
            "dataset": meta["id"], "files": len(names) - 1,
            "commit": meta.get("description", "").rsplit(" ", 1)[-1]}


def kernel_meta(user: str, name: str, dataset: str, gpu: bool = True) -> dict:
    return {"id": f"{user}/{name}", "title": name, "code_file": "run.py", "language": "python",
            "kernel_type": "script", "is_private": True, "enable_gpu": gpu, "enable_internet": True,
            "machine_shape": "NvidiaTeslaT4" if gpu else "None", "dataset_sources": [dataset] if dataset else [],
            "kernel_sources": [], "competition_sources": [], "model_sources": []}


def render_smoke(bundle_dir: Path, user: str, commit: str, max_min: float, root: Path = ROOT) -> Path:
    info = read_bundle(bundle_dir)
    src = (root / "kaggle" / "smoke_t4.py").read_text(encoding="utf-8").replace("\r\n", "\n")
    committed = git("show", f"{commit}:kaggle/smoke_t4.py", root=root).decode("utf-8").replace("\r\n", "\n")
    if committed != src:
        raise BundleError(f"kaggle/smoke_t4.py differs from commit {commit[:10]}: commit it, then render")
    if info["commit"] != commit:
        raise BundleError(f"the bundle was built from {info['commit'][:10]}, the kernel is stamped {commit[:10]}")
    fill = {"__SUMS_SHA256__": info["sums_sha256"], "__BUNDLE_SHA256__": info["bundle_sha256"],
            "__GIT_COMMIT__": commit, "__MAX_MIN__": str(max_min)}
    for k, v in fill.items():
        if src.count(f'"{k}"') != 1:
            raise BundleError(f"placeholder {k} must occur exactly once in kaggle/smoke_t4.py")
        src = src.replace(f'"{k}"', f'"{v}"')
    compile(src, "run.py", "exec")
    d = root / "kaggle" / "jobs" / "vnsoc-smoke-t4"
    d.mkdir(parents=True, exist_ok=True)
    (d / "run.py").write_text(src, encoding="utf-8", newline="\n")
    meta = kernel_meta(user, "vnsoc-smoke-t4", info["dataset"])
    (d / "kernel-metadata.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    (d / "bundle.json").write_text(json.dumps(dict(info, commit=commit), indent=1), encoding="utf-8")
    return d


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
    a = ap.parse_args(argv)
    if a.cmd == "bundle":
        print(json.dumps(bundle(Path(a.out), a.commit, a.user), indent=1))
    else:
        sha = git("rev-parse", a.commit).decode().strip()
        print(render_smoke(Path(a.bundle), a.user, sha, a.max_min))
    return 0


if __name__ == "__main__":
    sys.exit(main())
