"""Mobile-only API access protection tests."""
from expense_tracker.web import create_app


def test_mobile_api_requires_bootstrap_cookie(tmp_db):
    app = create_app()
    app.config["MOBILE_ACCESS_TOKEN"] = "test-mobile-token"
    client = app.test_client()

    unauthorized = client.get("/api/expenses")
    assert unauthorized.status_code == 401

    bootstrap = client.get("/?mobile_token=test-mobile-token")
    assert bootstrap.status_code == 303
    assert "HttpOnly" in bootstrap.headers["Set-Cookie"]
    assert "SameSite=Strict" in bootstrap.headers["Set-Cookie"]

    authorized = client.get("/api/expenses")
    assert authorized.status_code == 200
