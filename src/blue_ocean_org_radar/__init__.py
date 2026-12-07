"""blue-ocean-org-radar: Zero-dependency ERRC, Shoshin outlier, and Luhmann autopoiesis radar."""
from __future__ import annotations

from .engine import (
    analyze_errc_canvas,
    org_radar,
    scan_shoshin_outliers,
    scan_signals,
    score_luhmann_autopoiesis,
)
from .license_guard import issue_offline_token, verify_license_token
from .rust_core import benchmark_backends, using_rust_backend

__version__ = "1.0.0"

__all__ = [
    "__version__",
    "analyze_errc_canvas",
    "benchmark_backends",
    "issue_offline_token",
    "org_radar",
    "scan_shoshin_outliers",
    "scan_signals",
    "score_luhmann_autopoiesis",
    "using_rust_backend",
    "verify_license_token",
]
