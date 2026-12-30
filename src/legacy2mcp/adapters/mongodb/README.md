# MongoDB adapter (`type: mongodb`)

Finds documents in allowlisted collections with typed filters.

Read-only by default: anything that can change the backend stays hidden unless the config sets `allow_write_operations: true`, and every call is audit-logged.

## Files

| File | What it is |
| --- | --- |
| [`adapter.py`](adapter.py) | the adapter: discovers tools and runs calls |
| [`settings.py`](settings.py) | its config model (what's allowed under `config:`), re-exported from `legacy2mcp.config` |

## Tests

In [`tests/adapters/mongodb/`](../../../../tests/adapters/mongodb/):

- [`test_mongodb_adapter.py`](../../../../tests/adapters/mongodb/test_mongodb_adapter.py)
- [`test_mongodb_init.py`](../../../../tests/adapters/mongodb/test_mongodb_init.py)

## Example configs

- [`examples/mongodb/`](../../../../examples/mongodb/)

## Docs

- Setup: [Point it at a MongoDB database](../../../../docs/configuration.md#point-it-at-a-mongodb-database)
- Security: [MongoDB adapter](../../../../docs/security.md#mongodb-adapter)
- Adding or changing an adapter: [docs/adding-an-adapter.md](../../../../docs/adding-an-adapter.md)
