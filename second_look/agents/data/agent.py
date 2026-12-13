"""Stage 3: generate and run a fetch script that downloads data from Yahoo Finance."""

import csv
import subprocess
import sys

from ...llm import call_llm, extract_code_block
from ..base import BaseAgent


class DataAgent(BaseAgent):
    name = "data"

    def __init__(self, paper_dir, config):
        super().__init__(paper_dir, config)
        self.system_prompt = self.load_instructions()

    def run(self) -> str:
        data_dir = self.paper_dir / "data"
        data_dir.mkdir(parents=True, exist_ok=True)
        prompt = (
            f"# Paper summary\n\n{self.read_artifact('summary')}\n\n"
            f"# Feasibility report\n\n{self.read_artifact('feasibility')}\n\n"
            f"# Data directory\n\n{data_dir}\n\n"
            "Write fetch_data.py now."
        )
        code = extract_code_block(call_llm(self.system_prompt, prompt))
        script_path = self.write_artifact("fetch_script", code + "\n")

        result = subprocess.run(
            [sys.executable, str(script_path), str(data_dir)],
            cwd=str(script_path.parent),
            capture_output=True,
            text=True,
            timeout=900,
        )
        if result.returncode != 0:
            self.log.error(
                "fetch_script_failed",
                exit_code=result.returncode,
                stderr_tail=result.stderr[-4000:],
            )
            raise RuntimeError(
                f"fetch_data.py failed (exit {result.returncode}):\n{result.stderr[-4000:]}"
            )
        self.log.info("fetch_script_ok", stdout_tail=result.stdout[-500:])

        csvs = sorted(data_dir.glob("*.csv"))
        if not csvs:
            raise RuntimeError("fetch_data.py ran but did not write any CSV files")
        for path in csvs:
            with open(path, newline="", encoding="utf-8") as f:
                columns = next(csv.reader(f), [])
            if "date" not in [c.strip().lower() for c in columns]:
                raise RuntimeError(
                    f"{path.name} has no 'date' column (columns: {columns})"
                )
        return (
            "fetch_data.py written to strategy/ and executed; "
            f"{len(csvs)} CSV file(s) downloaded to data/: "
            + ", ".join(p.name for p in csvs)
        )
