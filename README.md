# Fail the PR when the agent skips a step

[Two versions of a loan agent](agent.py) both return `approved:loan-applicant-42`.
One skips planning and verification. [The recorder](record_traces.py) checks
that the answers match, then the gate compares the recorded steps.

| Run | Instrumented steps | Answer matches | Path gate |
| --- | --- | --- | --- |
| `candidate` | retrieve → plan → verify → answer | Yes | Pass |
| `regressed` | retrieve → answer | Yes | Fail |

The [workflow](.github/workflows/gate.yml) checks both verdicts on pushes to
`main`, pull requests and manual runs. It stays green when the gate catches
the deliberate failure. No API key. No dashboard. No framework extra.

## Run it

Use Python 3.12 as in CI. Each run replaces the local `demo-traces.sqlite` fixture.

```bash
git clone https://github.com/Therealdk8890/dpk-gate-demo.git
cd dpk-gate-demo
python -m pip install -r requirements.txt
python record_traces.py
```

Then locally:

```bash
dprovenancekit gate --db demo-traces.sqlite --golden-context golden --candidate-context candidate
# exit 0 — same path as golden

dprovenancekit gate --db demo-traces.sqlite --golden-context golden --candidate-context regressed
# exit 1 — verify disappeared
```

Or open [Actions](https://github.com/Therealdk8890/dpk-gate-demo/actions/workflows/gate.yml) on this repo. The `gate` workflow asserts the matching candidate passes and the dropped-`verify` candidate fails.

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
    comment: "false"
    install-spec: dprovenancekit==0.7.1
```

Pin the Action to a commit SHA before production.

## Enforce the check

Make the gate job a required status check in your branch rules to block
merges. Keep answer evaluations alongside it. The gate can only compare
the steps you instrument.

Library: [DProvenanceKitPython](https://github.com/Therealdk8890/DProvenanceKitPython) · Action: [dprovenancekit-action](https://github.com/Therealdk8890/dprovenancekit-action) · Apache-2.0
