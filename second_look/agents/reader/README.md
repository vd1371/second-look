# Reader Agent

Stage 1 of the pipeline. Extracts text from `paper.pdf` and produces a
structured, implementation-ready summary of the paper.

## Inputs

- `papers/<slug>/paper.pdf` (you provide)

## Outputs

- `papers/<slug>/extracted_paper.txt` — raw PDF text (kept for later stages)
- `papers/<slug>/01_summary.md` — the structured summary

## Run alone

```bash
second-look run papers/<slug> --stages reader
```
