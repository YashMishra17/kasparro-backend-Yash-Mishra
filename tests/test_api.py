def test_health_ok(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert "database" in body

def test_stats_endpoint(client):
    resp = client.get("/stats")
    assert resp.status_code == 200
