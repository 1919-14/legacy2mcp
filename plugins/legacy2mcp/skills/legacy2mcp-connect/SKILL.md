---
name: legacy2mcp-connect
description: >-
  Point legacy2mcp at one existing system (a SOAP/WSDL URL, a REST API base
  URL, a plain website with no API docs, or a live database) and generate a
  reviewed, read-only MCP server config for it. Use when the user gives a
  WSDL, an API URL, a website or a database and wants an AI agent to be able
  to call it.
---

# Connect a system with legacy2mcp

Turn one existing system into an MCP server config, then show the user what
was found before anything is trusted. Generating a config never calls the
system's operations: `init` only reads the WSDL, the OpenAPI spec, the HTML
pages or the database catalog.

## 1. Check the tool is available

Run `legacy2mcp --version`. If it isn't installed, use `uvx legacy2mcp ...`
in every command below (no install needed), or `pip install legacy2mcp`.
For a database, the driver comes from an extra, for example
`pip install "legacy2mcp[db-postgres]"`; `legacy2mcp doctor` prints the exact
fix for anything missing.

## 2. Pick the source and run `init`

Ask for the URL or database if the user hasn't given one. Always pass
`--no-chat` (it would otherwise try to open a browser page).

| The user has | Command |
|---|---|
| A WSDL (SOAP) | `legacy2mcp init --wsdl-url "<url>?wsdl" --out config.yaml --no-chat` |
| A REST API | `legacy2mcp init --rest-url "<base url>" --out config.yaml --no-chat` |
| A website with no API docs | `legacy2mcp init --webpage-url "<url>" --out config.yaml --no-chat` |
| A saved HTML page (behind a login) | `legacy2mcp init --html-file page.html --out config.yaml --no-chat` |
| A database | `legacy2mcp init --db-dialect <postgres\|mssql\|oracle\|mysql\|sqlite\|...> --db-dsn-env DB_DSN --out config.yaml --no-chat` |
| A Postman collection, OpenAPI file, FHIR server or stored procedures | `legacy2mcp discover ...` first (see `legacy2mcp discover --help`), then `legacy2mcp init --from-contract contract.yaml` |

Rules:

- **Never put a password, token or connection string on the command line or
  in the config.** Credentials are read from environment variables, and only
  the variable's name is written (`--db-dsn-env`, `password_env`,
  `token_env`). Ask the user to set the variable themselves.
- For a database, `init` writes every table as select-only. Use
  `--db-tables a,b,c` to limit it to the tables the user actually needs.
- A crawled website (`--webpage-url`) gives low-confidence operations that
  all need review. Say so.

## 3. Show what was found

Run `legacy2mcp inspect --config config.yaml` and summarize the tools for
the user: name, what each does, and its inputs. Then read the `# TODO`
comments in `config.yaml` and list each one in plain words. The HTML report
written next to the config (`config.html`) explains the same in more detail.

## 4. Keep it safe

- Write-like operations stay hidden unless `allow_write_operations: true`
  is set. Never set it yourself. If the user wants a write tool, explain
  what it would change and let them decide and edit the config.
- Every tool call is audit-logged to `./legacy2mcp-audit.log`.
- Don't run `legacy2mcp run` to "test" the server: it waits for an MCP
  client on stdio. To use the server, follow the `legacy2mcp-wire` skill.

Finish by telling the user which tools are exposed, which TODOs they still
need to resolve, and that the next step is wiring it into their MCP client.
