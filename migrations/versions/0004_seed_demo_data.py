"""seed demo data

Revision ID: 0004
Revises: 0003
"""

import json

import sqlalchemy as sa
from alembic import op

revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None

DEMO_RESUME = {
    "name": "Marina Costa",
    "headline": "Desenvolvedora Backend",
    "contact": {
        "email": "marina.costa@example.com",
        "phone": "(11) 90000-0000",
        "location": "São Paulo, SP",
        "links": [
            {"kind": "github", "url": "github.com/marina-costa-demo"},
            {"kind": "linkedin", "url": "linkedin.com/in/marina-costa-demo"},
        ],
    },
    "summary": (
        "Desenvolvedora backend com 4 anos de experiência criando APIs REST e integrações. "
        "Gosto de código testado, deploy simples e sistemas fáceis de manter."
    ),
    "experiences": [
        {
            "title": "Desenvolvedora Backend",
            "company": "Loja Verde",
            "location": "São Paulo, SP",
            "start": "03/2022",
            "end": None,
            "highlights": [
                "Criou a API de pedidos em Python com Flask e PostgreSQL, atendendo 40 mil pedidos por mês",
                "Reduziu o tempo de resposta do checkout em 35% com cache em Redis",
                "Escreveu testes automatizados com pytest e configurou o pipeline no GitHub Actions",
            ],
        },
        {
            "title": "Desenvolvedora Júnior",
            "company": "Agência Pixel",
            "location": "Campinas, SP",
            "start": "01/2020",
            "end": "02/2022",
            "highlights": [
                "Manteve integrações com gateways de pagamento em Python",
                "Automatizou relatórios semanais que antes eram feitos à mão em planilhas",
            ],
        },
    ],
    "projects": [
        {
            "name": "Feira Livre API",
            "url": "github.com/marina-costa-demo/feira-livre",
            "technologies": ["Python", "Flask", "PostgreSQL", "Docker"],
            "highlights": ["API para feirantes publicarem os preços do dia, com cache em Redis"],
        }
    ],
    "education": [
        {
            "degree": "Análise e Desenvolvimento de Sistemas",
            "institution": "Fatec São Paulo",
            "start": "2017",
            "end": "2019",
        }
    ],
    "skills": {
        "languages": ["Python", "SQL"],
        "frameworks": ["Flask"],
        "databases": ["PostgreSQL", "Redis"],
        "cloud": ["Docker", "GitHub Actions"],
        "tools": ["Git", "pytest"],
        "practices": ["REST"],
    },
    "languages": [
        {"name": "Português", "level": "native"},
        {"name": "Inglês", "level": "B1"},
    ],
    "certifications": [
        {"name": "AWS Certified Cloud Practitioner", "issuer": "Amazon Web Services", "date": "2024"},
    ],
    "championships": [
        {
            "name": "Hackathon Cidade Inteligente",
            "organizer": "Prefeitura de São Paulo",
            "date": "2023",
            "result": "2º lugar",
            "highlights": ["Criou em 36 horas a API que cruzava dados abertos de ônibus e clima"],
        }
    ],
}

DEMO_JOBS = [
    {
        "title": "Desenvolvedora Backend Python Pleno",
        "company": "Fintech Aurora",
        "description": (
            "Sobre a vaga\n"
            "Buscamos uma pessoa desenvolvedora backend para construir os serviços "
            "da nossa conta digital.\n\n"
            "Requisitos\n"
            "- Experiência com Python e FastAPI\n"
            "- PostgreSQL e modelagem de dados\n"
            "- Docker e Kubernetes\n"
            "- Testes automatizados com pytest\n"
            "- Mensageria com RabbitMQ ou Kafka\n\n"
            "Diferenciais\n"
            "- AWS\n"
            "- Observabilidade com Prometheus e Grafana"
        ),
    },
    {
        "title": "Senior Backend Engineer",
        "company": "Northwind Labs",
        "description": (
            "About the role\n"
            "You will design and run the APIs behind our logistics platform.\n\n"
            "Requirements\n"
            "- 4+ years building backend services in Python\n"
            "- Django or FastAPI\n"
            "- PostgreSQL, Redis and Docker\n"
            "- CI/CD with GitHub Actions\n"
            "- Fluent English\n\n"
            "Nice to have\n"
            "- AWS and Terraform\n"
            "- GraphQL"
        ),
    },
]


def upgrade() -> None:
    connection = op.get_bind()
    connection.execute(
        sa.text("INSERT INTO base_resume (id, content) VALUES (1, CAST(:content AS jsonb))"),
        {"content": json.dumps(DEMO_RESUME, ensure_ascii=False)},
    )
    for job in DEMO_JOBS:
        connection.execute(
            sa.text(
                "INSERT INTO job_postings (title, company, description, source) "
                "VALUES (:title, :company, :description, 'TEXT')"
            ),
            job,
        )


def downgrade() -> None:
    connection = op.get_bind()
    for job in DEMO_JOBS:
        connection.execute(sa.text("DELETE FROM job_postings WHERE title = :title"), {"title": job["title"]})
    connection.execute(sa.text("DELETE FROM base_resume WHERE id = 1"))
