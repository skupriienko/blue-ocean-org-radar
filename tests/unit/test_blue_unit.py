"""Unit and Rust/Python parity tests for blue-ocean-org-radar."""
from __future__ import annotations

import pytest

from blue_ocean_org_radar import (
    analyze_errc_canvas,
    issue_offline_token,
    scan_shoshin_outliers,
    score_luhmann_autopoiesis,
    using_rust_backend,
    verify_license_token,
)


def _strip_backend(res: dict[str, object]) -> dict[str, object]:
    return {k: v for k, v in res.items() if k != "backend"}


def test_rust_python_parity_all_engines() -> None:
    if not using_rust_backend():
        pytest.skip("Rust worker binary not built")

    our_profile = {"features": {"zero_deps": 9, "rust_core": 8, "legacy_ui": 0}}
    competitors = [
        {"name": "CompA", "features": {"legacy_ui": 8, "zero_deps": 0, "rust_core": 2}},
        {"name": "CompB", "features": {"legacy_ui": 7, "zero_deps": 0}},
    ]
    assert _strip_backend(analyze_errc_canvas(our_profile, competitors, backend="rust")) == _strip_backend(
        analyze_errc_canvas(our_profile, competitors, backend="python")
    )

    records = [
        {"id": f"ok_{i}", "sentiment_score": 0.8, "severity": 0.1, "churn_risk": 0.1}
        for i in range(99)
    ] + [
        {
            "id": "churn_1",
            "sentiment_score": -0.9,
            "severity": 0.95,
            "churn_risk": 0.9,
            "text": "Cancelling enterprise contract",
        }
    ]
    assert _strip_backend(scan_shoshin_outliers(records, backend="rust")) == _strip_backend(
        scan_shoshin_outliers(records, backend="python")
    )

    messages = [
        {"id": "m1", "topic": "latency", "urgency": 0.4, "text": "p99 up"},
        {"id": "m2", "topic": "latency", "urgency": 0.9, "text": "p99 spike in eu-west"},
        {"id": "m3", "topic": "pricing", "urgency": 0.3, "text": "tier check"},
    ]
    assert _strip_backend(score_luhmann_autopoiesis(messages, backend="rust")) == _strip_backend(
        score_luhmann_autopoiesis(messages, backend="python")
    )


def test_license_guard(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("BLUE_ENFORCE_LICENSE", raising=False)
    monkeypatch.delenv("BLUE_LICENSE_TOKEN", raising=False)
    assert verify_license_token(None)["tier"] == "community_seed"

    tok = issue_offline_token("acme", tier="team")
    verified = verify_license_token(tok)
    assert verified["valid"] is True
    assert verified["tier"] == "team"

    assert verify_license_token("blue_live_1234567890abcdef")["valid"] is True

    monkeypatch.setenv("BLUE_ENFORCE_LICENSE", "1")
    assert verify_license_token(None)["valid"] is False
    assert verify_license_token("blue_offline_acme_team_badbad")["valid"] is False
