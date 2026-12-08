"""Runnable quickstart example for oceanradar."""
from __future__ import annotations

import json

from oceanradar import (
    analyze_errc_canvas,
    scan_shoshin_outliers,
    score_luhmann_autopoiesis,
)


def main() -> None:
    our_profile = {"name": "Ours", "features": {"speed": 9.0, "simplicity": 9.5, "price": 3.0, "offline_mode": 8.0}}
    competitors = [
        {"name": "CompA", "features": {"speed": 5.0, "simplicity": 4.0, "price": 8.0, "bloat": 9.0}},
        {"name": "CompB", "features": {"speed": 5.5, "simplicity": 3.5, "price": 8.5, "bloat": 8.5}},
    ]
    errc = analyze_errc_canvas(our_profile, competitors)

    records = [
        {"id": f"ok-{i}", "sentiment_score": 0.8, "severity": 0.1, "churn_risk": 0.05, "text": "works well"}
        for i in range(60)
    ] + [
        {"id": "churn-1", "sentiment_score": -0.95, "severity": 0.92, "churn_risk": 0.9, "text": "checkout timeout"}
    ]
    shoshin = scan_shoshin_outliers(records, max_rate=0.05, severity_threshold=0.75)
    luhmann = score_luhmann_autopoiesis([
        {"topic": "latency", "text": "p99 spike on checkout"},
        {"topic": "latency", "text": "retry storm on timeout"},
    ])

    print(json.dumps({
        "errc": errc,
        "shoshin": shoshin,
        "luhmann": luhmann,
    }, indent=2))


if __name__ == "__main__":
    main()
