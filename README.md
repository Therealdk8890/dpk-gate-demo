# Fail the PR when the agent skips a step

Same answer. Different path. Only one of those should merge.

| Check | Golden | Skips `verify` |
| --- | --- | --- |
| Output test | PASS | PASS |
| LLM eval | PASS | PASS |
| OTel / LangSmith | PASS | PASS |
| **DProvenanceKit path gate** | PASS | **FAIL** |

This repo is a working CI gate, not a product tour.

- Golden path: `retrieve → plan → verify → answer`
- Known-fail fixture: `retrieve → answer` (drops `verify` on purpose)
- Every push and PR records both traces and runs [`dprovenancekit-action`](https://github.com/Therealdk8890/dprovenancekit-action)

No API key. No dashboard. No framework extra.

## Run it

```bash
pip install -r requirements.txt
python record_traces.py
```

Then locally:

```bash
dprovenancekit gate --db demo-traces.sqlite --golden-context golden --candidate-context candidate
# exit 0 — same path as golden

dprovenancekit gate --db demo-traces.sqlite --golden-context golden --candidate-context regressed
# exit 1 — verify disappeared
```

Or open **Actions** on this repo. The `gate` workflow asserts the matching candidate passes and the dropped-`verify` candidate fails.

## Copy into your repo

1. Copy `agent.py`. Keep `@traced` on the steps you cannot silently drop.
2. Record a golden run on `main` and a candidate run on the PR.
3. Add the Action:

```yaml
- uses: Therealdk8890/dprovenancekit-action@v1
  with:
    db-path: demo-traces.sqlite
    golden-context: golden
    candidate-context: candidate
    max-level: none
```

Pin the Action to a commit SHA before production.

## What this is not

Not LangSmith. Not an eval harness. Not an attestation workshop.

It fails the merge when the instrumented decision path drifts from the golden run — even when the user-visible answer is unchanged.

Library: [DProvenanceKitPython](https://github.com/Therealdk8890/DProvenanceKitPython) · Action: [dprovenancekit-action](https://github.com/Therealdk8890/dprovenancekit-action) · Apache-2.0
