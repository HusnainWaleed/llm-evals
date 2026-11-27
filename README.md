# LLM Evals

Personal learning lab by Husnain Waleed.

## Current milestone

An evaluation harness for saved outputs with per-case keyword, citation and abstention checks. Failing cases produce exit code 1; invalid input produces exit code 2. The tiny synthetic dataset demonstrates the harness, not model accuracy. Keyword checks do not prove factual correctness.

## Run the demonstration

Python 3.12+. Run from this repository's root. No API key is required.

```sh
python -m venv .venv
# Windows PowerShell: .venv/Scripts/Activate.ps1
# Linux/macOS: source .venv/bin/activate
python -m unittest discover -s tests -v
python -m src.evaluate examples/cases.jsonl examples/predictions.jsonl
```

## Next milestone

Collect reviewed real failures, expand the rubric, integrate RAG/agent traces and calibrate human/model judgments. See [human review rubric](docs/review.md).

## Structure

- `src/`: implementation
- `tests/`: behavior and failure checks
- `examples/`: synthetic demonstration inputs
- `docs/`: design decisions, roadmap and demonstration notes
- `.github/workflows/`: CI

Learning reference: https://hamel.dev/blog/posts/evals/

See [demonstration notes](docs/demo.md), [decisions](docs/decisions.md), [roadmap](docs/roadmap.md) and [provenance](CONTRIBUTING.md). Commit and push each tested milestone during active development. Scheduled future work is not configured.
