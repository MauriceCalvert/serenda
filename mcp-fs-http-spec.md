# MCP Filesystem HTTP Server — Specification

## Purpose

Test whether Claude Desktop's ~5-8KB tool response failures are caused by
stdio transport or by Claude Desktop's internal tool response handling.

Build a minimal MCP filesystem server that speaks Streamable HTTP directly,
bypassing stdio entirely. Connect Claude Desktop to it via the custom
connector mechanism (Settings → Connectors), which uses native HTTP — no
mcp-remote bridge, no stdio pipe.

## Success Criterion

Can Claude Desktop reliably read and write files >20KB through this server?
If yes, stdio was the bottleneck. If no, the problem is inside Claude Desktop.

## Architecture

```
Claude Desktop  ──HTTP──>  localhost:8099/mcp  ──>  FastMCP server  ──>  disk
```

No stdio anywhere in the chain. The server is a standalone Python process.

## Technology

- Python 3.14
- `fastmcp` package (PyPI: `fastmcp`)
- No virtual environment (system-wide install per project convention)
- No external dependencies beyond fastmcp

## Installation

```
pip install fastmcp --break-system-packages
```

## Server Location

```
D:\projects\tools\mcp-fs-http\server.py
```

## Configuration

### Server config

A YAML file at `D:\projects\tools\mcp-fs-http\config.yaml`:

```yaml
port: 8099
host: 127.0.0.1
allowed_roots:
  - D:\projects\Barok
  - D:\projects\tools
max_file_size_kb: 500
```

- `allowed_roots`: list of directory trees the server may access.
  All path arguments to tools must resolve to a path under one of these roots.
  Reject with a clear error if not.
- `max_file_size_kb`: refuse to read or write files larger than this.
- `host`: bind address. Always localhost.
- `port`: HTTP port.

### Claude Desktop config

Add as a custom connector in Claude Desktop:
- Settings → Connectors → Add Custom Connector
- URL: `http://127.0.0.1:8099/mcp`
- Name: `brava-fs`
- No authentication required (localhost only)

If custom connectors require OAuth or refuse bare localhost URLs, fall back to
the claude_desktop_config.json approach:

```json
{
  "mcpServers": {
    "brava-fs": {
      "type": "url",
      "url": "http://127.0.0.1:8099/mcp"
    }
  }
}
```

If neither of those works, last resort with mcp-remote (this reintroduces
stdio on the client side, which partially defeats the purpose, but may still
improve reliability if the HTTP segment handles chunking better):

```json
{
  "mcpServers": {
    "brava-fs": {
      "command": "npx",
      "args": ["mcp-remote", "http://127.0.0.1:8099/mcp"]
    }
  }
}
```

## Tools

Six tools. All paths are absolute. All paths validated against allowed_roots.

### 1. read_file

Read a file and return its contents as text.

Parameters:
- `path` (str, required): absolute path to file

Returns:
- `content` (str): file contents as UTF-8 text
- `size_bytes` (int): file size
- `path` (str): normalised absolute path

Errors:
- Path not under allowed_roots
- File not found
- File exceeds max_file_size_kb
- File is not valid UTF-8 (binary)

### 2. write_file

Write text content to a file. Creates parent directories if needed.
Overwrites existing files.

Parameters:
- `path` (str, required): absolute path
- `content` (str, required): text to write

Returns:
- `bytes_written` (int): number of bytes written
- `path` (str): normalised absolute path

Errors:
- Path not under allowed_roots
- Content exceeds max_file_size_kb
- Disk write failure

### 3. list_directory

List files and subdirectories in a directory.

Parameters:
- `path` (str, required): absolute path to directory
- `recursive` (bool, optional, default false): if true, list recursively
- `max_depth` (int, optional, default 3): max recursion depth when recursive

Returns:
- `entries` (list of objects):
  - `name` (str): filename
  - `path` (str): absolute path
  - `type` (str): "file" or "directory"
  - `size_bytes` (int): file size (0 for directories)
- `total_entries` (int): count

Errors:
- Path not under allowed_roots
- Directory not found

### 4. search_files

Search for files by name pattern (glob).

Parameters:
- `path` (str, required): root directory to search from
- `pattern` (str, required): glob pattern, e.g. "*.py", "test_*.py"
- `max_results` (int, optional, default 50): cap results

Returns:
- `matches` (list of objects):
  - `path` (str): absolute path
  - `size_bytes` (int): file size
- `total_matches` (int): count (may exceed max_results)

Errors:
- Path not under allowed_roots

### 5. search_content

Search file contents for a text string. Returns matching lines with context.

Parameters:
- `path` (str, required): root directory to search from
- `query` (str, required): text to search for (case-insensitive)
- `file_pattern` (str, optional, default "*"): glob filter for filenames
- `max_results` (int, optional, default 30): max matching files
- `context_lines` (int, optional, default 2): lines of context above and below each match

Returns:
- `matches` (list of objects):
  - `path` (str): absolute path
  - `hits` (list of objects):
    - `line_number` (int): 1-based
    - `line` (str): the matching line
    - `context_before` (list of str): preceding lines
    - `context_after` (list of str): following lines
- `total_files_matched` (int)

Errors:
- Path not under allowed_roots
- Binary files silently skipped

### 6. get_file_info

Get metadata about a file or directory without reading contents.

Parameters:
- `path` (str, required): absolute path

Returns:
- `path` (str): normalised absolute path
- `exists` (bool)
- `type` (str): "file", "directory", or "other"
- `size_bytes` (int)
- `modified` (str): ISO 8601 timestamp
- `created` (str): ISO 8601 timestamp

Errors:
- Path not under allowed_roots

## Security

- Bind to 127.0.0.1 only. Never 0.0.0.0.
- All path arguments resolved with `Path.resolve()` before checking against
  allowed_roots. This defeats symlink and `..` traversal attacks.
- No shell execution. No command running. File I/O only.
- No authentication (localhost-only assumption). Add a bearer token check
  later if needed.

## Error Handling

All errors returned as structured MCP tool errors with:
- `error` (str): short code, e.g. "PATH_NOT_ALLOWED", "FILE_NOT_FOUND",
  "FILE_TOO_LARGE", "NOT_UTF8", "DISK_ERROR"
- `message` (str): human-readable description

Never raise unhandled exceptions. Catch everything, return structured errors.

## Startup

```
python D:\projects\tools\mcp-fs-http\server.py
```

On startup, print:
- Bound address and port
- Allowed roots
- Max file size
- "Ready" confirmation

## Coding Conventions

- One file: `server.py`. Keep it under 300 lines if possible.
- Config loader in a separate function.
- Type hints on all function signatures (not loop variables).
- One parameter per line in function definitions.
- Assert preconditions (path validation) before I/O operations.
- No blank lines inside functions.
- Methods sorted alphabetically within any class.
- Constants at module top: `DEFAULT_PORT`, `DEFAULT_HOST`,
  `DEFAULT_MAX_FILE_SIZE_KB`, `DEFAULT_MAX_DEPTH`, `DEFAULT_MAX_RESULTS`,
  `DEFAULT_CONTEXT_LINES`.
- Docstrings: single-line for public functions.
- Inline comments only where logic is non-obvious.
- No Greek or special symbols.

## Testing Plan

After the server is running and connected to Claude Desktop:

1. **Small read**: ask Claude to read a file <1KB. Should work.
2. **Medium read**: ask Claude to read a file ~10KB. This is where stdio fails.
3. **Large read**: ask Claude to read a file ~50KB.
4. **Small write**: ask Claude to write ~1KB to a new file. Verify on disk.
5. **Medium write**: ask Claude to generate and write ~10KB. Verify.
6. **Large write**: ask Claude to generate and write ~30KB. Verify.
7. **Search**: ask Claude to find all .py files containing "class" in the
   Brava source tree.
8. **Directory listing**: ask Claude to list the Brava source tree recursively.

Record pass/fail and any error messages for each test. The key comparison is
tests 2-3 and 5-6 vs equivalent operations through Desktop Commander.
