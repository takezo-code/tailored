from typing import Any

from weasyprint import HTML


def resume_payload(**overrides: Any) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "name": "Ana Souza",
        "headline": "Desenvolvedora backend",
        "contact": {"email": "ana@example.com", "location": "Porto Alegre, RS", "links": []},
        "summary": "Desenvolvedora backend com foco em APIs.",
        "experiences": [
            {
                "title": "Desenvolvedora backend",
                "company": "Acme",
                "start": "2022-03",
                "end": None,
                "highlights": ["Criou APIs REST em Python com FastAPI e PostgreSQL"],
            }
        ],
        "education": [{"degree": "Análise e Desenvolvimento de Sistemas", "institution": "UFRGS"}],
        "skills": ["Python", "FastAPI", "PostgreSQL", "Docker"],
        "languages": [{"name": "Inglês", "level": "Intermediário"}],
    }
    payload.update(overrides)
    return payload


def pdf_with_text(text: str) -> bytes:
    pdf: bytes = HTML(string=f"<p>{text}</p>").write_pdf()
    return pdf
