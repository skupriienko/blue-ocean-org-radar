"""Rust-first dispatch layer with exact pure-Python fallback parity."""
from __future__ import annotations

import time
from collections.abc import Mapping, Sequence
from typing import Any

from . import fallback
from .worker import call_worker, find_worker_binary


def using_rust_backend() -> bool:
    return find_worker_binary() is not None


def _dispatch(op: str, payload: dict[str, Any], backend: str) -> dict[str, Any] | None:
    if backend == "python":
        return None
    if backend in ("auto", "rust"):
        res = call_worker(op, payload)
        if res is not None:
            return res
        if backend == "rust":
            raise RuntimeError("Rust worker binary 'blue-ocean-worker' is unavailable")
        return None
    raise ValueError(f"Unknown backend {backend!r}; expected 'auto', 'rust', or 'python'.")


def ping_raw(*, backend: str = "auto") -> dict[str, Any]:
    res = _dispatch("ping", {}, backend)
    return res if res is not None else fallback.ping()


def analyze_errc_canvas_raw(
    our_profile: Mapping[str, Any],
    competitors: Sequence[Mapping[str, Any]],
    *,
    backend: str = "auto",
) -> dict[str, Any]:
    norm_our = dict(our_profile)
    norm_comp = [dict(c) for c in competitors]
    res = _dispatch(
        "analyze_errc_canvas",
        {"our_profile": norm_our, "competitors": norm_comp},
        backend,
    )
    return res if res is not None else fallback.analyze_errc_canvas(norm_our, norm_comp)


def scan_shoshin_outliers_raw(
    records: Sequence[Mapping[str, Any]],
    *,
    max_rate: float = 0.02,
    severity_threshold: float = 0.75,
    backend: str = "auto",
) -> dict[str, Any]:
    norm_recs = [dict(r) for r in records]
    res = _dispatch(
        "scan_shoshin_outliers",
        {
            "records": norm_recs,
            "max_rate": max_rate,
            "severity_threshold": severity_threshold,
        },
        backend,
    )
    return (
        res
        if res is not None
        else fallback.scan_shoshin_outliers(
            norm_recs,
            max_rate=max_rate,
            severity_threshold=severity_threshold,
        )
    )


def score_luhmann_autopoiesis_raw(
    messages: Sequence[Any],
    *,
    backend: str = "auto",
) -> dict[str, Any]:
    norm_msgs = [dict(m) if isinstance(m, Mapping) else str(m) for m in messages]
    res = _dispatch("score_luhmann_autopoiesis", {"messages": norm_msgs}, backend)
    return res if res is not None else fallback.score_luhmann_autopoiesis(norm_msgs)


def benchmark_backends(iterations: int = 200) -> dict[str, Any]:
    iters = max(1, min(int(iterations), 5000))
    our_profile = {"features": {"zero_deps": 9, "rust_core": 8, "legacy_ui": 0}}
    competitors = [{"name": "CompA", "features": {"legacy_ui": 8, "zero_deps": 0}}]
    records = [
        {"id": "ok_1", "sentiment_score": 0.8, "severity": 0.1, "churn_risk": 0.1},
        {"id": "churn_1", "sentiment_score": -0.9, "severity": 0.95, "churn_risk": 0.9},
    ]
    messages = [
        {"id": "m1", "topic": "latency", "urgency": 0.4, "text": "p99 up"},
        {"id": "m2", "topic": "latency", "urgency": 0.9, "text": "p99 spike"},
    ]

    t0 = time.perf_counter()
    for _ in range(iters):
        fallback.analyze_errc_canvas(our_profile, competitors)
        fallback.scan_shoshin_outliers(records)
        fallback.score_luhmann_autopoiesis(messages)
    py_us = ((time.perf_counter() - t0) / iters) * 1_000_000.0

    rust_avail = using_rust_backend()
    rust_us: float | None = None
    if rust_avail:
        r_iters = min(iters, 100)
        t1 = time.perf_counter()
        for _ in range(r_iters):
            analyze_errc_canvas_raw(our_profile, competitors, backend="rust")
            scan_shoshin_outliers_raw(records, backend="rust")
            score_luhmann_autopoiesis_raw(messages, backend="rust")
        rust_us = ((time.perf_counter() - t1) / r_iters) * 1_000_000.0

    speedup = round(py_us / rust_us, 2) if (rust_us is not None and rust_us > 0) else None
    return {
        "ok": True,
        "iterations": iters,
        "rust_available": rust_avail,
        "rust_forbid_unsafe": True,
        "backend_active": "rust" if rust_avail else "python",
        "python_us_per_call": round(py_us, 2),
        "rust_us_per_call": round(rust_us, 2) if rust_us is not None else None,
        "speedup": speedup,
    }
