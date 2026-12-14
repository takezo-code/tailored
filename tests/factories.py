import io
from pathlib import Path
from typing import Any

from fpdf import FPDF
from PIL import Image, ImageDraw, ImageFont

import tailored.documents

FONT = Path(tailored.documents.__file__).parent / "fonts" / "DejaVuSans.ttf"


def resume_payload(**overrides: Any) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "name": "Ana Souza",
        "headline": "Desenvolvedora backend",
        "contact": {
            "email": "ana@example.com",
            "location": "Porto Alegre, RS",
            "links": [{"kind": "github", "url": "github.com/ana-souza"}],
        },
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
        "projects": [
            {"name": "Rotas Abertas", "technologies": ["Python", "FastAPI"], "highlights": ["API de rotas"]},
        ],
        "education": [{"degree": "Análise e Desenvolvimento de Sistemas", "institution": "UFRGS"}],
        "skills": {
            "languages": ["Python"],
            "frameworks": ["FastAPI"],
            "databases": ["PostgreSQL"],
            "cloud": ["Docker"],
        },
        "certifications": [{"name": "AWS Cloud Practitioner", "issuer": "Amazon Web Services"}],
        "championships": [{"name": "Hackathon Floripa", "result": "1º lugar"}],
        "languages": [{"name": "Português", "level": "native"}, {"name": "Inglês", "level": "B2"}],
    }
    payload.update(overrides)
    return payload


def pdf_with_text(*lines: str) -> bytes:
    pdf = FPDF()
    pdf.add_font("DejaVu", "", str(FONT))
    pdf.set_font("DejaVu", "", 12)
    pdf.add_page()
    for line in lines:
        pdf.cell(0, 8, line, new_x="LMARGIN", new_y="NEXT")
    return bytes(pdf.output())


def image_with_text(lines: list[str]) -> bytes:
    font = ImageFont.truetype(str(FONT), 36)
    image = Image.new("RGB", (1400, 80 + 60 * len(lines)), "white")
    draw = ImageDraw.Draw(image)
    for index, line in enumerate(lines):
        draw.text((40, 40 + 60 * index), line, fill="black", font=font)
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()
