"""Read-only PDF adapter."""

from __future__ import annotations

import asyncio
import fnmatch
import threading
from pathlib import Path
from typing import Any

from legacy2mcp.adapters.base import AdapterError, BaseAdapter, ToolDefinition
from legacy2mcp.adapters.pdf.settings import PdfAdapterSettings


class PdfAdapter(BaseAdapter):
    adapter_type = "pdf"

    def __init__(self, settings: PdfAdapterSettings, adapter_id: str = "manuals"):
        # Tests construct with settings only; registry will pass id later.
        if isinstance(settings, str):  # adapter_id, settings order
            settings, adapter_id = adapter_id, settings  # type: ignore
        super().__init__(adapter_id, settings.model_dump())
        self.settings = settings
        self.root = Path(settings.root).expanduser().resolve()
        self._cache = {}
        self._timed_out = set()
        self._lock = threading.Lock()
        self._slots = threading.BoundedSemaphore(2)
        self._cache_bytes = 0

    def _resolve(self, document: str) -> Path:
        if Path(document).is_absolute() or ".." in Path(document).parts:
            raise AdapterError("Document must be a name from list_documents, inside root.")
        path = (self.root / document).resolve()
        if self.root not in path.parents and path != self.root:
            raise AdapterError("Document escapes root.")
        rel = path.relative_to(self.root).as_posix()
        if not any(
            fnmatch.fnmatch(rel, pat)
            or fnmatch.fnmatch(rel, pat.replace("**/", ""))
            or fnmatch.fnmatch(path.name, pat)
            for pat in self.settings.include
        ):
            raise AdapterError("Document does not match include.")
        if not path.is_file():
            raise AdapterError("Document not found.")
        if path.stat().st_size > self.settings.max_file_bytes:
            raise AdapterError("File over max_file_bytes.")
        return path

    def list_documents(self):
        docs = []
        for pat in self.settings.include:
            for p in self.root.glob(pat):
                try:
                    rp = p.resolve()
                    if self.root in rp.parents:
                        docs.append(rp.relative_to(self.root).as_posix())
                except Exception:
                    pass
        return sorted(set(docs))

    def _parse(self, path: Path):
        try:
            from pypdf import PdfReader
        except ImportError as exc:
            raise AdapterError("Install legacy2mcp[pdf]") from exc
        try:
            reader = PdfReader(str(path))
            if reader.is_encrypted:
                raise AdapterError("Encrypted PDF not supported.")
            pages = [(page.extract_text() or "") for page in reader.pages]
        except AdapterError:
            raise
        except Exception as exc:
            raise AdapterError(f"Corrupt PDF: {exc}") from exc
        if pages and not any(p.strip() for p in pages):
            # image-only: return marker page
            return ["no text layer (scanned?)"]
        return pages

    def _pages(self, document: str):
        path = self._resolve(document)
        st = path.stat()
        key = (str(path), st.st_size, st.st_mtime_ns)
        with self._lock:
            if key in self._cache:
                return self._cache[key]
            if key in self._timed_out:
                raise AdapterError("PDF parse timed out previously; file unchanged.")
        if not self._slots.acquire(blocking=False):
            raise AdapterError("Too many PDF parses in progress.")
        result = {}

        def run():
            try:
                result["pages"] = self._parse(path)
            except Exception as exc:
                result["error"] = exc
            finally:
                self._slots.release()

        thread = threading.Thread(target=run, daemon=True)
        thread.start()
        thread.join(self.settings.timeout_seconds)
        if thread.is_alive():
            with self._lock:
                self._timed_out.add(key)
            raise AdapterError("PDF parse timed out.")
        if "error" in result:
            raise result["error"]
        pages = result["pages"]
        size = sum(len(x.encode()) for x in pages)
        with self._lock:
            if size <= 5_000_000:
                while self._cache and (len(self._cache) >= 20 or self._cache_bytes + size > 5_000_000):
                    old = next(iter(self._cache))
                    self._cache_bytes -= sum(len(x.encode()) for x in self._cache.pop(old))
                self._cache[key] = pages
                self._cache_bytes += size
        return pages

    def read_pages(self, document: str, from_page: int = 1, to_page: int | None = None):
        pages = self._pages(document)
        if from_page < 1 or from_page > len(pages):
            raise AdapterError("Page out of range.")
        end = to_page or from_page
        cut = False
        if end - from_page + 1 > self.settings.max_pages_per_call:
            end = from_page + self.settings.max_pages_per_call - 1
            cut = True
        end = min(end, len(pages))
        text = "\n".join(pages[from_page - 1 : end])
        if len(text.encode()) > self.settings.max_bytes_per_call:
            text = text.encode()[: self.settings.max_bytes_per_call].decode(errors="ignore")
            cut = True
        return {
            "document": document,
            "from_page": from_page,
            "to_page": end,
            "text": text,
            "cut": cut,
            "note": "Result cut." if cut else "",
        }

    def search(self, query: str, document: str | None = None):
        docs = [document] if document else self.list_documents()
        results = []
        cut = False
        for doc in docs:
            for i, page in enumerate(self._pages(doc), 1):
                idx = page.lower().find(query.lower())
                if idx >= 0:
                    if len(results) >= self.settings.max_search_results:
                        cut = True
                        break
                    results.append(
                        {
                            "document": doc,
                            "page": i,
                            "snippet": page[max(0, idx - 40) : idx + 80],
                            "cut": False,
                        }
                    )
        if cut and results:
            results[-1]["cut"] = True
            results[-1]["note"] = "Result cut."
        return results

    def discover_tools(self) -> list[ToolDefinition]:
        return [
            ToolDefinition(
                name=f"{self.adapter_id}_list_documents",
                description="List PDFs",
                input_schema={"type": "object", "properties": {}},
                metadata={"side_effect": "read"},
            ),
            ToolDefinition(
                name=f"{self.adapter_id}_read_pages",
                description="Read PDF pages",
                input_schema={
                    "type": "object",
                    "properties": {
                        "document": {"type": "string"},
                        "from_page": {"type": "integer"},
                        "to_page": {"type": "integer"},
                    },
                    "required": ["document"],
                },
                metadata={"side_effect": "read"},
            ),
            ToolDefinition(
                name=f"{self.adapter_id}_search",
                description="Search PDFs",
                input_schema={
                    "type": "object",
                    "properties": {"query": {"type": "string"}, "document": {"type": "string"}},
                    "required": ["query"],
                },
                metadata={"side_effect": "read"},
            ),
        ]

    async def invoke(self, tool_name: str, arguments: dict[str, Any]) -> Any:
        if tool_name.endswith("_list_documents"):
            return await asyncio.to_thread(self.list_documents)
        if tool_name.endswith("_read_pages"):
            return await asyncio.to_thread(
                self.read_pages,
                arguments["document"],
                arguments.get("from_page", 1),
                arguments.get("to_page"),
            )
        if tool_name.endswith("_search"):
            return await asyncio.to_thread(
                self.search, arguments["query"], arguments.get("document")
            )
        raise AdapterError("Unknown tool")
