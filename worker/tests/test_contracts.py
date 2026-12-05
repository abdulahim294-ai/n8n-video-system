import hashlib
import json
import os

import pytest
from fastapi.testclient import TestClient

import app as worker

client = TestClient(worker.app)

def test_health_is_non_secret_and_hassan_locked(monkeypatch):
    monkeypatch.setenv("MODEL_FREE_QUOTA_CONFIRMED", "false")
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["voice_profile"] == "Hassan"
    assert body["free_quota_confirmed"] is False
    assert "api_key" not in json.dumps(body).lower()

def test_unknown_stage_rejected_before_db(monkeypatch):
    monkeypatch.setenv("CARTOON_STUDIO_WORKER_TOKEN", "test-token")
    response = client.post(
        "/v1/runs/not-a-uuid/stages/not-a-stage",
        headers={"X-Worker-Token": "test-token"},
    )
    assert response.status_code == 404

def test_missing_worker_auth_rejected(monkeypatch):
    monkeypatch.setenv("CARTOON_STUDIO_WORKER_TOKEN", "test-token")
    response = client.get("/v1/runs/not-a-run")
    assert response.status_code == 401

def test_voice_output_is_forced_to_hassan():
    output = {"voice_profile":"SomeoneElse","language_code":"en","tts_settings":{"speaker_name":"other"},"segments":[{"narration_text":"اختبار صوتي"}]}
    checked = worker.validate_stage_output("voice_preparation", output)
    assert checked["voice_profile"] == "Hassan"
    assert checked["language_code"] == "ar-EG"
    assert checked["tts_settings"]["speaker_name"] == "Hassan"

def test_voice_chunk_limit_is_enforced():
    output = {"segments":[{"narration_text":"ا" * 901}]}
    with pytest.raises(worker.AgentError):
        worker.validate_stage_output("voice_preparation", output)

def test_script_requires_segments():
    with pytest.raises(worker.AgentError):
        worker.validate_stage_output("scriptwriting", {"script_markdown":"مسودة","segments":[]})

def test_qa_never_marks_publishable():
    output = {"decision":"pass","publishable":True}
    checked = worker.validate_stage_output("quality_assurance", output)
    assert checked["publishable"] is False

def test_stage_sequence_has_eight_roles():
    assert len(worker.STAGES) == 8
    assert worker.STAGES[0] == "research"
    assert worker.STAGES[-1] == "production_packaging"
