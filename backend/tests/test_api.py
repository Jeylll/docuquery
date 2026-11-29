import pytest
from fastapi.testclient import TestClient

import main

client = TestClient(main.app)


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_upload_rejects_bad_extension():
    r = client.post("/documents", files={"file": ("evil.exe", b"x")})
    assert r.status_code == 400


def test_ask_requires_question():
    assert client.post("/ask", json={"question": ""}).status_code == 422


def test_ask_not_found_clears_sources(monkeypatch):
    monkeypatch.setattr(main, "retrieve", lambda *a, **k: [])
    r = client.post("/ask", json={"question": "anything"})
    assert r.status_code == 200
    assert r.json()["sources"] == []


def test_ask_returns_sources(monkeypatch):
    chunk = {"doc_id": "d1", "file": "a.pdf", "page": 3, "text": "hello", "distance": 0.2}
    monkeypatch.setattr(main, "retrieve", lambda *a, **k: [chunk])
    monkeypatch.setattr(main, "generate_answer", lambda q, c: "Answer [1]")
    body = client.post("/ask", json={"question": "hi"}).json()
    assert body["answer"] == "Answer [1]"
    assert body["sources"][0]["file"] == "a.pdf" and body["sources"][0]["page"] == 3