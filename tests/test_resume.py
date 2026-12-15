import pytest
from fastapi.testclient import TestClient
from sqlalchemy import delete
from sqlalchemy.orm import Session

from tailored.resumes.models import BaseResume
from tailored.resumes.schemas import Skills
from tests.factories import pdf_with_text, resume_payload


@pytest.fixture(autouse=True)
def no_resume(session: Session) -> None:
    session.execute(delete(BaseResume))


def test_resume_starts_empty(client: TestClient) -> None:
    response = client.get("/api/resume")

    assert response.status_code == 200
    assert response.json() == {"content": None, "sourceText": None, "updatedAt": None}


def test_saves_and_reads_the_base_resume(client: TestClient) -> None:
    saved = client.put("/api/resume", json=resume_payload())

    assert saved.status_code == 200
    body = client.get("/api/resume").json()
    assert body["content"]["name"] == "Ana Souza"
    assert body["content"]["experiences"][0]["company"] == "Acme"
    assert body["updatedAt"] is not None


def test_rejects_resume_without_name(client: TestClient) -> None:
    response = client.put("/api/resume", json=resume_payload(name=""))

    assert response.status_code == 400
    assert response.headers["content-type"] == "application/problem+json"
    assert response.json()["errors"] == {"name": "Não pode ficar vazio"}


def test_rejects_a_link_with_an_unknown_kind_or_without_url(client: TestClient) -> None:
    contact = {"links": [{"kind": "myspace", "url": "myspace.com/ana"}, {"kind": "linkedin", "url": ""}]}

    response = client.put("/api/resume", json=resume_payload(contact=contact))

    assert response.status_code == 400
    assert response.json()["errors"] == {
        "contact.links.0.kind": "Valor inválido",
        "contact.links.1.url": "Não pode ficar vazio",
    }


def test_groups_skills_and_drops_repeated_ones(client: TestClient) -> None:
    skills = {"languages": ["Python", " python ", "Java"], "databases": ["PostgreSQL"]}

    client.put("/api/resume", json=resume_payload(skills=skills))

    saved = client.get("/api/resume").json()["content"]["skills"]
    assert saved["languages"] == ["Python", "Java"]
    assert saved["databases"] == ["PostgreSQL"]
    assert saved["tools"] == []


def test_rejects_an_unknown_skill_category(client: TestClient) -> None:
    response = client.put("/api/resume", json=resume_payload(skills={"magic": ["Wand"]}))

    assert response.status_code == 400
    assert response.json()["errors"] == {"skills.magic": "Campo desconhecido"}


def test_rejects_a_language_level_outside_the_cefr_scale(client: TestClient) -> None:
    languages = [{"name": "Inglês", "level": "Fluente"}]

    response = client.put("/api/resume", json=resume_payload(languages=languages))

    assert response.status_code == 400
    assert response.json()["errors"] == {"languages.0.level": "Valor inválido"}


def test_requires_a_name_for_projects_certifications_and_championships(client: TestClient) -> None:
    payload = resume_payload(
        projects=[{"name": "", "technologies": ["Go"]}],
        certifications=[{"name": "", "issuer": "Oracle"}],
        championships=[{"name": "", "result": "3º lugar"}],
    )

    response = client.put("/api/resume", json=payload)

    assert response.status_code == 400
    assert response.json()["errors"] == {
        "projects.0.name": "Não pode ficar vazio",
        "certifications.0.name": "Não pode ficar vazio",
        "championships.0.name": "Não pode ficar vazio",
    }


def test_catalog_lists_one_group_per_skill_category(client: TestClient) -> None:
    response = client.get("/api/resume/catalog")

    categories = response.json()["skillCategories"]
    assert [category["key"] for category in categories] == list(Skills.model_fields)
    assert "Python" in categories[0]["options"]


def test_extracts_text_from_an_uploaded_pdf(client: TestClient) -> None:
    files = {"file": ("cv.pdf", pdf_with_text("Ana Souza, desenvolvedora Python"), "application/pdf")}

    response = client.post("/api/resume/source", files=files)

    assert response.status_code == 200
    assert "desenvolvedora Python" in response.json()["sourceText"]


def test_imports_a_pdf_into_a_draft_without_saving_it(client: TestClient) -> None:
    pdf = pdf_with_text("Ana Souza", "ana@example.com", "Idiomas", "Inglês - Avançado")
    files = {"file": ("cv.pdf", pdf, "application/pdf")}

    response = client.post("/api/resume/import", files=files)

    assert response.status_code == 200
    body = response.json()
    assert body["draft"]["name"] == "Ana Souza"
    assert body["draft"]["contact"]["email"] == "ana@example.com"
    assert body["draft"]["languages"] == [{"name": "Inglês", "level": "C1"}]
    assert body["filled"] == ["contato", "idiomas"]
    saved = client.get("/api/resume").json()
    assert saved["content"] is None
    assert "Ana Souza" in saved["sourceText"]


def test_rejects_a_file_that_is_not_a_pdf(client: TestClient) -> None:
    files = {"file": ("cv.txt", b"plain text", "text/plain")}

    response = client.post("/api/resume/source", files=files)

    assert response.status_code == 400
    assert response.json()["detail"] == "Envie o currículo em PDF"


def test_downloads_the_base_resume_as_pdf(client: TestClient) -> None:
    client.put("/api/resume", json=resume_payload())

    response = client.get("/api/resume/pdf", params={"language": "en"})

    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"
    assert response.headers["content-disposition"] == 'attachment; filename="ana-souza-en.pdf"'
    assert response.content.startswith(b"%PDF")


def test_base_resume_pdf_needs_a_saved_resume(client: TestClient) -> None:
    assert client.get("/api/resume/pdf").status_code == 409
