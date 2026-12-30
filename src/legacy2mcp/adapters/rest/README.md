# REST APIs adapter (`type: rest`)

Calls reviewed endpoints of a REST API, generated from OpenAPI/Swagger, Postman, HAR or a repo scan.

Read-only by default: anything that can change the backend stays hidden unless the config sets `allow_write_operations: true`, and every call is audit-logged.

## Files

| File | What it is |
| --- | --- |
| [`adapter.py`](adapter.py) | the adapter: discovers tools and runs calls |
| [`settings.py`](settings.py) | its config model (what's allowed under `config:`), re-exported from `legacy2mcp.config` |

## Tests

In [`tests/adapters/rest/`](../../../../tests/adapters/rest/):

- [`test_rest_adapter.py`](../../../../tests/adapters/rest/test_rest_adapter.py)
- [`test_rest_api_key_auth.py`](../../../../tests/adapters/rest/test_rest_api_key_auth.py)

## Example configs

- [`examples/rest/`](../../../../examples/rest/)

## Docs

- Setup: [Point it at your own REST API](../../../../docs/configuration.md#point-it-at-your-own-rest-api)
- Security: [REST adapter + `legacy2mcp init`](../../../../docs/security.md#rest-adapter--legacy2mcp-init)
- Adding or changing an adapter: [docs/adding-an-adapter.md](../../../../docs/adding-an-adapter.md)
