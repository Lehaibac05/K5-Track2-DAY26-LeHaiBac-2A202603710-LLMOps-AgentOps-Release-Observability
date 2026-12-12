"""Test biên của tôi cho gate.decide (CP3)."""

from lab.gate import QUALITY_CHECKS, decide


def test_metric_none_is_inconclusive(policy, metrics):
    g = decide(metrics(), metrics(score=None), policy)
    assert g["decision"] == "INCONCLUSIVE"
    assert any("candidate" in r and "score" in r for r in g["reasons"])


def test_missing_key_is_inconclusive(policy, metrics):
    m = metrics()
    del m["cost_per_item_usd"]
    g = decide(m, metrics(), policy)
    assert g["decision"] == "INCONCLUSIVE"
    assert any("baseline" in r and "cost_per_item_usd" in r for r in g["reasons"])


def test_low_judge_coverage_on_baseline_is_inconclusive(policy, metrics):
    g = decide(metrics(judge_coverage=0.5), metrics(), policy)
    assert g["decision"] == "INCONCLUSIVE"
    assert any("baseline" in r and "judge_coverage" in r for r in g["reasons"])


def test_baseline_zero_p95_is_inconclusive_not_crash(policy, metrics):
    g = decide(metrics(p95_latency_ms=0.0), metrics(), policy)
    assert g["decision"] == "INCONCLUSIVE"


def test_inconclusive_beats_fail(policy, metrics):
    g = decide(metrics(), metrics(n=3, tool_error_rate=0.9), policy)
    assert g["decision"] == "INCONCLUSIVE"


def test_drop_three_points_still_above_absolute_fails(policy, metrics):
    g = decide(metrics(score=0.90), metrics(score=0.87), policy)
    assert g["decision"] == "FAIL"
    assert [c["name"] for c in g["checks"] if not c["ok"]] == ["score_drop"]


def test_exactly_at_thresholds_passes(policy, metrics):
    cand = metrics(score=0.78, json_valid_rate=0.95, tool_error_rate=0.05,
                   p95_latency_ms=1300.0, cost_per_item_usd=0.0002)
    g = decide(metrics(), cand, policy)
    assert g["decision"] == "PASS", g


def test_many_failures_all_reported(policy, metrics):
    cand = metrics(score=0.5, json_valid_rate=0.5, tool_error_rate=0.5, p95_latency_ms=5000.0,
                   cost_per_item_usd=0.01)
    g = decide(metrics(), cand, policy)
    assert g["decision"] == "FAIL"
    assert [c["name"] for c in g["checks"]] == list(QUALITY_CHECKS)
    assert len(g["reasons"]) == 5
    assert g["policy_version"] == policy["policy_version"]
