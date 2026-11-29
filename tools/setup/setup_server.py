"""Start Composer and reuse an existing setup-managed instance."""

import logging
import os
import re
import secrets
import subprocess
import time
from pathlib import Path
from urllib.error import URLError
from urllib.request import ProxyHandler, build_opener

from setup_process import REPORTS, ROOT, SetupError
from setup_python import PYTHON

_STATE = REPORTS / "composer-server.txt"
_LISTENING = re.compile(rb"Composer at http://127\.0\.0\.1:(\d+)/")
_STARTUP_LIMIT = 90


def _url(port: int) -> str:
    return f"http://127.0.0.1:{port}/"


def _ready(port: int, token: str) -> bool:
    opener = build_opener(ProxyHandler({}))
    try:  # lawcheck: L001 socket and HTTP failures are normal during readiness probes
        with opener.open(_url(port) + "setup-status", timeout=1) as reply:
            return reply.read(len(token) + 1) == token.encode("ascii")
    except (OSError, URLError):
        return False


def _existing_server() -> int | None:
    if not _STATE.is_file():
        return None
    fields = _STATE.read_text(encoding="ascii", errors="replace").split()
    if len(fields) != 2 or not re.fullmatch(r"[0-9]{1,5}", fields[0]) or not re.fullmatch(r"[a-f0-9]{32}", fields[1]):
        return None
    port, token = int(fields[0]), fields[1]
    return port if 0 < port <= 65535 and _ready(port, token) else None


def _wait_for_server(server: subprocess.Popen, report: Path, token: str) -> int:
    deadline = time.monotonic() + _STARTUP_LIMIT
    while server.poll() is None and time.monotonic() < deadline:
        marker = _LISTENING.search(report.read_bytes())
        if marker and _ready(port := int(marker[1]), token):
            return port
        time.sleep(0.25)
    raise SetupError(f"Composer did not become ready. See {report} and rerun setup.cmd.")


def _start_server() -> int:
    token = secrets.token_hex(16)
    report = REPORTS / f"composer-{token}.log"
    command = [str(PYTHON), "-u", str(ROOT / "tools/composer/serve.py"), "--port", "0", "--setup-token", token]
    with report.open("wb") as stream:
        server = subprocess.Popen(command, cwd=ROOT, stdin=subprocess.DEVNULL,
                                  stdout=stream, stderr=subprocess.STDOUT,
                                  creationflags=subprocess.CREATE_NO_WINDOW)
    ready = False
    try:  # lawcheck: L001 dispose of an owned server on startup failure or interruption
        port = _wait_for_server(server, report, token)
        replacement = _STATE.with_suffix(f".{token}.tmp")
        replacement.write_text(f"{port} {token}\n", encoding="ascii")
        replacement.replace(_STATE)
        ready = True
    finally:
        if not ready and server.poll() is None:
            server.terminate()
    logging.info("Composer server log: %s", report)
    return port


def open_composer() -> None:
    port = _existing_server() or _start_server()
    address = _url(port)
    logging.info("Composer is ready at %s", address)
    try:  # lawcheck: L001 Windows reports browser association errors by exception
        os.startfile(address)
    except OSError as error:
        logging.warning("Windows could not open the default browser. Open %s manually. %s", address, error)
