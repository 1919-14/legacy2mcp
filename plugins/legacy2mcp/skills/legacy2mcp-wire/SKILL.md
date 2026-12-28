---
name: legacy2mcp-wire
description: >-
  Connect a generated legacy2mcp config.yaml to an MCP client (Claude Code,
  Claude Desktop, Cursor, Codex, Gemini or Antigravity CLI, Grok Build, VS
  Code) so the agent can call its tools. Use after legacy2mcp init or
  generate has written a config, or when the user asks how to use their
  legacy2mcp server from an AI app.
---

# Wire a legacy2mcp server into an MCP client

The client starts the server itself over stdio with
`legacy2mcp run --config <absolute path to config.yaml>`. Running that
command by hand only waits for a client, so don't.

## 1. Check the config first

Run `legacy2mcp inspect --config config.yaml`. If it fails or lists no
tools, fix that before wiring anything. Get the config's **absolute path**:
clients start servers from their own working directory.

If `legacy2mcp` isn't installed, use `uvx` as the command and put
`legacy2mcp` first in the arguments, as in the examples below.

## 2. Add it to the user's client

Use a short server name, such as the system's name (`billing`, `orders`).

**Claude Code** (one command):

```bash
claude mcp add billing -- uvx legacy2mcp run --config /abs/path/config.yaml
```

**Claude Desktop, Cursor, Gemini / Antigravity CLI, Grok Build and most
other clients** take the same JSON shape, in their own config file
(Claude Desktop: `claude_desktop_config.json`; Cursor: `.cursor/mcp.json`;
Gemini CLI: `.gemini/settings.json`):

```json
{
  "mcpServers": {
    "billing": {
      "command": "uvx",
      "args": ["legacy2mcp", "run", "--config", "/abs/path/config.yaml"]
    }
  }
}
```

**VS Code** (`.vscode/mcp.json`) uses `"servers"` instead of
`"mcpServers"`, with the same entry plus `"type": "stdio"`.

**Codex** (`~/.codex/config.toml`):

```toml
[mcp_servers.billing]
command = "uvx"
args = ["legacy2mcp", "run", "--config", "/abs/path/config.yaml"]
```

Merge into an existing file rather than overwriting it, and show the user
the change. Secrets stay in environment variables: if the config reads one
(`password_env`, `token_env`, `--db-dsn-env`), tell the user to set it in
the environment the client starts from, or in the entry's `env` block. Never
write the secret value into a file yourself.

## 3. Confirm

Ask the user to restart or reload the client, then check that the tools
appear (in Claude Code: `/mcp`). Remind them that write tools stay hidden
unless they set `allow_write_operations: true` themselves, and that every
call is logged to `legacy2mcp-audit.log` in the server's working directory.
