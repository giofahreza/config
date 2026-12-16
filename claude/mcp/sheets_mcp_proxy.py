#!/usr/bin/env python3
"""Bridge Claude Code's stdio MCP transport to Google's Sheets MCP endpoint.

Claude Code accepts fixed HTTP headers, while the Codex setup uses gcloud-backed
headers. This bridge obtains renewable gcloud credentials and forwards each
JSON-RPC message over Streamable HTTP.
"""

from __future__ import annotations

import json
import subprocess
import sys
import time
import urllib.error
import urllib.request
from typing import Any


ENDPOINT = "https://sheetsmcp.googleapis.com/mcp/v1"
HTTP_TIMEOUT_SECONDS = 300
TOKEN_CACHE_SECONDS = 240
protocol_version: str | None = None
session_id: str | None = None
quota_project: str | None = None
access_token: str | None = None
token_refresh_at = 0.0


def gcloud_value(*args: str) -> str:
    try:
        result = subprocess.run(
            ["gcloud", *args],
            check=True,
            capture_output=True,
            text=True,
        )
    except (OSError, subprocess.CalledProcessError) as exc:
        raise RuntimeError("Could not read the active gcloud credentials/project") from exc
    return result.stdout.strip()


def auth_headers() -> dict[str, str]:
    global access_token, quota_project, token_refresh_at

    now = time.monotonic()
    if not access_token or now >= token_refresh_at:
        access_token = gcloud_value("auth", "print-access-token")
        token_refresh_at = now + TOKEN_CACHE_SECONDS
    if not access_token:
        raise RuntimeError("gcloud returned an empty access token")

    if quota_project is None:
        quota_project = gcloud_value("config", "get-value", "project")
    if not quota_project or quota_project == "(unset)":
        raise RuntimeError("Set an active gcloud project before using the Sheets MCP")
    return {
        "Authorization": f"Bearer {access_token}",
        "X-Goog-User-Project": quota_project,
    }


def parse_response(body: bytes, content_type: str) -> list[dict[str, Any]]:
    if not body:
        return []

    if "text/event-stream" in content_type:
        messages: list[dict[str, Any]] = []
        event_data: list[str] = []
        for line in body.decode("utf-8", errors="replace").splitlines() + [""]:
            if line.startswith("data:"):
                event_data.append(line[5:].lstrip())
            elif not line and event_data:
                raw = "\n".join(event_data)
                event_data.clear()
                try:
                    value = json.loads(raw)
                except json.JSONDecodeError:
                    continue
                if isinstance(value, dict):
                    messages.append(value)
        return messages

    try:
        value = json.loads(body)
    except json.JSONDecodeError:
        return []
    if isinstance(value, dict):
        return [value]
    if isinstance(value, list):
        return [item for item in value if isinstance(item, dict)]
    return []


def rpc_error(message_id: Any, text: str) -> dict[str, Any]:
    return {
        "jsonrpc": "2.0",
        "id": message_id,
        "error": {"code": -32000, "message": text},
    }


def send_remote(message: dict[str, Any]) -> list[dict[str, Any]]:
    global protocol_version, session_id

    method = message.get("method")
    if method == "initialize":
        protocol_version = message.get("params", {}).get("protocolVersion")

    headers = {
        "Accept": "application/json, text/event-stream",
        "Content-Type": "application/json",
        **auth_headers(),
    }
    if protocol_version:
        headers["MCP-Protocol-Version"] = protocol_version
    if session_id:
        headers["Mcp-Session-Id"] = session_id

    request = urllib.request.Request(
        ENDPOINT,
        data=json.dumps(message).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=HTTP_TIMEOUT_SECONDS) as response:
            status = response.status
            response_headers = response.headers
            body = response.read()
    except urllib.error.HTTPError as response:
        status = response.code
        response_headers = response.headers
        body = response.read()
        response.close()
    except (OSError, urllib.error.URLError) as exc:
        if "id" in message:
            return [rpc_error(message.get("id"), f"Sheets MCP request failed: {type(exc).__name__}")]
        return []

    session_id = response_headers.get("Mcp-Session-Id", session_id)
    messages = parse_response(body, response_headers.get("Content-Type", ""))
    if messages:
        return messages

    if "id" in message and status >= 400:
        return [rpc_error(message.get("id"), f"Sheets MCP returned HTTP {status} without a JSON-RPC response")]
    return []


def write_message(message: dict[str, Any]) -> None:
    sys.stdout.write(json.dumps(message, separators=(",", ":"), ensure_ascii=False) + "\n")
    sys.stdout.flush()


def main() -> None:
    for line in sys.stdin:
        if not line.strip():
            continue
        try:
            incoming = json.loads(line)
        except json.JSONDecodeError:
            write_message(rpc_error(None, "Invalid JSON-RPC message"))
            continue

        messages = incoming if isinstance(incoming, list) else [incoming]
        responses: list[dict[str, Any]] = []
        for message in messages:
            if not isinstance(message, dict):
                continue
            try:
                result = send_remote(message)
            except RuntimeError as exc:
                result = [rpc_error(message.get("id"), str(exc))] if "id" in message else []
                print(f"Sheets MCP auth error: {exc}", file=sys.stderr, flush=True)
            if "id" in message:
                responses.extend(result)

        for response in responses:
            write_message(response)


if __name__ == "__main__":
    main()
