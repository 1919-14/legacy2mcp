# PDFs (`type: pdf`)

Read-only PDF tools. Code in [`src/legacy2mcp/adapters/pdf/`](../../src/legacy2mcp/adapters/pdf/).

## Setup
```bash
pip install "legacy2mcp[pdf]"
legacy2mcp init manuals/ --out config.yaml
legacy2mcp init manual.pdf --out config.yaml
```
Single file init writes root as its folder and include as its file name. Folder init uses `**/*.pdf`.

```yaml
adapters:
  - id: manuals
    type: pdf
    config:
      root: ./manuals
      include: ["**/*.pdf"]
      timeout_seconds: 10
      max_pages_per_call: 20
      max_file_bytes: 52428800
      max_bytes_per_call: 200000
      max_search_results: 20
```

## Tools
| Tool | What it does |
| --- | --- |
| `<id>_list_documents` | Lists PDFs under root matching include. |
| `<id>_read_pages` | Reads pages, 1-based. |
| `<id>_search` | Case-insensitive substring search returning document, page, snippet. |

Cut results say they are cut. Files are re-read when size or mtime changes.

## Limits
No OCR. Encrypted files are refused. Image-only PDFs return no text layer note. Timed-out parse threads keep running until exit, but do not block shutdown and unchanged timed-out files are not retried. Text spacing from PDF extraction can affect search.

Parse threads capped at 2. Cache bounded 20 entries / 5 MB. Compressed PDFs can use more memory than file size.
