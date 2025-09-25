## What CrewAI gives you without writing a tool yourself

* **File read/write**: `FileReadTool`, `FileWriteTool`
* **Directory listing**: `DirectoryReadTool`
* **Folder search**: `DirectorySearchTool` (semantic search, marked experimental)
* All available via `crewai-tools` package, no custom tool code needed.

---

## What AutoGen gives you (without writing tools)

* **File read/write**: via **Code Executors** (Local/Docker/Jupyter) using a `work_dir`.
* **Folder search & browsing**: via **FileSurfer** (extension) with a `base_path` constraint.
* **Alternative**: connect an **MCP filesystem server** through AutoGen’s MCP client/workbench for structured file ops.

---

## Side-by-side (functionality only)

| Functionality              | CrewAI                                               | AutoGen                                                                   |
| -------------------------- | ---------------------------------------------------- | ------------------------------------------------------------------------- |
| **Read/write local files** | Yes — `FileReadTool`, `FileWriteTool`                | Yes — Code Executors or FileSurfer                                        |
| **Search across a folder** | Yes — `DirectorySearchTool` (semantic, experimental) | Yes — FileSurfer (browse/read) or MCP (with search if server supports it) |
