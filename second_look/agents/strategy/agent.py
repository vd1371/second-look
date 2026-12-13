"""Stage 3: have Claude write strategy.py, then execute it to get daily returns."""

import csv
import subprocess
import sys

from ...llm import call_llm, extract_code_block
from ..base import BaseAgent


class StrategyAgent(BaseAgent):
    name = "strategy"

    def __init__(self, paper_dir, config):
        super().__init__(paper_dir, config)
        self.system_prompt = self.load_instructions()

    def run(self) -> str:
        data_dir = self.paper_dir / "data"
        if not data_dir.exists() or not any(data_dir.iterdir()):
            raise FileNotFoundError(
                f"No market data found in {data_dir}. Run the data stage first "
                "(it downloads the tickers named in the feasibility report from "
                "Yahoo Finance), or place CSVs there manually. Each CSV needs a "
                "'date' column."
            )
        data_files = "\n".join(
            f"- {p.name}: columns {list(_csv_columns(p))}"
            for p in sorted(data_dir.glob("*.csv"))
        )
        prompt = (
            f"# Paper summary\n\n{self.read_artifact('summary')}\n\n"
            f"# Feasibility report\n\n{self.read_artifact('feasibility')}\n\n"
            f"# Data directory {data_dir}\n\n{data_files}\n\n"
            "Write strategy.py now."
        )
        code = extract_code_block(call_llm(self.system_prompt, prompt))
        script_path = self.write_artifact("strategy_script", code + "\n")

        result = subprocess.run(
            [sys.executable, str(script_path), str(data_dir)],
            cwd=str(self.paper_dir / "strategy"),
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            self.log.error(
                "strategy_script_failed",
                exit_code=result.returncode,
                stderr_tail=result.stderr[-4000:],
            )
            raise RuntimeError(
                f"strategy.py failed (exit {result.returncode}):\n{result.stderr[-4000:]}"
            )
        self.log.info("strategy_script_ok", stdout_tail=result.stdout[-500:])
        returns_path = self.artifact("daily_returns")
        if not returns_path.exists():
            raise RuntimeError("strategy.py ran but did not produce daily_returns.csv")
        return (
            "strategy.py written to strategy/ and executed; "
            "daily returns saved to strategy/daily_returns.csv\n"
            f"stdout tail: {result.stdout[-500:]}"
        )


def _csv_columns(path):
    with open(path, newline="", encoding="utf-8") as f:
        return next(csv.reader(f), [])
