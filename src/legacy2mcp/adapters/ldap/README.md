# LDAP / Active Directory adapter (`type: ldap`)

Looks up people and groups, read-only, never returning secret attributes.

Read-only by default: anything that can change the backend stays hidden unless the config sets `allow_write_operations: true`, and every call is audit-logged.

## Files

| File | What it is |
| --- | --- |
| [`adapter.py`](adapter.py) | the adapter: discovers tools and runs calls |
| [`settings.py`](settings.py) | its config model (what's allowed under `config:`), re-exported from `legacy2mcp.config` |

## Tests

In [`tests/adapters/ldap/`](../../../../tests/adapters/ldap/):

- [`test_ldap_adapter.py`](../../../../tests/adapters/ldap/test_ldap_adapter.py)

## Example configs

- [`examples/ldap/`](../../../../examples/ldap/)

## Docs

- Setup: [Look people and groups up in LDAP or Active Directory](../../../../docs/configuration.md#look-people-and-groups-up-in-ldap-or-active-directory)
- Security: [LDAP adapter](../../../../docs/security.md#ldap-adapter)
- Adding or changing an adapter: [docs/adding-an-adapter.md](../../../../docs/adding-an-adapter.md)
