#!/usr/bin/env python3
"""Record golden, matching, and intentionally regressed traces."""

from __future__ import annotations

import os
from pathlib import Path

from agent import run_golden, run_regressed
from dprovenancekit import SQLiteTraceStore, TraceQueryDSL, traced_run
from dprovenancekit.instrument import TracedEvent

DB = Path(__file__).resolve().parent / "demo-traces.sqlite"


def main() -> None:
    for stale in (DB, Path(str(DB) + "-shm"), Path(str(DB) + "-wal")):
        if stale.exists():
            stale.unlink()

    with SQLiteTraceStore(TracedEvent, str(DB)) as store:
        with traced_run(store, context_id="golden"):
            out_g = run_golden()
        with traced_run(store, context_id="candidate"):
            out_c = run_golden()
        with traced_run(store, context_id="regressed"):
            out_r = run_regressed()
        store.flush()
        runs = {r.context_id: r.run_id for r in store.query_runs(TraceQueryDSL())}

    if not (out_g == out_c == out_r):
        raise SystemExit(f"demo broken: outputs diverged {out_g!r} {out_c!r} {out_r!r}")

    if set(runs) != {"golden", "candidate", "regressed"}:
        raise SystemExit(f"expected three contexts, got {runs}")

    github_env = os.environ.get("GITHUB_ENV")
    if github_env:
        with open(github_env, "a", encoding="utf-8") as fh:
            fh.write(f"GOLDEN_RUN_ID={runs['golden']}\n")
            fh.write(f"CANDIDATE_RUN_ID={runs['candidate']}\n")
            fh.write(f"REGRESSED_RUN_ID={runs['regressed']}\n")

    print(
        f"same answer={out_g!r} golden={runs['golden']} "
        f"candidate={runs['candidate']} regressed={runs['regressed']}"
    )


if __name__ == "__main__":
    main()
