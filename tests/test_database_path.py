"""Tests for configurable SQLite database locations."""
from expense_tracker.database import DEFAULT_DB_PATH, get_db_path


def test_database_path_uses_environment_override(tmp_path, monkeypatch):
    configured = tmp_path / "private" / "mobile" / "expenses.db"
    monkeypatch.setenv("EXPENSE_TRACKER_DB_PATH", str(configured))

    assert get_db_path() == configured
    assert configured.parent.is_dir()


def test_database_path_keeps_desktop_default_without_override(monkeypatch):
    monkeypatch.delenv("EXPENSE_TRACKER_DB_PATH", raising=False)

    assert get_db_path() == DEFAULT_DB_PATH
