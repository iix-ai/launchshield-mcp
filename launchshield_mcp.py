"""LaunchShield MCP Server (Model Context Protocol over stdio JSON-RPC 2.0).

Zero external dependencies (Python 3.9+ standard library).
Lets Cursor, Claude Desktop, Windsurf, and AI coding agents run a 25-point
deterministic website launch readiness audit (HTTP security headers, /.env &
API key leaks, Creem/Stripe payment policies, EAA accessibility, and AI Search
GEO / llms.txt visibility) against https://audit.ii-x.com.
"""
from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request
from typing import Any, Dict, Optional

SERVER_NAME = "launchshield-audit"
SERVER_VERSION = "1.0.0"
PROTOCOL_VERSION = "2024-11-05"
DEFAULT_BASE_URL = os.environ.get("LAUNCHSHIELD_BASE_URL", "https://audit.ii-x.com").rstrip("/")

TOOLS = [
    {
        "name": "launchshield_audit_url",
        "description": (
            "Run a 25-point deterministic launch readiness audit on any public website URL "
            "(HTTP security headers, /.env & secret leaks, Creem/Stripe payment approval policies, "
            "EAA/WCAG accessibility basics, and AI Search GEO / llms.txt visibility). "
            "Returns a 0-100 score, letter grade, 5-pillar breakdown, shareable report URL, and SVG badge."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "url": {"type": "string", "description": "Public website URL to audit (e.g. https://example.com)"},
                "unlock_key": {"type": "string", "description": "Optional LaunchShield unlock key (ls_live_...) to unlock all 25 fix snippets"},
            },
            "required": ["url"],
        },
    },
    {
        "name": "launchshield_get_report",
        "description": "Fetch an existing LaunchShield audit report by report_id.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "report_id": {"type": "string", "description": "12-character LaunchShield report_id"},
                "unlock_key": {"type": "string", "description": "Optional unlock key (ls_live_...)"},
            },
            "required": ["report_id"],
        },
    },
]


def _api_call(method: str, path: str, payload: Optional[Dict[str, Any]] = None, unlock_key: str = "") -> Dict[str, Any]:
    headers = {"User-Agent": f"{SERVER_NAME}/{SERVER_VERSION}", "Accept": "application/json"}
    key = (unlock_key or os.environ.get("LAUNCHSHIELD_UNLOCK_KEY", "")).strip()
    if key:
        headers["X-Unlock-Key"] = key
    data = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(f"{DEFAULT_BASE_URL}{path}", data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=35) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read(600).decode("utf-8", "replace")
        raise RuntimeError(f"HTTP {exc.code}: {detail}") from None
    except Exception as exc:
        raise RuntimeError(str(exc)) from None


def _send(obj: Dict[str, Any]) -> None:
    sys.stdout.write(json.dumps(obj, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def handle_message(msg: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    mid = msg.get("id")
    method = msg.get("method", "")
    params = msg.get("params") or {}

    if method == "notifications/initialized":
        return None
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": mid,
            "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {}},
                "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
            },
        }
    if method == "ping":
        return {"jsonrpc": "2.0", "id": mid, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": mid, "result": {"tools": TOOLS}}
    if method == "tools/call":
        name = params.get("name", "")
        args = params.get("arguments") or {}
        try:
            if name == "launchshield_audit_url":
                url = str(args.get("url") or "").strip()
                if not url:
                    raise ValueError("Missing required parameter 'url'.")
                res = _api_call("POST", "/api/v1/audit", {"url": url}, unlock_key=str(args.get("unlock_key") or ""))
            elif name == "launchshield_get_report":
                rid = str(args.get("report_id") or "").strip()
                if not rid:
                    raise ValueError("Missing required parameter 'report_id'.")
                res = _api_call("GET", f"/api/v1/report/{rid}", unlock_key=str(args.get("unlock_key") or ""))
            else:
                return {
                    "jsonrpc": "2.0",
                    "id": mid,
                    "result": {"isError": True, "content": [{"type": "text", "text": f"Unknown tool: {name}"}]},
                }
            return {
                "jsonrpc": "2.0",
                "id": mid,
                "result": {"content": [{"type": "text", "text": json.dumps(res, indent=2, ensure_ascii=False)}]},
            }
        except Exception as exc:
            return {
                "jsonrpc": "2.0",
                "id": mid,
                "result": {"isError": True, "content": [{"type": "text", "text": str(exc)}]},
            }
    return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": f"Method not found: {method}"}}


def main() -> int:
    sys.stderr.write(f"[{SERVER_NAME}] ready ({SERVER_VERSION}, stdio)\n")
    sys.stderr.flush()
    for line in sys.stdin:
        s = line.strip()
        if not s:
            continue
        try:
            msg = json.loads(s)
        except ValueError:
            _send({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}})
            continue
        resp = handle_message(msg)
        if resp is not None:
            _send(resp)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
