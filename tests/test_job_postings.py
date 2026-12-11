from fastapi.testclient import TestClient

from tests.factories import image_with_text

DESCRIPTION = "Procuramos pessoa desenvolvedora Python com FastAPI, PostgreSQL e Docker."


def create_job(client: TestClient, **overrides: str) -> dict[str, object]:
    payload = {"title": "Backend Python", "company": "Acme", "description": DESCRIPTION, **overrides}
    response = client.post("/api/job-postings", json=payload)
    assert response.status_code == 201
    body: dict[str, object] = response.json()
    return body


def test_creates_a_job_posting_from_text(client: TestClient) -> None:
    job = create_job(client)

    assert job["source"] == "TEXT"
    fetched = client.get(f"/api/job-postings/{job['id']}").json()
    assert fetched["description"] == DESCRIPTION


def test_lists_the_newest_job_posting_first(client: TestClient) -> None:
    create_job(client, title="Primeira")
    create_job(client, title="Segunda")

    titles = [job["title"] for job in client.get("/api/job-postings").json()]

    assert titles.index("Segunda") < titles.index("Primeira")
    assert "description" not in client.get("/api/job-postings").json()[0]


def test_reads_a_job_posting_from_a_screenshot(client: TestClient) -> None:
    image = image_with_text(["Vaga backend", "Requisitos: Python, FastAPI e PostgreSQL"])

    response = client.post(
        "/api/job-postings/image",
        data={"title": "Vaga do print"},
        files={"file": ("vaga.png", image, "image/png")},
    )

    assert response.status_code == 201
    body = response.json()
    assert body["source"] == "IMAGE"
    assert "Python" in body["description"]
    assert "PostgreSQL" in body["description"]


def test_rejects_a_file_that_is_not_an_image(client: TestClient) -> None:
    response = client.post(
        "/api/job-postings/image",
        data={"title": "Vaga"},
        files={"file": ("vaga.txt", b"not an image", "text/plain")},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Envie uma imagem PNG, JPG ou WEBP"


def test_requires_a_title(client: TestClient) -> None:
    response = client.post("/api/job-postings", json={"title": "", "description": DESCRIPTION})

    assert response.status_code == 400
    assert response.json()["errors"] == {"title": "Não pode ficar vazio"}


def test_deletes_a_job_posting(client: TestClient) -> None:
    job = create_job(client)

    assert client.delete(f"/api/job-postings/{job['id']}").status_code == 204
    missing = client.get(f"/api/job-postings/{job['id']}")
    assert missing.status_code == 404
    assert missing.json()["detail"] == f"Vaga {job['id']} não encontrada"
