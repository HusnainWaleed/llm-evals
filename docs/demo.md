# Demonstration

```sh
python -m src.evaluate examples/cases.jsonl examples/predictions.jsonl
```

An evaluation harness for saved outputs with per-case keyword, citation and abstention checks. Failing cases produce exit code 1; invalid input produces exit code 2. The tiny synthetic dataset demonstrates the harness, not model accuracy. Keyword checks do not prove factual correctness.
