# Claude Code MCP servers

`servers.json` is the tracked source for Claude Code's user-level MCP server
definitions. Claude keeps its active user MCP list in `~/.claude.json`, which
also contains private runtime state and login data, so that file remains local.

After editing `servers.json`, install the list with:

```sh
python3 ~/.claude/mcp/sync_servers.py
```

The sync replaces the user-level `mcpServers` list with the tracked list and
preserves the rest of Claude's private runtime config. MCP login tokens remain
managed by Claude and are not stored in this folder.
