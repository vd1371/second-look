"""Stage 1: extract text from the paper PDF and write a structured summary."""

from pypdf import PdfReader

from ...llm import call_llm
from ..base import BaseAgent


class ReaderAgent(BaseAgent):
    name = "reader"

    def __init__(self, paper_dir, config):
        super().__init__(paper_dir, config)
        self.system_prompt = self.load_instructions()

    def run(self) -> str:
        limit = int(self.config.get("paper_text_limit", 60000))
        reader = PdfReader(str(self.artifact("paper_pdf")))
        text = "\n\n".join(page.extract_text() or "" for page in reader.pages)
        self.write_artifact("paper_text", text)

        summary = call_llm(
            self.system_prompt,
            f"Here is the paper text:\n\n{text[:limit]}\n\nWrite the summary now.",
        )
        path = self.write_artifact("summary", summary)
        return f"summary written to {path.name}"
