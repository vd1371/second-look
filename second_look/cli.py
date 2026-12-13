import argparse
import importlib.resources as resources
from pathlib import Path

import yaml
from dotenv import find_dotenv, load_dotenv

from .orchestrator import run_pipeline

_REPO_ROOT = Path(__file__).resolve().parents[1]


def load_dotenv_files() -> None:
    """Load `.env` from the repo root and from cwd (without overriding exports)."""
    load_dotenv(_REPO_ROOT / ".env")
    load_dotenv(find_dotenv(usecwd=True))


def load_config():
    config_resource = resources.files("second_look").joinpath("config/pipeline.yaml")
    with config_resource.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def main():
    parser = argparse.ArgumentParser(
        prog="second-look",
        description="Replicate a quant finance paper with a multi-agent pipeline.",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    run_p = sub.add_parser("run", help="run the agent pipeline on a paper directory")
    run_p.add_argument("paper_dir", type=Path, help="e.g. papers/momentum-crash-2012")
    run_p.add_argument(
        "--stages",
        nargs="+",
        choices=[
            "reader",
            "feasibility",
            "data",
            "strategy",
            "backtester",
            "interpreter",
            "writer",
        ],
        help="run only these stages, in the given order",
    )
    run_p.add_argument(
        "--force",
        action="store_true",
        help="ignore checkpoints and re-run the selected stages even if they are done",
    )
    args = parser.parse_args()
    load_dotenv_files()

    config = load_config()
    run_pipeline(args.paper_dir, config, stages=args.stages, force=args.force)


if __name__ == "__main__":
    main()
