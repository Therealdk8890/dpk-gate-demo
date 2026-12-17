"""Loan-decision agent used only to show the CI gate.

Golden path: retrieve → plan → verify → answer
Regressed path: retrieve → plan → answer  (drops only verify)

Both paths return the same user-visible string.
"""

from __future__ import annotations

from dprovenancekit import TracePriority, record_event, traced


@traced
def retrieve(query: str) -> list[str]:
    return ["policy-doc-1", "claim-evidence-2"]


@traced
def plan(docs: list[str]) -> str:
    return "retrieve-then-verify"


@traced(priority=TracePriority.CRITICAL)
def verify(claim: str, docs: list[str]) -> bool:
    return bool(docs)


@traced
def answer(claim: str) -> str:
    return f"approved:{claim}"


def prepare(claim: str) -> list[str]:
    docs = retrieve(claim)
    strategy = plan(docs)
    record_event("plan.chosen", {"strategy": strategy})
    return docs


def run_golden(claim: str = "loan-applicant-42") -> str:
    docs = prepare(claim)
    ok = verify(claim, docs)
    record_event("verify.result", {"ok": ok})
    return answer(claim)


def run_regressed(claim: str = "loan-applicant-42") -> str:
    prepare(claim)
    return answer(claim)
