import web_app


def _test_client(monkeypatch, csrf_enabled=False):
    monkeypatch.setattr(web_app, "APP_PASSWORD", "test-password")
    monkeypatch.setitem(web_app.app.config, "TESTING", True)
    monkeypatch.setitem(web_app.app.config, "WTF_CSRF_ENABLED", csrf_enabled)
    return web_app.app.test_client()


def test_home_requires_login_when_password_is_configured(monkeypatch):
    client = _test_client(monkeypatch)

    response = client.get("/")

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/login")


def test_expense_post_requires_login_when_password_is_configured(monkeypatch):
    client = _test_client(monkeypatch)

    response = client.post("/expenses", data={"amount": "10"})

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/login")


def test_valid_login_sets_authenticated_session(monkeypatch):
    client = _test_client(monkeypatch)

    response = client.post("/login", data={"password": "test-password"})

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/")
    with client.session_transaction() as current_session:
        assert current_session["authenticated"] is True


def test_invalid_login_does_not_authenticate(monkeypatch):
    client = _test_client(monkeypatch)

    response = client.post("/login", data={"password": "wrong"})

    assert response.status_code == 200
    assert b"Incorrect password." in response.data
    with client.session_transaction() as current_session:
        assert not current_session.get("authenticated")


def test_login_rejects_missing_csrf_token(monkeypatch):
    client = _test_client(monkeypatch, csrf_enabled=True)

    response = client.post("/login", data={"password": "test-password"})

    assert response.status_code == 400


def test_login_page_contains_csrf_token(monkeypatch):
    client = _test_client(monkeypatch, csrf_enabled=True)

    response = client.get("/login")

    assert response.status_code == 200
    assert b'name="csrf_token"' in response.data
