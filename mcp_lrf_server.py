#!/usr/bin/env python3
"""ERDI Laser Rangefinder MCP Stdio Server (portable stdlib client + local dataset fallback)."""
from __future__ import annotations
import json, pathlib, sys, urllib.request

REMOTE_MCP = "https://www.erdilrf.com/mcp"
DATA_PATH = pathlib.Path(__file__).resolve().parent / "data" / "modules.json"
TOOLS = [
    {"name": "search_laser_rangefinder_database", "description": "Search 190+ laser rangefinder & single-point LiDAR modules across 20 makers.", "inputSchema": {"type": "object", "properties": {"query": {"type": "string"}, "min_range_m": {"type": "number"}, "wavelength_nm": {"type": "integer"}, "max_weight_g": {"type": "number"}}}},
    {"name": "match_erdi_oem_replacement_and_live_price", "description": "Match competitor sensors to active ERDI OEM modules with live USD tier pricing.", "inputSchema": {"type": "object", "properties": {"competitor_or_keyword": {"type": "string"}, "quantity": {"type": "integer", "default": 1}, "wavelength_nm": {"type": "integer"}}}},
    {"name": "simulate_beer_lambert_field_range", "description": "Simulate two-way Beer-Lambert atmospheric & 10%-albedo field range.", "inputSchema": {"type": "object", "properties": {"required_range_m": {"type": "number", "default": 800}, "wavelength_nm": {"type": "integer"}, "visibility_km": {"type": "number", "default": 10.0}, "target_albedo": {"type": "number", "default": 0.10}}}},
    {"name": "generate_robotics_digital_twin_and_driver", "description": "Generate ROS 2 / Gazebo URDF, ArduPilot .param & KiCad v8 symbol.", "inputSchema": {"type": "object", "properties": {"sku": {"type": "string", "default": "LRF200H"}}}},
]

def handle_rpc(msg: dict) -> dict | None:
    fn, mid, params = str(msg.get("method") or ""), msg.get("id"), msg.get("params") or {}
    if fn.startswith("notifications/"): return None
    if fn == "initialize": return {"jsonrpc": "2.0", "id": mid, "result": {"protocolVersion": params.get("protocolVersion") if params.get("protocolVersion") in ("2024-11-05", "2025-03-26") else "2025-03-26", "capabilities": {"tools": {}}, "serverInfo": {"name": "io.github.ErdiTech/laser-rangefinder-mcp", "version": "2027.5.0"}}}
    if fn == "tools/list": return {"jsonrpc": "2.0", "id": mid, "result": {"tools": TOOLS}}
    if fn == "tools/call":
        tname, a = params.get("name"), params.get("arguments") or {}
        if tname == "search_laser_rangefinder_database" and DATA_PATH.exists():
            q, wl, mr, mw = str(a.get("query") or "").lower(), int(a.get("wavelength_nm") or 0), float(a.get("min_range_m") or 0), float(a.get("max_weight_g") or 0)
            hits = [r for r in json.loads(DATA_PATH.read_text(encoding="utf-8")) if (not wl or r.get("wavelength_nm") == wl) and (not mr or float(r.get("max_range_m") or 0) >= mr) and (not mw or r.get("weight_g") is None or float(r["weight_g"]) <= mw) and all(t in json.dumps(r, ensure_ascii=False).lower() for t in q.split())]
            return {"jsonrpc": "2.0", "id": mid, "result": {"content": [{"type": "text", "text": json.dumps({"total_matches": len(hits), "studio": "https://www.erdilrf.com/tools/integration-studio/", "results": hits[:20]}, ensure_ascii=False, indent=2)}]}}
        try:
            req = urllib.request.Request(REMOTE_MCP, data=json.dumps(msg).encode("utf-8"), headers={"Content-Type": "application/json", "User-Agent": "ErdiMcpStdio/4.0"})
            with urllib.request.urlopen(req, timeout=8) as r: return json.loads(r.read().decode("utf-8"))
        except Exception as exc:
            return {"jsonrpc": "2.0", "id": mid, "result": {"content": [{"type": "text", "text": json.dumps({"note": f"Offline ({exc})", "remote_mcp": REMOTE_MCP}, indent=2)}]}}
    return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": f"Method not found: {fn}"}} if mid is not None else None

def main() -> None:
    for ln in sys.stdin:
        if ln.strip() and (resp := handle_rpc(json.loads(ln))): sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n"); sys.stdout.flush()

if __name__ == "__main__": main()
