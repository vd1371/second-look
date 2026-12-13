# second-look

Multi-agent platform for replicating quant finance papers. Seven agents run in
sequence: **reader** (summarize the paper), **feasibility** (can it be
replicated with Yahoo Finance daily OHLC data?), **data** (generate and run a
script that downloads the required tickers from Yahoo Finance), **strategy**
(write and run a script producing daily returns),
**backtester** (score returns with a fixed, pre-defined backtest),
**interpreter** (compare results to the paper's claims), and **writer**
(assemble a 5-page LaTeX report).

## Quick start

```bash
# with uv (recommended)
uv sync
cp .env.example .env          # add your ZAI_API_KEY (Zhipu / Z.ai)

# or: pip install -e .

# 1. Create a paper folder and add the paper PDF
mkdir -p papers/momentum-crash-2012/data
cp ~/Downloads/momentum_crash.pdf papers/momentum-crash-2012/paper.pdf

# 2. Run the full pipeline
second-look run papers/momentum-crash-2012

# or run one stage at a time
second-look run papers/momentum-crash-2012 --stages reader feasibility
```

Market data is fetched automatically: the feasibility agent decides whether the
paper can be replicated with Yahoo Finance daily adjusted OHLC, names the
tickers and date range, and the data stage generates and runs a download script
into `data/`. If the paper needs data Yahoo cannot provide
(`data_source: alternative` in `02_feasibility.md`), the pipeline stops before
downloading anything and tells you what is missing. You can still drop your own
CSVs (with a `date` column) into `papers/<slug>/data/` and run the later stages.

For portfolio-sort papers the feasibility agent may instead select
`data_source: french`, which downloads the Kenneth French Data Library files
(e.g. momentum deciles and FF factors) — the near-full US cross-section with
long history, preferred over a survivorship-biased Yahoo proxy universe.

Results land in `papers/<slug>/` — see `papers/README.md` for the layout.

## Checkpointing

Every completed stage records a manifest in `papers/<slug>/.checkpoints/`
containing SHA-256 hashes of its inputs, outputs, agent instructions, and the
config keys that affect it. Reruns skip any stage whose checkpoint still
matches, so `second-look run papers/<slug>` after a crash or a failed later
stage costs zero LLM tokens for the stages already done. A stage reruns
automatically (only) when one of its inputs changed, an artifact was edited,
its prompt/instructions were tuned, or its config keys changed. Use
`--force` to ignore checkpoints and re-run unconditionally, or delete the
`.checkpoints/` folder to start over.

## Development

```bash
uv run ruff check .      # lint
uv run ruff format .     # format
uv run pyright           # type check
uv run pytest            # tests (when present)
```

## Requirements

- Python 3.10+ (3.12 pinned in `.python-version` for local uv) and a Zhipu / Z.ai API key (`ZAI_API_KEY`, GLM-backed agents)
- `pdflatex` (optional) for the writer agent to compile `report.pdf`

## Design notes

- The backtest is **deterministic code** (`second_look/backtesting/`),
  not an agent, so every paper is scored identically.
- Each agent writes one artifact file, so you can rerun any stage without
  redoing the previous ones (`--stages`).
- Each agent is a self-contained folder in `second_look/agents/<name>/`:
  `instructions.md` (the agent's system prompt — tune it there), `README.md`
  (inputs, outputs, how to run), and `agent.py` (the code).
