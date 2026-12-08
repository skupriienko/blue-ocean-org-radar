# oceanradar Technical Specification

## Overview
`oceanradar` (v1.0.1) is a zero-dependency organizational strategy and telemetry radar combining Blue-Ocean ERRC (Eliminate-Reduce-Raise-Create) canvas analysis, Shoshin `<2%` high-severity outlier isolation, and Luhmann autopoiesis topic-coupling & daily signal distillation.

## Architecture
- `src/oceanradar/engine.py`: Public API (`analyze_errc_canvas`, `scan_shoshin_outliers`, `score_luhmann_autopoiesis`, `scan_signals`, `org_radar`).
- `src/oceanradar/rust_core/`: Subprocess stdio JSON worker bridge (`worker.py`) with exact pure-Python fallback (`fallback.py`).
- `rust/src/`: Pure Safe Rust (`#![forbid(unsafe_code)]`) crate `blue_ocean_core` (binary `blue-ocean-worker`).
- `src/oceanradar/cli.py`: 9 subcommands (`errc`, `shoshin`, `luhmann`, `radar`, `scan-signals`, `diff-canvas`, `verify-license`, `benchmark`, `mcp`).
- `src/oceanradar/mcp_server.py`: Stdio JSON-RPC 2.0 MCP server (`protocolVersion: 2026-07-28`).

## Core Mechanics
1. **ERRC Strategy Canvas**: Computes cosine and Jaccard similarity against competitor feature vectors to quantify Red-Ocean crowding (`0..100`) and synthesize `eliminate`, `reduce`, `raise`, and `create` actions.
2. **Shoshin Outlier Isolation**: Flags rare high-severity negative/churn records (`sentiment_score <= -0.5` and `severity >= threshold` or `churn_risk >= threshold`) that aggregate sentiment averages mask.
3. **Luhmann Autopoiesis Signal Distiller**: Measures topic-coupling density across operational messages and distills a single highest-urgency daily signal.
