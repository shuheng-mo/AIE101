"""Run manifest — the unified eval protocol, written next to every run.

Every number in the article must trace back to one of these files. A run
without a manifest does not get reported.

    {
      "git": {"sha": "...", "dirty": false},
      "versions": {"mini-swe-agent": "2.4.6", "litellm": "...", "python": "3.12.x"},
      "model": {"key": "deepseek", "model_name": "deepseek/..."},
      "harness": "truncate-2k",
      "attempt": 1,
      "dataset": {"name": "princeton-nlp/SWE-Bench_Verified", "split": "test", "revision": "..."},
      "subset": {"path": "data/subset-....txt", "sha256": "...", "n": 30},
      "config_sha256": "...",           # merged config, canonical JSON
      "started_at": "2026-10-27T10:00:00+08:00"
    }
"""

from __future__ import annotations

import hashlib
import json
import platform
import subprocess
from datetime import datetime
from importlib import metadata
from pathlib import Path
from typing import Any


def git_state(cwd: Path) -> dict[str, Any]:
    """HEAD sha plus a dirty flag — a dirty tree means the numbers are not reproducible from git."""

    def _git(*args: str) -> str:
        return subprocess.run(
            ["git", *args], cwd=cwd, capture_output=True, text=True, check=True
        ).stdout.strip()

    try:
        return {"sha": _git("rev-parse", "HEAD"), "dirty": bool(_git("status", "--porcelain"))}
    except (OSError, subprocess.CalledProcessError):
        return {"sha": None, "dirty": None}


def package_versions() -> dict[str, str | None]:
    out: dict[str, str | None] = {"python": platform.python_version()}
    for pkg in ("mini-swe-agent", "litellm", "datasets"):
        try:
            out[pkg] = metadata.version(pkg)
        except metadata.PackageNotFoundError:
            out[pkg] = None
    return out


def sha256_json(obj: Any) -> str:
    """Hash of a config in canonical form, so key order and whitespace don't matter."""
    blob = json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(blob.encode()).hexdigest()


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def dataset_revision(name: str) -> str | None:
    """Commit sha of the HF dataset repo, so 'Verified' means the same 500 rows next quarter.

    Returns None offline rather than failing the run."""
    try:
        from huggingface_hub import HfApi

        return HfApi().dataset_info(name).sha
    except Exception:
        return None


def build_manifest(
    *,
    repo_root: Path,
    model_key: str,
    model_name: str,
    harness: str,
    attempt: int,
    dataset: str,
    split: str,
    subset_path: Path,
    merged_config: dict,
    resolve_revision: bool = True,
) -> dict[str, Any]:
    ids = [line for line in subset_path.read_text().splitlines() if line.strip()]
    return {
        "git": git_state(repo_root),
        "versions": package_versions(),
        "model": {"key": model_key, "model_name": model_name},
        "harness": harness,
        "attempt": attempt,
        "dataset": {
            "name": dataset,
            "split": split,
            "revision": dataset_revision(dataset) if resolve_revision else None,
        },
        "subset": {"path": str(subset_path), "sha256": sha256_file(subset_path), "n": len(ids)},
        "config_sha256": sha256_json(merged_config),
        "started_at": datetime.now().astimezone().isoformat(timespec="seconds"),
    }


def write_manifest(manifest: dict, out_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / "manifest.json"
    path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
    return path
