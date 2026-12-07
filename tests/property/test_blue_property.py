"""Hypothesis property tests for blue-ocean-org-radar."""
from __future__ import annotations

from hypothesis import given
from hypothesis import strategies as st

from blue_ocean_org_radar import (
    analyze_errc_canvas,
    scan_shoshin_outliers,
    score_luhmann_autopoiesis,
)


@given(
    st.floats(min_value=0.0, max_value=10.0, allow_nan=False, allow_infinity=False),
    st.floats(min_value=0.0, max_value=10.0, allow_nan=False, allow_infinity=False),
)
def test_errc_bounds(a: float, b: float) -> None:
    res = analyze_errc_canvas(
        {"features": {"x": a, "y": b}},
        [{"name": "c1", "features": {"x": b, "y": a}}],
        backend="python",
    )
    assert 0.0 <= res["red_ocean_crowding_0_100"] <= 100.0
    assert 0.0 <= res["blue_ocean_differentiation_0_100"] <= 100.0
    assert 0.0 <= res["mean_jaccard"] <= 1.0


@given(
    st.lists(
        st.tuples(
            st.floats(min_value=-1.0, max_value=1.0, allow_nan=False, allow_infinity=False),
            st.floats(min_value=0.0, max_value=1.0, allow_nan=False, allow_infinity=False),
        ),
        min_size=1,
        max_size=20,
    )
)
def test_shoshin_bounds(items: list[tuple[float, float]]) -> None:
    recs = [{"id": f"r{i}", "sentiment_score": s, "severity": v, "churn_risk": v} for i, (s, v) in enumerate(items)]
    res = scan_shoshin_outliers(recs, backend="python")
    assert 0.0 <= res["outlier_rate"] <= 1.0
    assert -1.0 <= res["mean_sentiment"] <= 1.0


@given(st.lists(st.text(min_size=1, max_size=30), min_size=1, max_size=10))
def test_luhmann_bounds(msgs: list[str]) -> None:
    res = score_luhmann_autopoiesis(msgs, backend="python")
    assert 0.0 <= res["topic_coupling_index"] <= 1.0
    assert 0.0 <= res["autopoiesis_score_0_100"] <= 100.0
