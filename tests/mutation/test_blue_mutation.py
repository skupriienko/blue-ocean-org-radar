"""Deterministic mutation tests for blue-ocean-org-radar."""
from __future__ import annotations

from blue_ocean_org_radar import (
    analyze_errc_canvas,
    scan_shoshin_outliers,
    score_luhmann_autopoiesis,
)


def test_mutation_identical_features_flip_to_red_ocean() -> None:
    blue = analyze_errc_canvas(
        {"features": {"zero_deps": 9.0}},
        [{"name": "c", "features": {"legacy_ui": 9.0}}],
    )
    red = analyze_errc_canvas(
        {"features": {"legacy_ui": 9.0}},
        [{"name": "c", "features": {"legacy_ui": 9.0}}],
    )
    assert blue["blue_ocean_differentiation_0_100"] > red["blue_ocean_differentiation_0_100"]


def test_mutation_outlier_triggers_shoshin_alert() -> None:
    calm = [{"id": f"ok_{i}", "sentiment_score": 0.9, "severity": 0.1, "churn_risk": 0.1} for i in range(99)]
    with_outlier = [*calm, {"id": "bad", "sentiment_score": -0.95, "severity": 0.95, "churn_risk": 0.95}]
    assert scan_shoshin_outliers(calm)["rare_outlier_alert"] is False
    assert scan_shoshin_outliers(with_outlier)["rare_outlier_alert"] is True


def test_mutation_shared_topics_increase_autopoiesis() -> None:
    uncoupled = score_luhmann_autopoiesis([
        {"id": "1", "topic": "alpha", "text": "a"},
        {"id": "2", "topic": "beta", "text": "b"},
    ])
    coupled = score_luhmann_autopoiesis([
        {"id": "1", "topic": "alpha", "text": "a"},
        {"id": "2", "topic": "alpha", "text": "b"},
    ])
    assert coupled["autopoiesis_score_0_100"] > uncoupled["autopoiesis_score_0_100"]
