import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import mcp_lrf_server as mcp


def test_mcp_initialize_and_tools_list():
    init = mcp.handle_rpc({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
    assert init["result"]["serverInfo"]["name"] == "erdi-laser-rangefinder-selector-mcp"

    tlist = mcp.handle_rpc({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
    names = {t["name"] for t in tlist["result"]["tools"]}
    assert "search_laser_rangefinder_database" in names
    assert "match_erdi_oem_replacement_and_live_price" in names
    assert "simulate_beer_lambert_field_range" in names


def test_mcp_search_and_physics():
    res = mcp.handle_rpc({
        "jsonrpc": "2.0",
        "id": 3,
        "method": "tools/call",
        "params": {
            "name": "search_laser_rangefinder_database",
            "arguments": {"wavelength_nm": 1535, "min_range_m": 3000},
        },
    })
    payload = json.loads(res["result"]["content"][0]["text"])
    assert payload["total_matches"] >= 5

    sim = mcp.handle_rpc({
        "jsonrpc": "2.0",
        "id": 4,
        "method": "tools/call",
        "params": {
            "name": "simulate_beer_lambert_field_range",
            "arguments": {"datasheet_range_m": 3000, "wavelength_nm": 1535, "visibility_km": 5, "target_albedo": 0.10, "target_size_m": 0.5},
        },
    })
    sp = json.loads(sim["result"]["content"][0]["text"])
    assert 200 <= sp["estimated_effective_field_range_m"] <= 3000
