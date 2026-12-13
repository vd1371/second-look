"""Stage 6: assemble a 5-page LaTeX report and compile it if possible."""

import importlib.resources as resources
import shutil
import subprocess

from ...llm import call_llm, extract_code_block
from ..base import BaseAgent


class WriterAgent(BaseAgent):
    name = "writer"

    @staticmethod
    def _load_template() -> str:
        template = resources.files("second_look").joinpath("templates/report.tex")
        if not template.is_file():
            return ""
        with template.open("r", encoding="utf-8") as f:
            return f.read()

    def __init__(self, paper_dir, config):
        super().__init__(paper_dir, config)
        self.system_prompt = self.load_instructions()

    def run(self) -> str:
        template_text = self._load_template()

        tex = call_llm(
            self.system_prompt,
            f"# LaTeX template\n\n```latex\n{template_text}\n```\n\n"
            f"# Paper summary\n\n{self.read_artifact('summary')}\n\n"
            f"# Feasibility report\n\n{self.read_artifact('feasibility')}\n\n"
            f"# Backtest report\n\n{self.read_artifact('backtest_report')}\n\n"
            f"# Interpretation\n\n{self.read_artifact('interpretation')}\n\n"
            "Write the complete report.tex now.",
        ).strip()
        tex = extract_code_block(tex)
        tex_path = self.write_artifact("report_tex", tex + "\n")

        engine = self.config.get("latex_engine", "pdflatex")
        if shutil.which(engine):
            try:
                result = subprocess.run(
                    [engine, "-interaction=nonstopmode", tex_path.name],
                    cwd=str(tex_path.parent),
                    capture_output=True,
                    text=True,
                    timeout=180,
                )
                if result.returncode == 0:
                    # Second pass resolves cross-references and hyperref targets.
                    result = subprocess.run(
                        [engine, "-interaction=nonstopmode", tex_path.name],
                        cwd=str(tex_path.parent),
                        capture_output=True,
                        text=True,
                        timeout=180,
                    )
            except subprocess.TimeoutExpired:
                self.log.error("latex_compile_timeout", engine=engine)
                return (
                    f"LaTeX report written to {tex_path}; "
                    f"compilation with {engine} timed out"
                )
            if result.returncode != 0:
                self.log.error(
                    "latex_compile_failed",
                    engine=engine,
                    exit_code=result.returncode,
                    stderr_tail=result.stderr[-4000:],
                )
                return (
                    f"LaTeX report written to {tex_path}; compilation with "
                    f"{engine} failed (see agent log); compile manually to inspect"
                )
            note = f"compiled with {engine} (report.pdf in report/)"
        else:
            note = f"{engine} not found; compile {tex_path} yourself"
        return f"LaTeX report written to {tex_path}; {note}"
