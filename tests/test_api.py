from fastapi.testclient import TestClient
import pytest
import main
import workflow


def fake_triage(subject: str, body: str) -> workflow.TriageResult:
    return workflow.TriageResult(
        category="billing",
        priority="high",
        summary="Duplicate charge refund request.",
        suggested_reply="We have processed a refund for the duplicate charge.",
    )


@pytest.fixture
def isolated_client(tmp_path, monkeypatch):
    test_db = tmp_path / "test_tickets.db"

    # Replace DB_PATH / DEFAULT_DB_PATH below with the exact constant name(s) from step 1
    if hasattr(workflow, "DB_PATH"):
        monkeypatch.setattr(workflow, "DB_PATH", test_db)
    if hasattr(main, "DB_PATH"):
        monkeypatch.setattr(main, "DB_PATH", test_db)

    monkeypatch.setattr(workflow, "triage_ticket", fake_triage)
    workflow.init_db(test_db)

    with TestClient(main.app) as client:
        yield client


def test_triage_and_list(isolated_client):
    resp = isolated_client.post(
        "/triage",
        json={"subject": "Duplicate charge", "body": "I was charged twice."},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["category"] == "billing"
    assert "id" in data

    list_resp = isolated_client.get("/tickets")
    assert list_resp.status_code == 200
    assert any(t["id"] == data["id"] for t in list_resp.json())


def test_triage_validation_error(isolated_client):
    resp = isolated_client.post("/triage", json={"body": "Missing subject field."})
    assert resp.status_code == 422


def test_update_missing_ticket(isolated_client):
    resp = isolated_client.patch("/tickets/999999", json={"status": "resolved"})
    assert resp.status_code == 404
