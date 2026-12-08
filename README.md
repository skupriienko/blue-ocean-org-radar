# oceanradar

[![CI](https://github.com/skupriienko/oceanradar/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/oceanradar/actions/workflows/ci.yml)
![Version 1.0.1](https://img.shields.io/badge/version-1.0.1-blue.svg)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)
![Safe Rust](https://img.shields.io/badge/rust-forbid(unsafe__code)-orange.svg)
![Zero Dependencies](https://img.shields.io/badge/dependencies-0-brightgreen.svg)
![MCP 2026-07-28](https://img.shields.io/badge/MCP-2026--07--28-purple.svg)
![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-green.svg)
[![Try Live](https://img.shields.io/badge/Try%20Live-skupriienko.github.io%2F%23ai--lab-teal.svg)](https://skupriienko.github.io/#ai-lab)

> Spot `<2%` high-severity churn outliers and Red-Ocean feature crowding before aggregate metrics hide them—ERRC strategy canvas, Shoshin outlier scanner, and Luhmann signal radar with a Pure Safe Rust core.

## Why It Exists

Aggregate sentiment averages and NPS scores routinely look healthy while `<2%` of high-severity customer failures silently drive churn. Meanwhile, product roadmaps drift into Red-Ocean feature parity with competitors. `oceanradar` quantifies competitor crowding via ERRC (Eliminate-Reduce-Raise-Create) vectors, isolates rare high-severity outliers, and distills the highest-urgency operational signal from cross-topic messages.

## Installation

```bash
pip install "git+https://github.com/skupriienko/oceanradar.git"

# Optional: build the Pure Safe Rust worker core
cargo build --release --manifest-path rust/Cargo.toml
```

## CLI Quickstart

Available subcommands: `errc`, `shoshin`, `luhmann`, `radar`, `scan-signals`, `diff-canvas`, `verify-license`, `benchmark`, `mcp`.

```bash
oceanradar --help
oceanradar verify-license
oceanradar benchmark --iterations 50
```

## Python API Quickstart

```python
from oceanradar import analyze_errc_canvas, scan_shoshin_outliers

errc = analyze_errc_canvas(
    {"name": "Ours", "features": {"speed": 9.0, "simplicity": 9.5}},
    [{"name": "CompA", "features": {"speed": 5.0, "bloat": 9.0}}],
)
outliers = scan_shoshin_outliers(
    [{"id": "churn-1", "sentiment_score": -0.95, "severity": 0.92, "churn_risk": 0.9, "text": "timeout"}],
    max_rate=0.05,
)
```

See [`examples/quickstart.py`](examples/quickstart.py) for a runnable end-to-end script.

## MCP Server Configuration

Add `oceanradar-mcp` (`protocolVersion: 2026-07-28`) to any stdio-compatible MCP client:

```json
{
  "mcpServers": {
    "oceanradar": {
      "command": "oceanradar-mcp",
      "args": []
    }
  }
}
```

## Technical Architecture & Specialist Reference

- **`src/oceanradar/engine.py`**:
  - `analyze_errc_canvas` — Computes cosine/Jaccard Red-Ocean crowding (`0..100`) and synthesizes `eliminate`, `reduce`, `raise`, and `create` actions.
  - `scan_shoshin_outliers` — Isolates rare high-severity negative/churn outliers masked by positive mean sentiment.
  - `score_luhmann_autopoiesis` & `scan_signals` — Measures topic-coupling density and distills a single daily operational signal.
  - `org_radar` — Unified organizational strategy & signal radar.
- **`src/oceanradar/rust_core/` & `rust/`**: `#![forbid(unsafe_code)]` Pure Safe Rust worker (`blue-ocean-worker`) with pure-Python fallback parity.
- **`src/oceanradar/cli.py` & `mcp_server.py`**: 9 CLI subcommands and 8 MCP tools (`protocolVersion: 2026-07-28`).
- Full specification: [`docs/spec.md`](docs/spec.md).

## When NOT to Use

- Do not use `oceanradar` as an NLP sentiment classifier or LLM text-labeling pipeline; it expects pre-scored numeric `sentiment_score`, `severity`, and `churn_risk` fields.
- Do not use it as a full BI warehouse or multi-tenant analytics dashboard.

## Maintainer

Serhii Kupriienko (@skupriienko) — https://github.com/skupriienko · https://skupriienko.github.io/

## License

Licensed under **Apache-2.0** for open-source and **Community Seed** use (free for organizations with `<200` employees and `<$10M` annual revenue). See [`LICENSE`](LICENSE) and [`LICENSE-COMMERCIAL.md`](LICENSE-COMMERCIAL.md) for commercial SLA and enterprise licensing terms.
