from fastapi.testclient import TestClient

from fleetline.app import app

client = TestClient(app)


def _create(**overrides):
    body = {"origin": "Newark, NJ", "destination": "Brooklyn, NY", "weight_kg": 12.5}
    body.update(overrides)
    return client.post("/shipments", json=body)


def test_health():
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_create_and_fetch_shipment():
    created = _create().json()
    fetched = client.get(f"/shipments/{created['id']}").json()
    assert fetched["status"] == "created"
    assert fetched["destination"] == "Brooklyn, NY"


def test_rejects_bad_weight():
    assert _create(weight_kg=0).status_code == 422
    assert _create(weight_kg=50_000).status_code == 422


def test_unknown_shipment_is_404():
    assert client.get("/shipments/doesnotexist").status_code == 404


def test_full_lifecycle():
    sid = _create().json()["id"]
    for status in ("picked_up", "in_transit", "in_transit", "delivered"):
        res = client.post(f"/shipments/{sid}/events", json={"status": status})
        assert res.status_code == 200, res.text
    final = client.get(f"/shipments/{sid}").json()
    assert final["status"] == "delivered"
    assert [h["status"] for h in final["history"]] == [
        "created",
        "picked_up",
        "in_transit",
        "in_transit",
        "delivered",
    ]


def test_cannot_skip_pickup():
    sid = _create().json()["id"]
    res = client.post(f"/shipments/{sid}/events", json={"status": "delivered"})
    assert res.status_code == 409


def test_optimize_small_route():
    body = {
        "depot": [40.7357, -74.1724],
        "stops": [[40.7128, -74.0060], [40.6782, -73.9442], [40.7831, -73.9712]],
    }
    res = client.post("/routes/optimize", json=body)
    assert res.status_code == 200
    data = res.json()
    assert data["exact"] is True
    assert sorted(data["order"]) == [0, 1, 2]
