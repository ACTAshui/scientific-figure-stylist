#!/usr/bin/env python
"""Shared browser-rendered review-index state checks."""

from __future__ import annotations

import json
from pathlib import Path


PREACCEPTANCE_STATE_FIELDS = (
    ("pending_gate_visible", True),
    ("decision_absence_visible", True),
)
ACCEPTED_STATE_FIELDS = (
    ("accepted_gate_visible", True),
    ("decision_presence_visible", True),
)
REVISION_STATE_FIELDS = (
    ("revision_gate_visible", True),
    ("decision_presence_visible", True),
)


def expected_browser_decision_state_fields(bundle: Path) -> tuple[tuple[str, bool], ...]:
    decision_path = bundle / "design_decision.json"
    if not decision_path.exists():
        return PREACCEPTANCE_STATE_FIELDS
    try:
        decision = json.loads(decision_path.read_text(encoding="utf-8"))
    except Exception:
        decision = {}
    if decision.get("decision") == "request_visual_revision" or decision.get("accepted") is False:
        return REVISION_STATE_FIELDS
    return ACCEPTED_STATE_FIELDS


def browser_decision_state_evidence(bundle: Path, browser_summary: dict) -> tuple[list[str], list[str]]:
    evidence = []
    failures = []
    for field, expected in expected_browser_decision_state_fields(bundle):
        value = browser_summary.get(field)
        token = f"browser_{field}={value}"
        evidence.append(token)
        if value is not expected:
            failures.append(token)
    return evidence, failures
