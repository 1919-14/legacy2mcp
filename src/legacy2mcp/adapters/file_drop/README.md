# SFTP / FTP file drops adapter (`type: file_drop`)

Lists and reads CSV and fixed-width files in allowlisted SFTP, FTPS or FTP folders and, when allowed, delivers new ones.

Read-only by default: anything that can change the backend stays hidden unless the config sets `allow_write_operations: true`, and every call is audit-logged.

## Files

| File | What it is |
| --- | --- |
| [`adapter.py`](adapter.py) | the adapter: discovers tools and runs calls |
| [`settings.py`](settings.py) | its config model (what's allowed under `config:`), re-exported from `legacy2mcp.config` |

## Tests

In [`tests/adapters/file_drop/`](../../../../tests/adapters/file_drop/):

- [`test_file_drop_adapter.py`](../../../../tests/adapters/file_drop/test_file_drop_adapter.py)

## Example configs

- [`examples/file_drop/`](../../../../examples/file_drop/)

## Docs

- Setup: [Point it at SFTP or FTP file drops](../../../../docs/configuration.md#point-it-at-sftp-or-ftp-file-drops)
- Security: [File drop adapter (SFTP and FTP)](../../../../docs/security.md#file-drop-adapter-sftp-and-ftp)
- Adding or changing an adapter: [docs/adding-an-adapter.md](../../../../docs/adding-an-adapter.md)
