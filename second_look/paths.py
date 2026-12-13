"""Convention for where every artifact lives inside a paper directory."""

from pathlib import Path

ARTIFACTS = {
    "paper_pdf": "paper.pdf",
    "paper_text": "extracted_paper.txt",
    "summary": "01_summary.md",
    "feasibility": "02_feasibility.md",
    "strategy_dir": "strategy",
    "fetch_script": "strategy/fetch_data.py",
    "strategy_script": "strategy/strategy.py",
    "daily_returns": "strategy/daily_returns.csv",
    "backtest_report": "04_backtest_report.md",
    "backtest_metrics": "backtest_metrics.json",
    "backtest_equity_curve": "equity_curve.csv",
    "backtest_rolling_risk": "rolling_risk.csv",
    "backtest_stress_tests": "stress_tests.json",
    "backtest_figures_dir": "report/figures/backtest",
    "interpretation": "05_interpretation.md",
    "report_dir": "report",
    "report_tex": "report/report.tex",
}


def artifact_path(paper_dir: Path, key: str) -> Path:
    return paper_dir / ARTIFACTS[key]
