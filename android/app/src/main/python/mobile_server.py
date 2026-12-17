"""Start the original Flask application as an on-device loopback service."""
from __future__ import annotations

import os
import secrets
import threading
from pathlib import Path
from typing import Any

HOST = "127.0.0.1"
PORT = 8765
BASE_URL = f"http://{HOST}:{PORT}/"

_lock = threading.Lock()
_server: Any | None = None
_server_thread: threading.Thread | None = None
_access_token: str | None = None
_base_url = BASE_URL


def start(database_path: str) -> str:
    """Initialize the existing application and expose it only to this device."""
    global _server, _server_thread, _access_token, _base_url

    with _lock:
        if _server_thread is not None and _server_thread.is_alive():
            return _base_url

        database = Path(database_path).expanduser()
        database.parent.mkdir(parents=True, exist_ok=True)
        os.environ["EXPENSE_TRACKER_DB_PATH"] = str(database)

        from expense_tracker.web import create_app
        from werkzeug.serving import make_server

        app = create_app()
        _access_token = secrets.token_urlsafe(32)
        app.config["MOBILE_ACCESS_TOKEN"] = _access_token
        _server = make_server(HOST, PORT, app, threaded=True)
        _base_url = f"{BASE_URL}?mobile_token={_access_token}"
        _server_thread = threading.Thread(
            target=_server.serve_forever,
            name="expense-tracker-flask",
            daemon=True,
        )
        _server_thread.start()

    return _base_url


def stop() -> None:
    """Stop the local API server when the Android activity is destroyed."""
    global _server, _server_thread, _access_token, _base_url

    with _lock:
        server = _server
        _server = None
        _server_thread = None
        _access_token = None
        _base_url = BASE_URL

    if server is not None:
        server.shutdown()
        server.server_close()
