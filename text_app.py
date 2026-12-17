from app import app


def test_health():
    client = app.test_client()
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.get_json()["status"] == "ok"


def test_index_returns_version():
    client = app.test_client()
    assert "version" in client.get("/").get_json()
