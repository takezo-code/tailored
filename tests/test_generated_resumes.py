import io

import pdfplumber
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import delete
from sqlalchemy.orm import Session

from tailored.resumes.models import BaseResume
from tests.factories import resume_payload

JOB = {
    "title": "Backend Python Sênior",
    "company": "Acme",
    "description": "Requisitos: Python, FastAPI, PostgreSQL, Docker e Kubernetes. Diferencial: AWS.",
}


@pytest.fixture
def job_id(client: TestClient, session: Session) -> int:
    session.execute(delete(BaseResume))
    client.put("/api/resume", json=resume_payload())
    created: int = client.post("/api/job-postings", json=JOB).json()["id"]
    return created


def pdf_text(data: bytes) -> str:
    with pdfplumber.open(io.BytesIO(data)) as pdf:
        return "\n".join(page.extract_text() or "" for page in pdf.pages)


def test_generates_a_portuguese_pdf_from_the_base_resume(client: TestClient, job_id: int) -> None:
    response = client.post("/api/generated-resumes", json={"jobPostingId": job_id, "language": "pt"})

    assert response.status_code == 201
    body = response.json()
    assert body["scoreBefore"] == body["scoreAfter"]
    assert body["fileName"] == "ana-souza-backend-python-senior-pt.pdf"
    assert "Kubernetes" in body["missingTerms"]

    download = client.get(body["downloadUrl"])
    assert download.headers["content-type"] == "application/pdf"
    assert 'filename="ana-souza-backend-python-senior-pt.pdf"' in download.headers["content-disposition"]
    text = pdf_text(download.content)
    assert "Ana Souza" in text
    assert "Experiência" in text
    assert "Atual" in text
    assert "github.com/ana-souza" in text
    assert "Português (Nativo), Inglês (B2)" in text
    assert "Projetos" in text
    assert "Tecnologias: Python, FastAPI" in text
    assert "AWS Cloud Practitioner | Amazon Web Services" in text
    assert "Campeonatos e competições" in text
    assert "Hackathon Floripa" in text


def test_generates_an_english_pdf_with_tailored_content(client: TestClient, job_id: int) -> None:
    tailored = resume_payload(
        headline="Backend developer",
        skills={
            "languages": ["Python"],
            "frameworks": ["FastAPI"],
            "databases": ["PostgreSQL"],
            "cloud": ["Docker", "Kubernetes", "AWS"],
        },
    )

    response = client.post(
        "/api/generated-resumes", json={"jobPostingId": job_id, "language": "en", "content": tailored}
    )

    body = response.json()
    assert body["scoreAfter"] > body["scoreBefore"]
    assert body["missingTerms"] == ["Sênior"]
    text = pdf_text(client.get(body["downloadUrl"]).content)
    assert "Experience" in text
    assert "Skills" in text
    assert "Cloud and DevOps: Docker, Kubernetes, AWS" in text
    assert "Present" in text
    assert "Kubernetes" in text


def test_lists_generated_resumes_with_their_job(client: TestClient, job_id: int) -> None:
    client.post("/api/generated-resumes", json={"jobPostingId": job_id, "language": "pt"})

    first = client.get("/api/generated-resumes").json()[0]

    assert first["jobPosting"] == {"id": job_id, "title": JOB["title"], "company": "Acme"}
    assert "content" not in first


def test_rejects_an_unknown_language(client: TestClient, job_id: int) -> None:
    response = client.post("/api/generated-resumes", json={"jobPostingId": job_id, "language": "es"})

    assert response.status_code == 400
    assert response.json()["errors"] == {"language": "Valor inválido"}


def test_a_job_with_generated_resumes_cannot_be_deleted(client: TestClient, job_id: int) -> None:
    generated = client.post("/api/generated-resumes", json={"jobPostingId": job_id, "language": "pt"}).json()

    blocked = client.delete(f"/api/job-postings/{job_id}")
    assert blocked.status_code == 409

    assert client.delete(f"/api/generated-resumes/{generated['id']}").status_code == 204
    assert client.delete(f"/api/job-postings/{job_id}").status_code == 204


def test_unknown_generated_resume_is_not_found(client: TestClient) -> None:
    response = client.get("/api/generated-resumes/999999/pdf")

    assert response.status_code == 404
    assert response.json()["detail"] == "Currículo gerado 999999 não encontrado"
