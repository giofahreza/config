#!/usr/bin/env python3
"""Install the tracked MCP server list into Claude Code's user config."""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path


MANIFEST = Path(__file__).with_name("servers.json")
USER_CONFIG = Path.home() / ".claude.json"


def main() -> None:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    servers = manifest.get("mcpServers")
    if not isinstance(servers, dict):
        raise SystemExit(f"{MANIFEST} must contain an object named 'mcpServers'")

    config = json.loads(USER_CONFIG.read_text(encoding="utf-8"))
    config["mcpServers"] = servers

    fd, temp_name = tempfile.mkstemp(prefix=".claude.json.", dir=USER_CONFIG.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as temp_file:
            json.dump(config, temp_file, indent=2, ensure_ascii=False)
            temp_file.write("\n")
            temp_file.flush()
            os.fsync(temp_file.fileno())
        os.chmod(temp_name, 0o600)
        os.replace(temp_name, USER_CONFIG)
    except BaseException:
        try:
            os.unlink(temp_name)
        except FileNotFoundError:
            pass
        raise

    print(f"Installed {len(servers)} MCP servers from {MANIFEST} into {USER_CONFIG}")


if __name__ == "__main__":
    main()
