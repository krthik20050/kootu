from test_driver_location import assigned
from test_rides import headers


def test_pickup_revision_and_privacy(client, monkeypatch):
    _, _, group_id = assigned(client, monkeypatch)
    path = f"/ride-groups/{group_id}/pickup"
    driver = headers("driver")
    body = {"landmark": "Terminal 1, taxi bay 4", "previous_id": None}
    assert client.put(path, json=body).status_code == 403
    assert client.put(path, headers=driver, json={**body, "landmark": " "}).status_code == 422
    point = client.put(path, headers=driver, json=body).json()["pickup"]
    assert client.put(path, headers=driver, json=body).json()["pickup"] == point
    ack = path + "/acknowledgement"
    receipt = {"pickup_id": point["id"]}
    client.post("/me/role", headers=headers("outside"), json={"role": "PASSENGER"})
    assert client.put(ack, headers=headers("outside"), json=receipt).status_code == 404
    for _ in range(2):
        result = client.put(ack, json=receipt).json()
        assert result["pickup"]["acknowledged"]
        assert result["pickup"]["confirmed_parties"] == 1
        assert sum(e["kind"] == "PICKUP_ACK" for e in result["events"]) == 1
    other = client.get(f"/ride-groups/{group_id}", headers=headers("bob")).json()
    assert not other["pickup"]["acknowledged"]
    assert "profile_id" not in str(other)
    body["landmark"] = "Arrivals bay 7"
    assert client.put(path, headers=driver, json=body).status_code == 409
    body["previous_id"] = point["id"]
    updated = client.put(path, headers=driver, json=body).json()["pickup"]
    assert updated["confirmed_parties"] == 0
    assert client.put(ack, json=receipt).status_code == 409
    start = client.post(
        f"/ride-groups/{group_id}/status", headers=driver, json={"status": "IN_PROGRESS"}
    )
    assert start.status_code == 200 and start.json()["pickup"] is None
    assert client.put(path, headers=driver, json=body).status_code == 409
