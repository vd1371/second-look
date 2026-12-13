# Feasibility Agent

Stage 2 of the pipeline. Reads the reader agent's summary and decides whether
the paper's strategy can realistically be replicated with public data and a
simple Python backtest.

## Inputs

- `papers/<slug>/01_summary.md`
- `papers/<slug>/extracted_paper.txt`

## Outputs

- `papers/<slug>/02_feasibility.md` — verdict, data requirements, risks,
  simplifications, and a minimum viable replication plan

## Run alone

```bash
second-look run papers/<slug> --stages feasibility
```
