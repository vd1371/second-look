# Writer Agent

Stage 6 (final) of the pipeline. Assembles everything into a 5-page LaTeX
report and compiles it if `pdflatex` is available.

## Inputs

- `second_look/templates/report.tex` (packaged with the library)
- `papers/<slug>/01_summary.md`
- `papers/<slug>/02_feasibility.md`
- `papers/<slug>/04_backtest_report.md`
- `papers/<slug>/05_interpretation.md`

## Outputs

- `papers/<slug>/report/report.tex`
- `papers/<slug>/report/report.pdf` (compiled when pdflatex is installed)

## Run alone

```bash
second-look run papers/<slug> --stages writer
```
