"""Start the original Flask application as an on-device loopback service."""
from __future__ import annotations

import os
import threading
from pathlib import Path
from typing import Any

HOST = "127.0.0.1"
PORT = 8765
BASE_URL = f"http://{HOST}:{PORT}/"

_lock = threading.Lock()
_server: Any | None = None
_server_thread: threading.Thread | None = None


def start(database_path: str) -> str:
    """Initialize the existing application and expose it only to this device."""
    global _server, _server_thread

    with _lock:
        if _server_thread is not None and _server_thread.is_alive():
            return BASE_URL

        database = Path(database_path).expanduser()
        database.parent.mkdir(parents=True, exist_ok=True)
        os.environ["EXPENSE_TRACKER_DB_PATH"] = str(database)

        from expense_tracker.web import create_app
        from werkzeug.serving import make_server

        app = create_app()
        _server = make_server(HOST, PORT, app, threaded=True)
        _server_thread = threading.Thread(
            target=_server.serve_forever,
            name="expense-tracker-flask",
            daemon=True,
        )
        _server_thread.start()

    return BASE_URL


def stop() -> None:
    """Stop the local API server when the Android activity is destroyed."""
    global _server, _server_thread

    with _lock:
        server = _server
        _server = None
        _server_thread = None

    if server is not None:
        server.shutdown()
        server.server_close()
