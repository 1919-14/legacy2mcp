# legacy2mcp plugin

Agent skills that drive [legacy2mcp](https://github.com/OWASP/legacy2mcp) from
inside your coding agent:

| Skill | What it does |
|---|---|
| `legacy2mcp` | What legacy2mcp is, every source type, and its safety rules |
| `legacy2mcp-connect` | Point at a WSDL, REST API, website or database, generate a read-only config and review what was found |
| `legacy2mcp-analyze` | Analyze a local codebase offline, explain its flows and risks, and generate a server for the approved ones |
| `legacy2mcp-wire` | Add the generated server to Claude Code, Claude Desktop, Cursor, Codex, Gemini / Antigravity CLI, Grok Build or VS Code |

The plugin ships skills only, no MCP server: each user's server comes from
their own `config.yaml`, which `legacy2mcp-wire` connects. The skills run the
CLI with `uvx legacy2mcp`, so nothing needs installing first (or
`pip install legacy2mcp`).

This folder follows the [Agent Plugins](https://agent-plugins.org/specification)
format (`plugin.json` plus `skills/`), with a Claude Code manifest in
`.claude-plugin/plugin.json`.

## Install

**Claude Code**

```bash
claude plugin marketplace add OWASP/legacy2mcp
claude plugin install legacy2mcp@legacy2mcp
```

The skills then run as `/legacy2mcp:legacy2mcp-connect` and so on, or on
their own when a request matches.

**OpenAI Codex**

```bash
codex plugin marketplace add OWASP/legacy2mcp
```

Then install `legacy2mcp` from the Plugins Directory in the ChatGPT desktop
app.

**Cursor and Grok Build**

Both read the Agent Plugins format in this folder. Install it from their
plugin marketplace once it's listed there. Until then, for Cursor, clone this
repo and symlink this folder into `~/.cursor/plugins/local/`.

**Gemini CLI and Antigravity CLI**

```bash
gemini extensions install https://github.com/OWASP/legacy2mcp
```

This installs the repository root's `gemini-extension.json`, which loads
`GEMINI.md` as context.

**OpenClaw**

The skills follow the Agent Skills format, so they can be published to
ClawHub (`clawhub skill publish ./skills/legacy2mcp`) and installed from there.

## Versions

`plugin.json`, `.claude-plugin/plugin.json`, the root
`.claude-plugin/marketplace.json` and `gemini-extension.json` carry the same
version as the Python package. `tests/test_plugin_manifests.py` fails if they
drift apart.
