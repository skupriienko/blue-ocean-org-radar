"""Zero-dependency Stdio JSON-RPC 2.0 MCP Server (protocolVersion 2026-07-28) for blue-ocean-org-radar."""
from __future__ import annotations

import json
import sys
from typing import Any, TextIO

from .engine import (
    analyze_errc_canvas,
    org_radar,
    scan_shoshin_outliers,
    scan_signals,
    score_luhmann_autopoiesis,
)
from .license_guard import verify_license_token
from .rust_core import benchmark_backends

SERVER_NAME = "blue-ocean-org-radar-mcp"
SERVER_VERSION = "1.0.0"
PROTOCOL_VERSION = "2026-07-28"
MAX_STDIN_LINE_BYTES = 4_194_304

TOOLS: list[dict[str, Any]] = [
    {
        "name": "blue_analyze_errc_canvas",
        "description": "Compute competitor cosine/Jaccard Red-Ocean crowding and ERRC differentiation.",
        "inputSchema": {
            "type": "object",
            "required": ["our_profile", "competitors"],
            "properties": {"our_profile": {"type": "object"}, "competitors": {"type": "array"}},
        },
    },
    {
        "name": "blue_scan_shoshin_outliers",
        "description": "Isolate rare <2% high-severity negative/churn outliers hidden by average sentiment.",
        "inputSchema": {
            "type": "object",
            "required": ["records"],
            "properties": {
                "records": {"type": "array"},
                "max_rate": {"type": "number"},
                "severity_threshold": {"type": "number"},
            },
        },
    },
    {
        "name": "blue_score_luhmann_autopoiesis",
        "description": "Score communication topic coupling and distill a single daily signal.",
        "inputSchema": {"type": "object", "required": ["messages"], "properties": {"messages": {"type": "array"}}},
    },
    {
        "name": "blue_org_radar",
        "description": "Run full ERRC, Shoshin outlier, and Luhmann autopoiesis org radar.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "our_profile": {"type": "object"},
                "competitors": {"type": "array"},
                "records": {"type": "array"},
                "messages": {"type": "array"},
            },
        },
    },
    {
        "name": "blue_scan_signals",
        "description": "Run Shoshin outlier isolation and Luhmann autopoiesis signal triage.",
        "inputSchema": {"type": "object", "properties": {"records": {"type": "array"}, "messages": {"type": "array"}}},
    },
    {
        "name": "blue_diff_canvas",
        "description": "Synthesize focused ERRC differentiation canvas.",
        "inputSchema": {
            "type": "object",
            "required": ["our_profile", "competitors"],
            "properties": {"our_profile": {"type": "object"}, "competitors": {"type": "array"}},
        },
    },
    {
        "name": "blue_verify_license",
        "description": "Verify Community Seed or commercial license token.",
        "inputSchema": {"type": "object", "properties": {"token": {"type": "string"}}},
    },
    {
        "name": "blue_benchmark",
        "description": "Benchmark Python fallback vs Pure Safe Rust worker.",
        "inputSchema": {"type": "object", "properties": {"iterations": {"type": "integer"}}},
    },
]


def _call_tool(name: str, args: dict[str, Any]) -> dict[str, Any]:
    if name in ("blue_analyze_errc_canvas", "blue_diff_canvas"):
        return analyze_errc_canvas(args["our_profile"], args["competitors"])
    if name == "blue_scan_shoshin_outliers":
        return scan_shoshin_outliers(
            args["records"],
            max_rate=float(args.get("max_rate", 0.02)),
            severity_threshold=float(args.get("severity_threshold", 0.75)),
        )
    if name == "blue_score_luhmann_autopoiesis":
        return score_luhmann_autopoiesis(args["messages"])
    if name == "blue_org_radar":
        return org_radar(args)
    if name == "blue_scan_signals":
        return scan_signals(args)
    if name == "blue_verify_license":
        return verify_license_token(args.get("token"))
    if name == "blue_benchmark":
        return benchmark_backends(int(args.get("iterations", 200)))
    raise KeyError(f"Unknown tool {name!r}")


def handle_rpc_request(req: dict[str, Any]) -> dict[str, Any] | None:
    req_id = req.get("id")
    method = req.get("method")
    if method == "notifications/initialized":
        return None
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
            },
        }
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        params = req.get("params") or {}
        try:
            payload = _call_tool(str(params.get("name", "")), dict(params.get("arguments") or {}))
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"content": [{"type": "text", "text": json.dumps(payload)}], "isError": False},
            }
        except (KeyError, TypeError, ValueError, OSError) as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"content": [{"type": "text", "text": json.dumps({"error": str(exc)})}], "isError": True},
            }
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Method not found: {method}"}}


def run_stdio_server(stdin: TextIO | None = None, stdout: TextIO | None = None) -> None:
    in_stream = stdin or sys.stdin
    out_stream = stdout or sys.stdout
    for line in in_stream:
        if len(line.encode("utf-8")) > MAX_STDIN_LINE_BYTES:
            resp: dict[str, Any] | None = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32600, "message": "Request line exceeds 4 MiB guard"},
            }
        else:
            raw = line.strip()
            if not raw:
                continue
            try:
                req = json.loads(raw)
                resp = handle_rpc_request(req)
            except json.JSONDecodeError as exc:
                resp = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": str(exc)}}
        if resp is not None:
            out_stream.write(json.dumps(resp) + "\n")
            out_stream.flush()


def main() -> None:
    run_stdio_server()


if __name__ == "__main__":
    main()
