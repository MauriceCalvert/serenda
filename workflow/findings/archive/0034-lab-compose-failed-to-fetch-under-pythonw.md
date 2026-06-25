---
id: 34
slug: lab-compose-failed-to-fetch-under-pythonw
severity: high
scope: lab/serve
rules: []
disposition: implemented
blocked_by: []
---

# Lab "compose" fails with "Failed to fetch" when the server runs under pythonw.exe

## Repro

The lab is normally launched detached, with no console
(`pythonw.exe tools/lab/serve.py`). In that configuration `sys.stderr`
is `None`. Every GET and POST works **except** `/api/compose`, which
closes the connection without a response — the browser reports "Failed
to fetch".

```
# detached, no console — the real launch
Start-Process pythonw.exe -ArgumentList "serve.py","--port","8765" \
  -WorkingDirectory tools/lab -WindowStyle Hidden

curl http://127.0.0.1:8765/api/meta            # HTTP 200
curl http://127.0.0.1:8765/api/preset -d '{...}'  # HTTP 200
curl -X POST http://127.0.0.1:8765/api/compose -d '{"brief":{"genre":"invention"},"seeds":[42]}'
#   -> Empty reply from server  (HTTP 000)
```

Run the same `serve.py` under `python.exe` (console attached, valid
`sys.stderr`) and `/api/compose` works fine — which is why it passes
when launched from a terminal during development but fails for the
operator's detached server.

## Cause

`LabHandler.log_message` (tools/lab/serve.py) logs **only**
`/api/compose` requests, to cut polling/static noise:

```python
def log_message(self, format, *args):
    if args and "/api/compose" in str(args[0]):
        super().log_message(format, *args)
```

`BaseHTTPRequestHandler.log_message` does `sys.stderr.write(...)`
unconditionally. `log_message` is reached via `log_request`, which
`send_response` calls **before** the body is written. Under
`pythonw.exe`, `sys.stderr is None`, so the write raises
`AttributeError` inside `send_response`, aborts the handler mid-
response, and the socket closes with nothing sent. Because the override
gates on `/api/compose`, this is the only route that crashes; every
other route never reaches the stderr write.

A logging side-effect must never be able to kill a request.

## Resolution

`log_message` now early-returns when `sys.stderr is None` (and still
early-returns for non-compose routes). Added `import sys`. Detached
`pythonw.exe` now returns `{"job": "..."}` on `/api/compose` as
expected.

Regression test `tests/serve_test.py::check_log_message_compose_survives_no_stderr`
drives `log_message` with `sys.stderr = None` and a `/api/compose`
request line; it fails with the original `AttributeError` against the
pre-fix code and passes after. Full suite green (479 passed, 1 xfailed).
