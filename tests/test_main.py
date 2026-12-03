from fastapi.testclient import TestClient
from app import main
from app.ai_client import AIServiceError

client = TestClient(main.app)

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_rejects_short_text():
    response = client.post("/analyze", json={"text": "hi"})
    assert response.status_code == 422

def test_returns_ai_result(monkeypatch):
    def fake_analyze(text):
        return {
            "severity": "High",
            "summary": "SQL injection risk.",
            "recommendation": "Use parameterized queries.",
        }

    monkeypatch.setattr(main, "analyze_finding", fake_analyze)
    response = client.post("/analyze", json={"text": "User input is concatenated into a SQL query."})
    assert response.status_code == 200
    assert response.json()["severity"] == "High"


def test_rejects_invalid_ai_output(monkeypatch):
    monkeypatch.setattr(main, "analyze_finding", lambda text: {"severity": "Unknown"})
    response = client.post("/analyze", json={"text": "User input is concatenated into a SQL query."})
    assert response.status_code == 502


def test_handles_ai_service_error(monkeypatch):
    def failing_analyze(text):
        raise AIServiceError("down")

    monkeypatch.setattr(main, "analyze_finding", failing_analyze)
    response = client.post("/analyze", json={"text": "User input is concatenated into a SQL query."})
    assert response.status_code == 503
