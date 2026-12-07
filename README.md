# blue-ocean-org-radar

[![CI](https://github.com/skupriienko/blue-ocean-org-radar/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/blue-ocean-org-radar/actions/workflows/ci.yml)
![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)
![Safe Rust](https://img.shields.io/badge/rust-forbid(unsafe__code)-orange.svg)
![Zero Dependencies](https://img.shields.io/badge/dependencies-0-brightgreen.svg)
![MCP 2026-07-28](https://img.shields.io/badge/MCP-2026--07--28-purple.svg)
![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-green.svg)
[![Try Live](https://img.shields.io/badge/Try%20Live-skupriienko.github.io%2F%23ai--lab-teal.svg)](https://skupriienko.github.io/#ai-lab)

> Zero-dependency Blue-Ocean ERRC Strategy Canvas analyzer, Shoshin <2% high-severity negative outlier isolator, and Luhmann autopoiesis topic-coupling & daily signal distiller with Pure Safe Rust core.

## Why It Exists

Product and organizational telemetry often drowns in Red-Ocean feature parity while missing rare `<2%` high-severity churn outliers and weak cross-topic signals. `blue-ocean-org-radar` combines ERRC (Eliminate-Reduce-Raise-Create) canvas analysis, outlier isolation, and Luhmann-style autopoietic signal coupling.

## First-Principles Architecture

- **`engine.py`**:
  - `analyze_errc_canvas` — Computes cosine/Jaccard Red-Ocean crowding and synthesizes ERRC divergence vectors.
  - `scan_shoshin_outliers` — Isolates `<2%` high-severity negative outliers masked by aggregate averages.
  - `score_luhmann_autopoiesis` & `scan_signals` — Measures topic-coupling density and distills daily operational signals.
  - `org_radar` — Unified organizational strategy & signal radar.
- **`rust_core/` & `rust/`**: `#![forbid(unsafe_code)]` Pure Safe Rust worker (`blue-ocean-worker`) with pure-Python fallback parity.
- **`cli.py` & `mcp_server.py`**: 9 CLI subcommands (`errc`, `shoshin`, `luhmann`, `radar`, `scan-signals`, `diff-canvas`, `verify-license`, `benchmark`, `mcp`) and 8 MCP tools.

## Installation

```bash
pip install "git+https://github.com/skupriienko/blue-ocean-org-radar.git"

# Optional: build the Pure Safe Rust worker core
cargo build --release --manifest-path rust/Cargo.toml
```

## CLI Quickstart

```bash
blue-ocean-org-radar errc canvas.json
blue-ocean-org-radar shoshin feedback.json
blue-ocean-org-radar benchmark --iterations 200
```

## Python API Quickstart

```python
from blue_ocean_org_radar import analyze_errc_canvas, scan_shoshin_outliers

errc = analyze_errc_canvas(canvas_data)
outliers = scan_shoshin_outliers(records)
```

## MCP Server Configuration

Add `blue-ocean-org-radar-mcp` (`protocolVersion: 2026-07-28`) to any stdio-compatible MCP client:

```json
{
  "mcpServers": {
    "blue-ocean-org-radar": {
      "command": "blue-ocean-org-radar-mcp",
      "args": []
    }
  }
}
```

## License

Licensed under **Apache-2.0** for open-source and **Community Seed** use (free for organizations with `<200` employees and `<$10M` annual revenue). See [`LICENSE`](LICENSE) and [`LICENSE-COMMERCIAL.md`](LICENSE-COMMERCIAL.md) for commercial SLA and enterprise licensing terms.
