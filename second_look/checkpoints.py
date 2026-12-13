"""Hash-based checkpoints so completed stages are not recomputed.

Each stage records a manifest in ``<paper_dir>/.checkpoints/<stage>.json``
holding SHA-256 hashes of its inputs, outputs, agent code (instructions and
templates) and the config keys that affect it. A stage is skipped on rerun
only when every recorded hash still matches, so nothing changes costs zero
LLM tokens, while any edited input, tuned prompt, or config change invalidates
exactly the stages downstream of it.

Content hashes are used instead of timestamps, so re-running an earlier stage
that reproduces byte-identical artifacts does not invalidate later ones.
"""

import hashlib
import json
from pathlib import Path

from .paths import artifact_path

CHECKPOINT_VERSION = 1

# Artifact keys (see paths.py) each stage reads and writes, plus any input
# glob inside the paper directory and output directories to fingerprint.
STAGE_ARTIFACTS: dict[str, dict] = {
    "reader": {
        "inputs": ["paper_pdf"],
        "outputs": ["paper_text", "summary"],
    },
    "feasibility": {
        "inputs": ["paper_text"],
        "outputs": ["feasibility"],
    },
    "data": {
        "inputs": ["summary", "feasibility"],
        "outputs": ["fetch_script"],
        "output_globs": ["data/*.csv"],
    },
    "strategy": {
        "inputs": ["summary", "feasibility"],
        "input_globs": ["data/*.csv"],
        "outputs": ["strategy_script", "daily_returns"],
    },
    "backtester": {
        "inputs": ["daily_returns"],
        "outputs": [
            "backtest_report",
            "backtest_metrics",
            "backtest_equity_curve",
            "backtest_rolling_risk",
            "backtest_stress_tests",
        ],
        "output_dirs": ["backtest_figures_dir"],
    },
    "interpreter": {
        "inputs": ["summary", "feasibility", "backtest_report"],
        "outputs": ["interpretation"],
    },
    "writer": {
        "inputs": ["summary", "feasibility", "backtest_report", "interpretation"],
        "outputs": ["report_tex"],
    },
}

# Config keys whose values affect each stage's behavior or LLM output.
STAGE_CONFIG_KEYS: dict[str, list[str]] = {
    "reader": ["paper_text_limit"],
    "feasibility": ["paper_text_limit"],
    "strategy": [],
    "backtester": [],
    "data": [],
    "interpreter": [],
    "writer": ["latex_engine"],
}

# Agent files whose edits should invalidate the stage (keyed relative to the
# repository, resolved against this package).
_AGENT_CODE: dict[str, list[str]] = {
    "reader": ["agents/reader/instructions.md"],
    "feasibility": ["agents/feasibility/instructions.md"],
    "strategy": ["agents/strategy/instructions.md"],
    "backtester": [],
    "data": ["agents/data/instructions.md"],
    "interpreter": ["agents/interpreter/instructions.md"],
    "writer": ["agents/writer/instructions.md", "templates/report.tex"],
}


def checkpoint_path(paper_dir: Path, stage: str) -> Path:
    return paper_dir / ".checkpoints" / f"{stage}.json"


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _hash_files(paths: list[Path], paper_dir: Path) -> dict[str, str]:
    """Map paper-relative POSIX paths to their SHA-256 hashes."""
    hashes: dict[str, str] = {}
    for path in paths:
        if path.is_file():
            hashes[path.relative_to(paper_dir).as_posix()] = _sha256_file(path)
    return hashes


def stage_inputs(paper_dir: Path, stage: str) -> list[Path]:
    spec = STAGE_ARTIFACTS[stage]
    paths = [artifact_path(paper_dir, key) for key in spec.get("inputs", [])]
    for pattern in spec.get("input_globs", []):
        paths.extend(sorted(paper_dir.glob(pattern)))
    return paths


def stage_outputs(paper_dir: Path, stage: str) -> list[Path]:
    spec = STAGE_ARTIFACTS[stage]
    paths = [artifact_path(paper_dir, key) for key in spec.get("outputs", [])]
    for pattern in spec.get("output_globs", []):
        paths.extend(sorted(paper_dir.glob(pattern)))
    for key in spec.get("output_dirs", []):
        directory = artifact_path(paper_dir, key)
        if directory.is_dir():
            paths.extend(sorted(p for p in directory.rglob("*") if p.is_file()))
    return paths


def _code_fingerprints(stage: str) -> dict[str, str]:
    package_root = Path(__file__).resolve().parent
    hashes: dict[str, str] = {}
    for rel in _AGENT_CODE[stage]:
        path = package_root / rel
        if path.is_file():
            hashes[rel] = _sha256_file(path)
    return hashes


def _config_fingerprint(stage: str, config: dict) -> str:
    relevant = {key: config.get(key) for key in STAGE_CONFIG_KEYS[stage]}
    return hashlib.sha256(
        json.dumps(relevant, sort_keys=True).encode("utf-8")
    ).hexdigest()


def stage_is_complete(paper_dir: Path, stage: str, config: dict) -> bool:
    """True when the recorded checkpoint still matches inputs, outputs, code and config."""
    manifest_path = checkpoint_path(paper_dir, stage)
    if not manifest_path.is_file():
        return False
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return False
    if manifest.get("version") != CHECKPOINT_VERSION:
        return False
    expected_inputs = _hash_files(stage_inputs(paper_dir, stage), paper_dir)
    expected_outputs = _hash_files(stage_outputs(paper_dir, stage), paper_dir)
    return (
        manifest.get("inputs") == expected_inputs
        and manifest.get("outputs") == expected_outputs
        and manifest.get("code") == _code_fingerprints(stage)
        and manifest.get("config") == _config_fingerprint(stage, config)
    )


def record_stage(paper_dir: Path, stage: str, config: dict) -> None:
    """Write the checkpoint manifest for a successfully completed stage."""
    manifest = {
        "version": CHECKPOINT_VERSION,
        "stage": stage,
        "inputs": _hash_files(stage_inputs(paper_dir, stage), paper_dir),
        "outputs": _hash_files(stage_outputs(paper_dir, stage), paper_dir),
        "code": _code_fingerprints(stage),
        "config": _config_fingerprint(stage, config),
    }
    manifest_path = checkpoint_path(paper_dir, stage)
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )


def clear_checkpoints(paper_dir: Path) -> None:
    """Delete all checkpoint manifests for a paper (force a full rerun)."""
    checkpoints = paper_dir / ".checkpoints"
    if checkpoints.is_dir():
        for manifest in checkpoints.glob("*.json"):
            manifest.unlink()
