"""Integration tests for blue-ocean-org-radar CLI and MCP server."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from blue_ocean_org_radar.cli import main as cli_main
from blue_ocean_org_radar.mcp_server import PROTOCOL_VERSION, TOOLS, handle_rpc_request


def test_cli_all_subcommands(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    canvas_file = tmp_path / "canvas.json"
    canvas_file.write_text(
        json.dumps({
            "our_profile": {"features": {"zero_deps": 9}},
            "competitors": [{"name": "c", "features": {"legacy_ui": 8}}],
        }),
        encoding="utf-8",
    )
    assert cli_main(["errc", str(canvas_file)]) == 0
    assert json.loads(capsys.readouterr().out)["blue_ocean_differentiation_0_100"] == 100.0

    assert cli_main(["diff-canvas", str(canvas_file)]) == 0
    assert json.loads(capsys.readouterr().out)["competitor_count"] == 1

    sho_file = tmp_path / "sho.json"
    sho_file.write_text(
        json.dumps({"records": [{"id": "bad", "sentiment_score": -0.9, "severity": 0.9, "churn_risk": 0.9}]}),
        encoding="utf-8",
    )
    assert cli_main(["shoshin", str(sho_file)]) == 0
    assert json.loads(capsys.readouterr().out)["outlier_count"] == 1

    luh_file = tmp_path / "luh.json"
    luh_file.write_text(
        json.dumps({"messages": [{"id": "m1", "topic": "slo", "urgency": 0.9, "text": "SLO alert"}]}),
        encoding="utf-8",
    )
    assert cli_main(["luhmann", str(luh_file)]) == 0
    assert json.loads(capsys.readouterr().out)["daily_signal"]["id"] == "m1"

    bundle_file = tmp_path / "bundle.json"
    bundle_file.write_text(
        json.dumps({
            "our_profile": {"features": {"zero_deps": 9}},
            "competitors": [{"name": "c", "features": {"legacy_ui": 8}}],
            "records": [{"id": "bad", "sentiment_score": -0.9, "severity": 0.9, "churn_risk": 0.9}],
            "messages": [{"id": "m1", "topic": "slo", "urgency": 0.9, "text": "SLO alert"}],
        }),
        encoding="utf-8",
    )
    assert cli_main(["radar", str(bundle_file)]) == 0
    assert json.loads(capsys.readouterr().out)["errc"]["competitor_count"] == 1

    assert cli_main(["scan-signals", str(bundle_file)]) == 0
    assert json.loads(capsys.readouterr().out)["shoshin"]["outlier_count"] == 1

    assert cli_main(["verify-license"]) == 0
    assert json.loads(capsys.readouterr().out)["valid"] is True

    assert cli_main(["benchmark", "--iterations", "10"]) == 0
    assert json.loads(capsys.readouterr().out)["ok"] is True


def test_mcp_protocol_and_tools() -> None:
    init = handle_rpc_request({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
    assert init is not None
    assert init["result"]["protocolVersion"] == PROTOCOL_VERSION
    assert PROTOCOL_VERSION == "2026-07-28"

    listed = handle_rpc_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
    assert listed is not None
    assert len(listed["result"]["tools"]) == 8
    assert len(TOOLS) == 8

    call_res = handle_rpc_request({
        "jsonrpc": "2.0",
        "id": 3,
        "method": "tools/call",
        "params": {
            "name": "blue_analyze_errc_canvas",
            "arguments": {
                "our_profile": {"features": {"zero_deps": 9}},
                "competitors": [{"name": "c", "features": {"legacy_ui": 8}}],
            },
        },
    })
    assert call_res is not None
    assert call_res["result"]["isError"] is False
    payload = json.loads(call_res["result"]["content"][0]["text"])
    assert payload["blue_ocean_differentiation_0_100"] == 100.0
