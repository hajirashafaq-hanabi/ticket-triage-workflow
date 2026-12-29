from fastapi.testclient import TestClient
import main
import workflow

client = TestClient(main.app)


def fake_triage(subject: str, body: str) -> workflow.TriageResult:
    return workflow.TriageResult(
        category="billing",
        priority="high",
        summary="Duplicate charge refund request.",
        suggested_reply="We have processed a refund for the duplicate charge.",
    )


def test_triage_and_list(monkeypatch):
    monkeypatch.setattr(workflow, "triage_ticket", fake_triage)

    resp = client.post(
        "/triage",
        json={"subject": "Duplicate charge", "body": "I was charged twice."},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["category"] == "billing"
    assert "id" in data

    list_resp = client.get("/tickets")
    assert list_resp.status_code == 200
    assert any(t["id"] == data["id"] for t in list_resp.json())


def test_triage_validation_error():
    resp = client.post("/triage", json={"body": "Missing subject field."})
    assert resp.status_code == 422


def test_update_missing_ticket():
    resp = client.patch("/tickets/999999", json={"status": "resolved"})
    assert resp.status_code == 404
