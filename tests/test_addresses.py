import pytest

from app.core.constants import MAX_SEARCH_DISTANCE_KM


def create(client, name="Home", lat=14.5995, lon=120.9842):
    r = client.post("/addresses", json={"name": name, "latitude": lat, "longitude": lon})
    assert r.status_code == 201, r.text
    return r.json()


def test_create(client):
    body = create(client)
    assert body == {"id": 1, "name": "Home", "latitude": 14.5995, "longitude": 120.9842}


def test_update_partial(client):
    a = create(client)
    r = client.patch(f"/addresses/{a['id']}", json={"name": "Office"})
    assert r.status_code == 200
    assert r.json() == {**a, "name": "Office"}


def test_delete(client):
    a = create(client)
    assert client.delete(f"/addresses/{a['id']}").status_code == 204
    assert client.delete(f"/addresses/{a['id']}").status_code == 404


def test_update_missing_returns_404(client):
    assert client.patch("/addresses/999", json={"name": "x"}).status_code == 404


@pytest.mark.parametrize(
    "payload",
    [
        {"name": "A", "latitude": 91, "longitude": 0},
        {"name": "A", "latitude": 0, "longitude": -181},
        {"name": "   ", "latitude": 0, "longitude": 0},
        {"latitude": 0, "longitude": 0},
        {"name": "A", "latitude": "abc", "longitude": 0},
    ],
)
def test_create_validation(client, payload):
    assert client.post("/addresses", json=payload).status_code == 422


def test_update_rejects_null_and_out_of_range(client):
    a = create(client)
    assert client.patch(f"/addresses/{a['id']}", json={"name": None}).status_code == 422
    assert client.patch(f"/addresses/{a['id']}", json={"latitude": 100}).status_code == 422


@pytest.mark.parametrize(
    "params",
    [
        {"lat": 0, "lon": 0, "distance_km": 0},
        {"lat": 0, "lon": 0, "distance_km": -5},
        {"lat": 95, "lon": 0, "distance_km": 10},
        {"lat": 0, "lon": 0},
        {"lat": 0, "lon": 0, "distance_km": 20016},
    ],
)
def test_search_validation(client, params):
    assert client.get("/addresses", params=params).status_code == 422


def test_search_filters_and_sorts(client):
    create(client, "Center", 0, 0)
    create(client, "Near", 0, 0.5)  # ~55.6 km
    create(client, "Corner", 0.8, 0.8)  # inside the 100 km box, ~126 km away
    create(client, "Far", 10, 10)

    r = client.get("/addresses", params={"lat": 0, "lon": 0, "distance_km": 100})
    assert r.status_code == 200
    body = r.json()
    assert [a["name"] for a in body] == ["Center", "Near"]
    assert body[0]["distance_km"] == 0
    assert body[1]["distance_km"] == pytest.approx(55.6, abs=0.1)


def test_search_across_antimeridian(client):
    create(client, "East", 0, 179.9)
    create(client, "West", 0, -179.9)
    r = client.get("/addresses", params={"lat": 0, "lon": 179.95, "distance_km": 50})
    assert {a["name"] for a in r.json()} == {"East", "West"}


def test_search_near_pole(client):
    create(client, "Other side", 89.5, 180)
    r = client.get("/addresses", params={"lat": 89.5, "lon": 0, "distance_km": 150})
    assert [a["name"] for a in r.json()] == ["Other side"]  # ~111 km over the pole


@pytest.mark.parametrize("bad_id", ["0", "-1", "abc", "1.5", str(2**63)])
def test_invalid_address_id(client, bad_id):
    assert client.patch(f"/addresses/{bad_id}", json={"name": "x"}).status_code == 422
    assert client.delete(f"/addresses/{bad_id}").status_code == 422


def test_max_address_id_is_404_not_error(client):
    assert client.delete(f"/addresses/{2**63 - 1}").status_code == 404


def test_search_logs_counts(client, caplog):
    create(client, "Center", 0, 0)
    create(client, "Corner", 0.8, 0.8)  # retrieved by the box, dropped by great-circle filter
    with caplog.at_level("INFO", logger="app"):
        client.get("/addresses", params={"lat": 0, "lon": 0, "distance_km": 100})
    assert "retrieved=2 filtered=1" in caplog.text


def test_search_max_distance_returns_everything(client):
    create(client, "Here", 0, 0)
    create(client, "Antipode", 0, 180)
    create(client, "South pole", -90, 0)
    r = client.get("/addresses", params={"lat": 0, "lon": 0, "distance_km": MAX_SEARCH_DISTANCE_KM})
    assert r.status_code == 200
    assert [a["name"] for a in r.json()] == ["Here", "South pole", "Antipode"]
