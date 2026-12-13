"""Stage 2: decide whether the paper's strategy can realistically be replicated."""

import re

from ...llm import call_llm
from ..base import BaseAgent

DATA_SOURCE_RE = re.compile(
    r"data_source:\s*(yahoo|french|alternative)", re.IGNORECASE
)


def feasibility_data_source(paper_dir):
    """Return the machine-readable data verdict from the feasibility report.

    Reads the ``data_source:`` marker from the **last non-empty line** of
    ``02_feasibility.md`` (the instructions require it there) and returns
    ``"yahoo"``, ``"french"``, ``"alternative"``, or ``"unknown"``. Prose
    mentions of the marker earlier in the report are ignored.
    """
    path = paper_dir / "02_feasibility.md"
    if not path.exists():
        return "unknown"
    lines = [line.strip() for line in path.read_text(encoding="utf-8").splitlines()]
    last = next((line for line in reversed(lines) if line), "")
    match = DATA_SOURCE_RE.search(last)
    return match.group(1).lower() if match else "unknown"


class FeasibilityAgent(BaseAgent):
    name = "feasibility"

    def __init__(self, paper_dir, config):
        super().__init__(paper_dir, config)
        self.system_prompt = self.load_instructions()

    def run(self) -> str:
        summary = self.read_artifact("summary")
        paper_text = self.read_artifact("paper_text")
        limit = int(self.config.get("paper_text_limit", 60000))
        report = call_llm(
            self.system_prompt,
            f"# Paper summary\n\n{summary}\n\n"
            f"# Excerpt of full paper\n\n{paper_text[:limit]}\n\n"
            "Write the feasibility report now.",
        )
        path = self.write_artifact("feasibility", report)
        if not DATA_SOURCE_RE.search(report):
            raise RuntimeError(
                "feasibility report is missing the required final line "
                "'data_source: yahoo', 'data_source: french', or "
                "'data_source: alternative'"
            )
        return f"feasibility report written to {path.name}"
