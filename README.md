# Fail the PR when the agent skips a step

[Two versions of a loan agent](agent.py) both return `approved:loan-applicant-42`.
One skips only `verify`. [The recorder](record_traces.py) checks
that the answers match, then the gate compares the recorded steps.

| Run | Instrumented steps | Answer matches | Path gate |
| --- | --- | --- | --- |
| `candidate` | retrieve → plan → verify → answer | Yes | Pass |
| `regressed` | retrieve → plan → answer | Yes | Fail (high) |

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

Compare both runs against the same baseline.

```bash
dprovenancekit gate --db demo-traces.sqlite --golden-context golden --candidate-context candidate
# exit 0 — same path as golden

dprovenancekit gate --db demo-traces.sqlite --golden-context golden --candidate-context regressed
# exit 1 — verify disappeared
```

The second command should print a high-severity regression.

```text
REGRESSION / CRITICAL step removed: verify.start, verify.end
Regression gate: FAIL
  severity: high (strength 0.95); max allowed: none
```

The agent marks `verify` with `@traced(priority=TracePriority.CRITICAL)`.
The strict gate catches a missing structural step too. Marking verification
as critical tells the evaluator how serious that omission is.
[See the workflow runs](https://github.com/Therealdk8890/dpk-gate-demo/actions/workflows/gate.yml).

## Copy into your repo

1. Trace the steps you care about. Mark mandatory checks as critical.
2. Record a trusted run on `main` and the candidate on the PR using the same
   input. Save both in one database with distinct contexts. The demo recorder
   regenerates all three runs locally, so keep it separate from your CI baseline.
3. Run the Action on that database. Leave failure on regression enabled.

```yaml
- uses: Therealdk8890/dprovenancekit-action@v1
  with:
    db-path: demo-traces.sqlite
    golden-context: golden
    candidate-context: candidate
    fail-on-regression: "true"
    comment: "false"
    install-spec: dprovenancekit==0.7.1
```

Pin the Action to a commit SHA before production.

## Enforce the check

Make the gate job a required status check in your branch rules to block
merges. Keep answer evaluations alongside it. The gate can only compare
the steps you instrument.

Library: [DProvenanceKitPython](https://github.com/Therealdk8890/DProvenanceKitPython) · Action: [dprovenancekit-action](https://github.com/Therealdk8890/dprovenancekit-action) · Apache-2.0
