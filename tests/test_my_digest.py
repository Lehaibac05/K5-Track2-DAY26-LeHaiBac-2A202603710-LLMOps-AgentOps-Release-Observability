"""Test biên của tôi cho compute_digest (CP2)."""

import copy

from lab.bundle import compute_digest

BASE = {"name": "a", "commit_message": "m", "model": "logix-mini",
        "params": {"temperature": 0.2, "max_tokens": 256}, "prompt": "Trả về JSON",
        "tools": [{"name": "lookup_order", "parameters": {"order_id": "string"}}]}


def _with(**kw):
    d = copy.deepcopy(BASE)
    d.update(kw)
    return d


def test_digest_ignores_nested_key_order():
    reordered = {"tools": [{"parameters": {"order_id": "string"}, "name": "lookup_order"}],
                 "prompt": "Trả về JSON", "params": {"max_tokens": 256, "temperature": 0.2}, "model": "logix-mini"}
    assert compute_digest(reordered) == compute_digest(BASE)


def test_digest_without_tools_is_valid_and_different():
    no_tools = {k: v for k, v in BASE.items() if k != "tools"}
    assert compute_digest(no_tools).startswith("sha256:")
    assert compute_digest(no_tools) != compute_digest(BASE)


def test_digest_changes_on_each_pinned_field():
    base = compute_digest(BASE)
    assert compute_digest(_with(model="logix-pro")) != base
    assert compute_digest(_with(prompt="Trả về JSON.")) != base
    assert compute_digest(_with(tools=[{"name": "lookup_order", "parameters": {"order": "string"}}])) != base
    assert compute_digest(_with(params={"temperature": 0.2, "max_tokens": 128})) != base


def test_digest_ignores_descriptive_fields():
    assert compute_digest(_with(name="khác", commit_message="khác", description="x", author="y")) == \
        compute_digest(BASE)
