import io

import pdfplumber

from tailored.documents.models import Language
from tailored.documents.renderer import render_pdf
from tailored.resumes.parsing import parse_resume
from tailored.resumes.schemas import ResumeContent
from tests.factories import resume_payload

BRAZILIAN_RESUME = """
JOÃO PEDRO ALMEIDA
Desenvolvedor Full Stack Pleno
Curitiba - PR • (41) 99876-5432 • joao.almeida@email.com
linkedin.com/in/joaopedroalmeida • github.com/jpalmeida • jpalmeida.dev
RESUMO PROFISSIONAL
Desenvolvedor com 5 anos de experiência em aplicações web, atuando do front ao back.
Gosto de entregar com qualidade e de mentorar pessoas no time.
EXPERIÊNCIA PROFISSIONAL
TechNova Soluções
Desenvolvedor Full Stack Pleno
Jan 2022 – Atual | Remoto
• Desenvolvi APIs REST em Node.js e NestJS consumidas por 200 mil usuários e
integradas ao app.
• Migrei o front de AngularJS para React com TypeScript.
Banco Pinhão
Desenvolvedor Júnior
Mar 2019 – Dez 2021 | Curitiba, PR
• Mantive sistemas em Java com Spring e Oracle.
FORMAÇÃO ACADÊMICA
Bacharelado em Ciência da Computação – Universidade Federal do Paraná (UFPR)
2015 – 2019
COMPETÊNCIAS TÉCNICAS
Linguagens: JavaScript, TypeScript, Java, Python, Delphi
Frameworks: ReactJS, NestJS, Spring
Banco de dados: Postgres, MongoDB, Redis
Ferramentas: Git, Docker, AWS, Jira, K8s
IDIOMAS
Inglês – Avançado
Espanhol – Básico
CERTIFICAÇÕES
• AWS Certified Developer – Associate (2023)
• Scrum Foundation Professional Certificate – CertiProf
PROJETOS
FinançasJá – github.com/jpalmeida/financasja
App de controle financeiro pessoal com React Native e Firebase.
PRÊMIOS E COMPETIÇÕES
Hackathon CCR 2021 – 1º lugar
"""

ENGLISH_RESUME = """
Priya Raman
Backend Engineer
priya@example.dev | +1 415 555 0134 | github.com/priyaraman
Summary
Backend engineer focused on payments.
Work Experience
Senior Software Engineer at Stripe
Mar 2021 - Present | Remote
- Built idempotent payment APIs in Go and PostgreSQL.
Education
B.Sc. Computer Science | University of Toronto
2014 - 2018
Skills
Go, Python, PostgreSQL, Kafka, Kubernetes, GCP
Languages
English (C2), Portuguese (B1)
"""


def test_reads_contact_and_header_from_a_brazilian_resume() -> None:
    draft, filled = parse_resume(BRAZILIAN_RESUME)

    assert draft["name"] == "João Pedro Almeida"
    assert draft["headline"] == "Desenvolvedor Full Stack Pleno"
    assert draft["contact"] == {
        "email": "joao.almeida@email.com",
        "phone": "(41) 99876-5432",
        "location": "Curitiba, PR",
        "links": [
            {"kind": "linkedin", "url": "linkedin.com/in/joaopedroalmeida"},
            {"kind": "github", "url": "github.com/jpalmeida"},
            {"kind": "website", "url": "jpalmeida.dev"},
        ],
    }
    assert draft["summary"].startswith("Desenvolvedor com 5 anos")
    assert draft["summary"].endswith("pessoas no time.")
    assert filled == [
        "contato",
        "resumo",
        "experiências",
        "formação",
        "habilidades",
        "idiomas",
        "certificações",
        "projetos",
        "campeonatos",
    ]


def test_splits_experiences_with_company_role_and_dates() -> None:
    draft, _ = parse_resume(BRAZILIAN_RESUME)

    first, second = draft["experiences"]
    assert first["title"] == "Desenvolvedor Full Stack Pleno"
    assert first["company"] == "TechNova Soluções"
    assert first["start"] == "Jan 2022"
    assert first["end"] is None
    assert first["location"] == "Remoto"
    assert first["highlights"] == [
        "Desenvolvi APIs REST em Node.js e NestJS consumidas por 200 mil usuários e integradas ao app.",
        "Migrei o front de AngularJS para React com TypeScript.",
    ]
    assert second["title"] == "Desenvolvedor Júnior"
    assert second["company"] == "Banco Pinhão"
    assert (second["start"], second["end"], second["location"]) == ("Mar 2019", "Dez 2021", "Curitiba, PR")


def test_reads_education_skills_and_languages() -> None:
    draft, _ = parse_resume(BRAZILIAN_RESUME)

    assert draft["education"] == [
        {
            "degree": "Bacharelado em Ciência da Computação",
            "institution": "Universidade Federal do Paraná (UFPR)",
            "start": "2015",
            "end": "2019",
        }
    ]
    assert draft["skills"]["languages"] == ["JavaScript", "TypeScript", "Java", "Python", "Delphi"]
    assert draft["skills"]["frameworks"] == ["React", "NestJS", "Spring Boot"]
    assert draft["skills"]["databases"] == ["PostgreSQL", "MongoDB", "Redis"]
    assert draft["skills"]["cloud"] == ["Docker", "AWS", "Kubernetes"]
    assert draft["skills"]["tools"] == ["Git", "Jira"]
    assert draft["languages"] == [{"name": "Inglês", "level": "C1"}, {"name": "Espanhol", "level": "A2"}]


def test_reads_certifications_projects_and_championships() -> None:
    draft, _ = parse_resume(BRAZILIAN_RESUME)

    assert draft["certifications"] == [
        {"name": "AWS Certified Developer – Associate", "issuer": None, "date": "2023", "url": None},
        {
            "name": "Scrum Foundation Professional Certificate",
            "issuer": "CertiProf",
            "date": None,
            "url": None,
        },
    ]
    assert draft["projects"] == [
        {
            "name": "FinançasJá",
            "url": "github.com/jpalmeida/financasja",
            "technologies": ["React Native", "Firebase"],
            "highlights": ["App de controle financeiro pessoal com React Native e Firebase."],
        }
    ]
    assert draft["championships"] == [
        {
            "name": "Hackathon CCR 2021",
            "organizer": None,
            "date": "2021",
            "result": "1º lugar",
            "highlights": [],
        }
    ]


def test_reads_an_english_resume() -> None:
    draft, _ = parse_resume(ENGLISH_RESUME)

    assert draft["name"] == "Priya Raman"
    assert draft["contact"]["phone"] == "+1 415 555 0134"
    assert draft["contact"]["links"] == [{"kind": "github", "url": "github.com/priyaraman"}]
    assert draft["experiences"][0]["title"] == "Senior Software Engineer"
    assert draft["experiences"][0]["company"] == "Stripe"
    assert draft["experiences"][0]["end"] is None
    assert draft["education"][0]["institution"] == "University of Toronto"
    assert draft["skills"]["cloud"] == ["Kubernetes", "Google Cloud"]
    assert draft["languages"] == [{"name": "Inglês", "level": "C2"}, {"name": "Português", "level": "B1"}]


def test_reads_back_a_pdf_generated_by_tailored() -> None:
    original = ResumeContent.model_validate(resume_payload())
    with pdfplumber.open(io.BytesIO(render_pdf(original, Language.PT))) as pdf:
        text = "\n".join(page.extract_text() or "" for page in pdf.pages)

    draft, _ = parse_resume(text)

    assert draft["name"] == "Ana Souza"
    assert draft["contact"]["links"] == [{"kind": "github", "url": "github.com/ana-souza"}]
    assert draft["experiences"][0]["title"] == "Desenvolvedora backend"
    assert draft["experiences"][0]["company"] == "Acme"
    assert draft["projects"][0]["name"] == "Rotas Abertas"
    assert draft["projects"][0]["technologies"] == ["Python", "FastAPI"]
    assert draft["education"][0]["institution"] == "UFRGS"
    assert draft["skills"]["databases"] == ["PostgreSQL"]
    assert draft["languages"] == [{"name": "Português", "level": "native"}, {"name": "Inglês", "level": "B2"}]
    assert draft["certifications"][0]["issuer"] == "Amazon Web Services"
    assert draft["championships"][0]["result"] == "1º lugar"
    assert ResumeContent.model_validate(draft).name == "Ana Souza"


def test_an_unstructured_text_still_returns_an_empty_draft() -> None:
    draft, filled = parse_resume("só um texto qualquer sem seções")

    assert draft["experiences"] == []
    assert filled == []


LATEX_RESUME = """
Lucas Moraes
Desenvolvedor Backend
lucas.moraes@example.com linkedin.com/in/lucas-moraes-dev github.com/lucasmoraes (92) 99123-4567
PERFIL PROFISSIONAL
Graduando em Engenharia de Software, com experiência em APIs REST e testes automatizados.
EXPERIÊNCIA PROFISSIONAL
Estagiário em Desenvolvimento de Software 04/2026 – Presente
Rio Verde Tecnologia | Fábrica de Software da Região Norte Remoto
Desenvolvo sistemas web para o instituto de previdência do estado utilizando Java, Spring Boot e
•
TypeScript.
Crio testes unitários com JUnit, mantendo a cobertura acima de 85% e aumentando a
•
confiabilidade das aplicações.
Stack: Java, Spring Boot, TypeScript, PostgreSQL, JUnit.
Estagiário em Desenvolvimento Full Stack 03/2025 – 10/2025
Companhia de Águas do Amazonas - (Cosama) Manaus, Amazonas
Desenvolvi um aplicativo para motoristas e um painel administrativo web, substituindo
•
processos manuais por fluxos digitais.
Stack: JavaScript, React, PHP, Laravel.
FORMAÇÃO ACADÊMICA
Bacharelado em Engenharia de Software 03/2024 – Presente
Universidade Federal do Amazonas Manaus, Amazonas
Cursando o 6º semestre | Previsão de conclusão: 03/2028
"""


def test_reads_a_latex_layout_with_dates_beside_the_role() -> None:
    draft, _ = parse_resume(LATEX_RESUME)

    first, second = draft["experiences"]
    assert first["title"] == "Estagiário em Desenvolvimento de Software"
    assert first["company"] == "Rio Verde Tecnologia"
    assert (first["start"], first["end"], first["location"]) == ("04/2026", None, "Remoto")
    assert first["highlights"] == [
        "Desenvolvo sistemas web para o instituto de previdência do estado utilizando Java, Spring Boot e "
        "TypeScript.",
        "Crio testes unitários com JUnit, mantendo a cobertura acima de 85% e aumentando a "
        "confiabilidade das aplicações.",
        "Stack: Java, Spring Boot, TypeScript, PostgreSQL, JUnit.",
    ]
    assert second["company"] == "Companhia de Águas do Amazonas"
    assert (second["start"], second["end"], second["location"]) == ("03/2025", "10/2025", "Manaus, Amazonas")
    assert draft["education"] == [
        {
            "degree": "Bacharelado em Engenharia de Software",
            "institution": "Universidade Federal do Amazonas",
            "start": "03/2024",
            "end": None,
        }
    ]
    assert draft["skills"]["frameworks"] == ["Spring Boot", "React", "Laravel"]
