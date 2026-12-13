# Interpreter Agent

Stage 5 of the pipeline. Reads the backtest report and writes a thorough
interpretation comparing the replication results to the paper's claims.

## Inputs

- `papers/<slug>/01_summary.md`
- `papers/<slug>/02_feasibility.md`
- `papers/<slug>/04_backtest_report.md`

## Outputs

- `papers/<slug>/05_interpretation.md`

## Run alone

```bash
second-look run papers/<slug> --stages interpreter
```
