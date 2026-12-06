"""Integration tests for FastAPI endpoints."""

from fastapi.testclient import TestClient

from voiceguard.api import create_app
from voiceguard.models.call import CallRecord


def test_api_endpoints(clean_call: CallRecord):
    app = create_app()
    client = TestClient(app)

    assert client.get("/health").status_code == 200
    assert client.get("/ready").status_code == 200
    assert len(client.get("/api/v1/invariants").json()) == 8

    resp = client.post("/api/v1/audit", json=clean_call.model_dump(mode="json"))
    assert resp.status_code == 200
    assert resp.json()["decision"] == "PASS"

    get_resp = client.get(f"/api/v1/audit/{clean_call.call_id}")
    assert get_resp.status_code == 200
    assert get_resp.json()["call_id"] == clean_call.call_id

    assert len(client.get("/api/v1/audits").json()) == 1
    assert client.get("/api/v1/metrics").json()["calls_processed"] == 1
