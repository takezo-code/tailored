from fastapi.testclient import TestClient
from sqlalchemy import delete
from sqlalchemy.orm import Session

from tailored.resumes.models import BaseResume
from tests.factories import resume_payload


def create_job(client: TestClient) -> int:
    payload = {
        "title": "Backend Python",
        "description": "Requisitos: Python, FastAPI, PostgreSQL, Docker e Kubernetes. Extra: Terraform.",
    }
    job_id: int = client.post("/api/job-postings", json=payload).json()["id"]
    return job_id


def test_scores_the_base_resume_against_a_job(client: TestClient, session: Session) -> None:
    session.execute(delete(BaseResume))
    client.put("/api/resume", json=resume_payload())
    job_id = create_job(client)

    response = client.get(f"/api/job-postings/{job_id}/match")

    assert response.status_code == 200
    body = response.json()
    assert 0 < body["score"] < 100
    assert {"Python", "FastAPI", "PostgreSQL", "Docker"} <= set(body["matchedTerms"])
    assert {"Kubernetes", "Terraform"} <= set(body["missingTerms"])


def test_needs_a_base_resume(client: TestClient, session: Session) -> None:
    session.execute(delete(BaseResume))
    job_id = create_job(client)

    response = client.get(f"/api/job-postings/{job_id}/match")

    assert response.status_code == 409
    assert response.json()["detail"] == "Cadastre o currículo base antes de continuar"
