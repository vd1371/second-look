# Papers

Each subdirectory is one replication run, created and filled by the pipeline:

```
papers/<slug>/
├── paper.pdf                  # you provide this
├── data/                      # data agent output: one CSV per ticker
│   │                          # (date, open, high, low, close, volume);
│   │                          # you may also provide your own CSVs here
├── extracted_paper.txt        # reader agent
├── 01_summary.md              # reader agent
├── 02_feasibility.md          # feasibility agent
├── .checkpoints/              # per-stage hash manifests (see README)
├── strategy/
│   ├── fetch_data.py          # data agent (downloads Yahoo Finance OHLCV)
│   ├── strategy.py            # strategy agent (written by the LLM)
│   └── daily_returns.csv      # produced by running strategy.py
├── backtest_metrics.json      # backtester agent
├── equity_curve.csv           # backtester agent
├── rolling_risk.csv           # backtester agent
├── stress_tests.json          # backtester agent
├── 04_backtest_report.md      # backtester agent
├── 05_interpretation.md       # interpreter agent
├── logs/                      # structlog output (run.log per stage + pipeline)
│   ├── pipeline/run.log
│   ├── reader/run.log
│   └── …                      # one folder per agent stage that ran
└── report/
    ├── figures/backtest/      # backtester PNGs for \\includegraphics
    ├── report.tex             # writer agent
    └── report.pdf             # compiled if pdflatex is installed
```

Commit `paper.pdf`, `data/`, and all generated artifacts so results are
reproducible and reviewable.
