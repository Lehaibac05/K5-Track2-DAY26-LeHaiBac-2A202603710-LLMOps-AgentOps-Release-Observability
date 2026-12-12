"""Test của tôi cho release.decide_and_record (CP4)."""

import json

import pytest

from lab.release import AUDIT_FIELDS
from test_public import _run

OK = {"name": "emergency-promotion-v1", "reason": "Sales cần gấp", "ticket": "INC-1"}


def _audit(tmp_path):
    p = tmp_path / "audit.jsonl"
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()] if p.exists() else []


def test_inconclusive_pauses(tmp_path, policy):
    reg, rec = _run(tmp_path, policy, "INCONCLUSIVE")
    assert rec["action"] == "paused" and reg.labels["production"] == 1
    assert rec["production_version_after"] == 1


def test_valid_override_promotes(tmp_path, policy):
    reg, rec = _run(tmp_path, policy, "FAIL", override=OK)
    assert rec["action"] == "override-promoted" and reg.labels["production"] == 2
    assert rec["override"] == OK and rec["production_version_after"] == 2


@pytest.mark.parametrize("bad", [
    {**OK, "name": "skip-gate"},
    {**OK, "reason": ""},
    {**OK, "reason": "   "},
    {**OK, "ticket": "  "},
])
def test_invalid_override_raises_without_audit(tmp_path, policy, bad):
    with pytest.raises(ValueError):
        _run(tmp_path, policy, "FAIL", override=bad)
    assert _audit(tmp_path) == []


def test_audit_has_all_fields(tmp_path, policy):
    _, rec = _run(tmp_path, policy, "PASS")
    rows = _audit(tmp_path)
    assert len(rows) == 1 and rows[0] == rec
    assert set(AUDIT_FIELDS) <= set(rec)
    assert rec["release_id"] == "rel-test" and rec["stage"] == "production"
    assert rec["baseline_version"] == 1 and rec["baseline_digest"] == "sha256:aaaa"
    assert rec["candidate_digest"] == "sha256:bbbb" and rec["override"] is None
