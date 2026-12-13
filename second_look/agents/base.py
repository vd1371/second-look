"""Base class shared by every agent in the pipeline."""

from pathlib import Path

from ..logging_setup import bind_folder_logger, log_dir_for_paper
from ..paths import artifact_path


class BaseAgent:
    """An agent reads inputs from the paper directory and writes one artifact.

    Each agent lives in its own folder under `second_look/agents/<name>/` with:
    - `instructions.md` — the agent's system prompt (single source of truth)
    - `README.md` — what it does, its inputs and outputs
    - `agent.py` — how it runs

    Subclasses set `name` and implement `run`, which returns a short
    human-readable summary of what it produced.
    """

    name = "base"

    def __init__(self, paper_dir: Path, config: dict):
        self.paper_dir = paper_dir
        self.config = config
        self.log = bind_folder_logger(
            log_dir_for_paper(paper_dir, self.name), self.name
        )

    def artifact(self, key: str) -> Path:
        return artifact_path(self.paper_dir, key)

    def read_artifact(self, key: str) -> str:
        path = self.artifact(key)
        if not path.exists():
            raise FileNotFoundError(
                f"{self.name} agent expected artifact {path} but it does not exist. "
                "Run the earlier pipeline stages first."
            )
        return path.read_text(encoding="utf-8")

    def write_artifact(self, key: str, content: str) -> Path:
        path = self.artifact(key)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return path

    def load_instructions(self) -> str:
        instructions = Path(__file__).resolve().parent / self.name / "instructions.md"
        return instructions.read_text(encoding="utf-8")

    def run(self) -> str:  # pragma: no cover - interface
        raise NotImplementedError
