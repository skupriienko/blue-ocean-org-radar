"""Command-line interface for blue-ocean-org-radar (9 subcommands)."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from .engine import (
    analyze_errc_canvas,
    org_radar,
    scan_shoshin_outliers,
    scan_signals,
    score_luhmann_autopoiesis,
)
from .license_guard import verify_license_token
from .rust_core import benchmark_backends


def _read_json_input(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _emit(data: Any, *, as_json: bool = True) -> None:
    if as_json:
        print(json.dumps(data, indent=2))
    else:
        for k, v in data.items():
            print(f"{k}: {v}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="blue-ocean-org-radar",
        description="Blue-Ocean ERRC Strategy Canvas, Shoshin under-2-percent outlier isolator, and Luhmann autopoiesis radar.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_errc = sub.add_parser("errc", help="Analyze competitor crowding and synthesize ERRC differentiation")
    p_errc.add_argument("input_json", type=Path)
    p_errc.add_argument("--json", action="store_true")

    p_sho = sub.add_parser("shoshin", help="Isolate rare under-2-percent high-severity negative/churn outliers")
    p_sho.add_argument("input_json", type=Path)
    p_sho.add_argument("--max-rate", type=float, default=0.02)
    p_sho.add_argument("--severity-threshold", type=float, default=0.75)
    p_sho.add_argument("--json", action="store_true")

    p_luh = sub.add_parser("luhmann", help="Score topic coupling and distill a single daily signal")
    p_luh.add_argument("input_json", type=Path)
    p_luh.add_argument("--json", action="store_true")

    p_rad = sub.add_parser("radar", help="Run full ERRC + Shoshin + Luhmann org radar")
    p_rad.add_argument("input_json", type=Path)
    p_rad.add_argument("--json", action="store_true")

    p_sig = sub.add_parser("scan-signals", help="Run Shoshin + Luhmann signal triage")
    p_sig.add_argument("input_json", type=Path)
    p_sig.add_argument("--json", action="store_true")

    p_diff = sub.add_parser("diff-canvas", help="Focused ERRC differentiation summary")
    p_diff.add_argument("input_json", type=Path)
    p_diff.add_argument("--json", action="store_true")

    p_lic = sub.add_parser("verify-license", help="Verify Community Seed or Commercial license token")
    p_lic.add_argument("--token", default=None)
    p_lic.add_argument("--json", action="store_true")

    p_bench = sub.add_parser("benchmark", help="Benchmark Python fallback vs Pure Safe Rust worker")
    p_bench.add_argument("--iterations", type=int, default=200)
    p_bench.add_argument("--json", action="store_true")

    sub.add_parser("mcp", help="Run stdio JSON-RPC 2.0 MCP server (2026-07-28)")

    args = parser.parse_args(argv)
    if args.command in ("errc", "diff-canvas"):
        payload = _read_json_input(args.input_json)
        _emit(
            analyze_errc_canvas(payload.get("our_profile", {}), payload.get("competitors", [])),
            as_json=True,
        )
        return 0
    if args.command == "shoshin":
        payload = _read_json_input(args.input_json)
        records = payload["records"] if isinstance(payload, dict) else payload
        _emit(
            scan_shoshin_outliers(
                records,
                max_rate=args.max_rate,
                severity_threshold=args.severity_threshold,
            ),
            as_json=True,
        )
        return 0
    if args.command == "luhmann":
        payload = _read_json_input(args.input_json)
        messages = payload["messages"] if isinstance(payload, dict) else payload
        _emit(score_luhmann_autopoiesis(messages), as_json=True)
        return 0
    if args.command == "radar":
        payload = _read_json_input(args.input_json)
        _emit(org_radar(payload), as_json=True)
        return 0
    if args.command == "scan-signals":
        payload = _read_json_input(args.input_json)
        _emit(scan_signals(payload), as_json=True)
        return 0
    if args.command == "verify-license":
        _emit(verify_license_token(args.token), as_json=True)
        return 0
    if args.command == "benchmark":
        _emit(benchmark_backends(args.iterations), as_json=True)
        return 0
    if args.command == "mcp":
        from .mcp_server import run_stdio_server

        run_stdio_server()
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
