"""Public high-level API for blue-ocean-org-radar."""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from .rust_core import (
    analyze_errc_canvas_raw,
    scan_shoshin_outliers_raw,
    score_luhmann_autopoiesis_raw,
)


def analyze_errc_canvas(
    our_profile: Mapping[str, Any],
    competitors: Sequence[Mapping[str, Any]],
    *,
    backend: str = "auto",
) -> dict[str, Any]:
    """Compute Red-Ocean crowding and synthesize ERRC differentiation scores."""
    return analyze_errc_canvas_raw(our_profile, competitors, backend=backend)


def scan_shoshin_outliers(
    records: Sequence[Mapping[str, Any]],
    *,
    max_rate: float = 0.02,
    severity_threshold: float = 0.75,
    backend: str = "auto",
) -> dict[str, Any]:
    """Isolate rare high-severity negative/churn outliers hidden by average sentiment."""
    return scan_shoshin_outliers_raw(
        records,
        max_rate=max_rate,
        severity_threshold=severity_threshold,
        backend=backend,
    )


def score_luhmann_autopoiesis(
    messages: Sequence[Any],
    *,
    backend: str = "auto",
) -> dict[str, Any]:
    """Score communication topic coupling and distill a single daily signal."""
    return score_luhmann_autopoiesis_raw(messages, backend=backend)


def scan_signals(bundle: Mapping[str, Any], *, backend: str = "auto") -> dict[str, Any]:
    """Run Shoshin outlier isolation and Luhmann autopoiesis triage together."""
    shoshin = scan_shoshin_outliers(
        bundle.get("records", []),
        max_rate=float(bundle.get("max_rate", 0.02)),
        severity_threshold=float(bundle.get("severity_threshold", 0.75)),
        backend=backend,
    )
    luhmann = score_luhmann_autopoiesis(bundle.get("messages", []), backend=backend)
    return {
        "shoshin": shoshin,
        "luhmann": luhmann,
        "backend": shoshin["backend"],
    }


def org_radar(bundle: Mapping[str, Any], *, backend: str = "auto") -> dict[str, Any]:
    """Run full Blue-Ocean ERRC, Shoshin outlier, and Luhmann autopoiesis radar."""
    errc = analyze_errc_canvas(
        bundle.get("our_profile", {}),
        bundle.get("competitors", []),
        backend=backend,
    )
    signals = scan_signals(bundle, backend=backend)
    return {
        "errc": errc,
        "shoshin": signals["shoshin"],
        "luhmann": signals["luhmann"],
        "backend": errc["backend"],
    }
