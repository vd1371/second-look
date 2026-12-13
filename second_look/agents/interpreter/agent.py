"""Stage 5: interpret results against the paper's claims."""

from ...llm import call_llm
from ..base import BaseAgent


class InterpreterAgent(BaseAgent):
    name = "interpreter"

    def __init__(self, paper_dir, config):
        super().__init__(paper_dir, config)
        self.system_prompt = self.load_instructions()

    def run(self) -> str:
        interpretation = call_llm(
            self.system_prompt,
            f"# Paper summary\n\n{self.read_artifact('summary')}\n\n"
            f"# Feasibility report\n\n{self.read_artifact('feasibility')}\n\n"
            f"# Backtest report\n\n{self.read_artifact('backtest_report')}\n\n"
            "Write the interpretation now.",
        )
        path = self.write_artifact("interpretation", interpretation)
        return f"interpretation written to {path.name}"
