# MQTT adapter (`type: mqtt`)

Reads the latest telemetry from configured MQTT topics and, when allowed, publishes to them.

Read-only by default: anything that can change the backend stays hidden unless the config sets `allow_write_operations: true`, and every call is audit-logged.

## Files

| File | What it is |
| --- | --- |
| [`adapter.py`](adapter.py) | the adapter: discovers tools and runs calls |
| [`settings.py`](settings.py) | its config model (what's allowed under `config:`), re-exported from `legacy2mcp.config` |

## Tests

In [`tests/adapters/mqtt/`](../../../../tests/adapters/mqtt/):

- [`test_mqtt_adapter.py`](../../../../tests/adapters/mqtt/test_mqtt_adapter.py)

## Example configs

- [`examples/mqtt/`](../../../../examples/mqtt/)

## Docs

- Setup: [Point it at MQTT telemetry](../../../../docs/configuration.md#point-it-at-mqtt-telemetry)
- Security: [MQTT adapter](../../../../docs/security.md#mqtt-adapter)
- Adding or changing an adapter: [docs/adding-an-adapter.md](../../../../docs/adding-an-adapter.md)
