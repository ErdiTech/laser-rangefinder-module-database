#!/usr/bin/env python3
"""ERDI Laser Rangefinder & Single-Point LiDAR Model Context Protocol (MCP) Server.

Exposes the 190+ multi-vendor laser rangefinder open dataset AND live ERDI OEM tier-pricing /
competitor cross-reference / Beer-Lambert atmospheric link-budget physics over standard MCP JSON-RPC 2.0 (stdio).

Compatible with Claude Code, Claude Desktop, Cursor, Windsurf, Cline, and any MCP host.
Zero third-party dependencies required (pure Python 3.9+ stdlib).

Quick registration in Claude Code / Cursor (`mcp.json`):
{
  "mcpServers": {
    "laser-rangefinder-selector": {
      "command": "python",
      "args": ["/path/to/laser-rangefinder-module-database/mcp_lrf_server.py"]
    }
  }
}
"""
from __future__ import annotations

import json
import math
import pathlib
import sys
import urllib.parse
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
DATA_PATH = HERE / "data" / "modules.json"
LIVE_API = "https://erdilrf.com/wp-json/erdi/v1/match"


def _load_local_db() -> list[dict]:
    if DATA_PATH.exists():
        return json.loads(DATA_PATH.read_text(encoding="utf-8"))
    return []


def _kruse_sigma_per_km(wavelength_nm: float, visibility_km: float) -> float:
    v = max(0.5, float(visibility_km))
    q = 1.6 if v > 50 else (1.3 if v > 6 else (0.16 * v + 0.34))
    return (3.912 / v) * ((550.0 / float(wavelength_nm)) ** q)


def tool_search_modules(args: dict) -> dict:
    q = str(args.get("query") or "").strip().lower()
    min_r = float(args.get("min_range_m") or 0)
    wl = int(args.get("wavelength_nm") or 0)
    max_w = float(args.get("max_weight_g") or 0)

    rows = _load_local_db()
    hits = []
    for r in rows:
        if wl and r.get("wavelength_nm") != wl:
            continue
        if min_r and float(r.get("max_range_m") or 0) < min_r:
            continue
        if max_w and r.get("weight_g") is not None and float(r["weight_g"]) > max_w:
            continue
        blob = json.dumps(r, ensure_ascii=False).lower()
        if q and not all(tok in blob for tok in q.split()):
            continue
        hits.append(r)

    # Sort active modules with public USD pricing first
    hits.sort(key=lambda x: (0 if x.get("status") == "active" else 1, 0 if x.get("price_public_usd") else 1, float(x.get("price_public_usd") or 99999)))
    return {
        "total_matches": len(hits),
        "interactive_cross_reference": "https://erdilrf.com/cross-reference/",
        "bom_cost_calculator": "https://erdilrf.com/tools/bom-ripper/",
        "results": hits[:20],
    }


def tool_live_erdi_quote_and_crossref(args: dict) -> dict:
    q = str(args.get("competitor_or_keyword") or "").strip()
    qty = max(1, int(args.get("quantity") or 1))
    wl = int(args.get("wavelength_nm") or 0)
    params = {"qty": str(qty)}
    if q:
        params["q"] = q
    if wl in (905, 1535):
        params["wavelength"] = str(wl)
    url = LIVE_API + "?" + urllib.parse.urlencode(params)
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "ErdiMcpServer/1.0"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception as exc:
        # Offline fallback from local database
        fallback = tool_search_modules({"query": f"ERDI {q}".strip(), "wavelength_nm": wl})
        fallback["note"] = f"Live API unreachable ({exc}); returned local cached dataset."
        return fallback


def tool_simulate_atmospheric_range(args: dict) -> dict:
    rated_m = float(args.get("datasheet_range_m") or 1200)
    wl_nm = float(args.get("wavelength_nm") or (1535 if rated_m >= 2500 else 905))
    vis_km = float(args.get("visibility_km") or 10.0)
    albedo = max(0.03, min(0.95, float(args.get("target_albedo") or 0.10)))
    target_size_m = max(0.1, float(args.get("target_size_m") or 0.5))
    div_mrad = float(args.get("beam_divergence_mrad") or (0.5 if wl_nm >= 1500 else 1.8))

    ref_rho = 0.30 if rated_m >= 1000 else 0.75
    sig_ref = _kruse_sigma_per_km(wl_nm, 20.0)
    sig_now = _kruse_sigma_per_km(wl_nm, vis_km)
    r_nom_km = rated_m / 1000.0
    rhs = (ref_rho / max(1e-6, r_nom_km ** 2)) * math.exp(-2.0 * sig_ref * r_nom_km)

    lo, hi = 0.005, r_nom_km * 1.6
    for _ in range(30):
        mid = 0.5 * (lo + hi)
        spot_m = max(0.05, mid * 1000.0 * (div_mrad / 1000.0))
        fill = min(1.0, (target_size_m ** 2) / (spot_m ** 2))
        lhs = (albedo * fill / (mid ** 2)) * math.exp(-2.0 * sig_now * mid)
        if lhs >= rhs:
            lo = mid
        else:
            hi = mid

    eff_m = round(lo * 1000.0)
    return {
        "wavelength_nm": int(wl_nm),
        "datasheet_rated_range_m": rated_m,
        "visibility_km": vis_km,
        "target_albedo": albedo,
        "target_size_m": target_size_m,
        "extinction_coeff_per_km": round(sig_now, 4),
        "estimated_effective_field_range_m": eff_m,
        "recommended_datasheet_rating_for_25pct_margin_m": round(rated_m * (rated_m / max(1.0, eff_m)) * 1.25),
        "web_simulator_url": "https://erdilrf.com/tools/link-budget-calculator/",
    }


TOOLS_SPEC = [
    {
        "name": "search_laser_rangefinder_database",
        "description": "Search 190+ commercial & discontinued laser rangefinder / single-point LiDAR modules across 20 manufacturers (ERDI, LightWare, Garmin LIDAR-Lite, Benewake, Jenoptik DLEM, Dimetix, SICK, Vectronix, LeddarTech).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Brand, model, interface (UART/RS-422/I2C/4-20mA) or application"},
                "min_range_m": {"type": "number", "description": "Minimum required maximum range in meters"},
                "wavelength_nm": {"type": "integer", "description": "Filter by wavelength in nm (e.g. 905 or 1535)"},
                "max_weight_g": {"type": "number", "description": "Maximum allowed module mass in grams"},
            },
        },
    },
    {
        "name": "match_erdi_oem_replacement_and_live_price",
        "description": "Query ERDI TECH LTD live OEM tier pricing (free DHL Express included) and instant Proforma Invoice / checkout links to replace discontinued or long-lead competitor sensors.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "competitor_or_keyword": {"type": "string", "description": "Competitor part number or keyword (e.g. SF30, DLEM, LIDAR-Lite, TF03, 1535nm)"},
                "quantity": {"type": "integer", "description": "Order or annual BOM quantity (1 to 500+)", "default": 1},
                "wavelength_nm": {"type": "integer", "description": "Optional wavelength filter (905 or 1535)"},
            },
        },
    },
    {
        "name": "simulate_beer_lambert_field_range",
        "description": "Calculate real-world effective laser rangefinder reach on low-reflectivity (10% dark drone/asphalt) and small cross-section targets in fog or haze using Kruse atmospheric extinction.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "datasheet_range_m": {"type": "number", "description": "Nominal datasheet max range in meters"},
                "wavelength_nm": {"type": "integer", "description": "905 or 1535"},
                "visibility_km": {"type": "number", "description": "Meteorological visibility in km (e.g. 2 for fog, 5 for haze, 20 for clear)"},
                "target_albedo": {"type": "number", "description": "Target diffuse reflectivity 0.05 to 0.90 (0.10 for dark drone/asphalt)"},
                "target_size_m": {"type": "number", "description": "Target width/height in meters (e.g. 0.35 for small quadcopter, 2.3 for vehicle)"},
            },
        },
    },
]


def handle_rpc(msg: dict) -> dict | None:
    method = msg.get("method")
    mid = msg.get("id")
    params = msg.get("params") or {}

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": mid,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "erdi-laser-rangefinder-selector-mcp", "version": "2027.1.0"},
            },
        }
    if method and method.startswith("notifications/"):
        return None
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": mid, "result": {"tools": TOOLS_SPEC}}
    if method == "tools/call":
        tname = params.get("name")
        targs = params.get("arguments") or {}
        if tname == "search_laser_rangefinder_database":
            res = tool_search_modules(targs)
        elif tname == "match_erdi_oem_replacement_and_live_price":
            res = tool_live_erdi_quote_and_crossref(targs)
        elif tname == "simulate_beer_lambert_field_range":
            res = tool_simulate_atmospheric_range(targs)
        else:
            return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": f"Unknown tool: {tname}"}}
        return {
            "jsonrpc": "2.0",
            "id": mid,
            "result": {"content": [{"type": "text", "text": json.dumps(res, ensure_ascii=False, indent=2)}]},
        }
    if mid is not None:
        return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": f"Method not found: {method}"}}
    return None


def main() -> None:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except Exception:
            continue
        resp = handle_rpc(msg)
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
