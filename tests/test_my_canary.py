"""Test của tôi cho canary sticky (B1) và PSI (B2)."""

from lab.canary import StickyRouter
from lab.drift import CATEGORIES, psi

SESSIONS = [f"t-{i}" for i in range(400)]


def test_ramp_up_keeps_existing_cohorts():
    r = StickyRouter()
    r.set_percent(5)
    first = {s: r.assign(s) for s in SESSIONS}
    for pct in (25, 50):
        r.set_percent(pct)
        # Một bộ router "bốc thăm lại" sẽ chuyển các session stable có bucket < pct sang canary -> fail ở đây.
        assert {s: r.assign(s) for s in SESSIONS} == first
    assert any(r.bucket(s) < 50 and first[s] == "stable" for s in SESSIONS)  # đảm bảo test có răng
    new = [f"new-{i}" for i in range(400)]
    assert sum(r.assign(s) == "canary" for s in new) > sum(c == "canary" for c in first.values())


def test_abort_sends_new_to_stable_and_keeps_old_canary():
    r = StickyRouter()
    r.set_percent(50)
    before = {s: r.assign(s) for s in SESSIONS}
    old_canary = sorted(s for s, c in before.items() if c == "canary")
    assert old_canary
    assert r.abort() == old_canary
    assert r.canary_percent == 0 and r.aborted
    assert all(r.assign(f"after-{i}") == "stable" for i in range(200))
    assert all(r.assign(s) == "canary" for s in old_canary)


def test_psi_identity_and_missing_keys():
    e = {k: 0.2 for k in CATEGORIES}
    assert psi(e, e) == 0
    shifted = {"giao_tre": 0.6, "hang_hong": 0.4}
    assert psi(e, shifted) > 0.2
    assert psi(e, shifted) == psi(e, {**shifted, "khac": 0.0})
