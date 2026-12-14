from tailored.documents.models import Language

LABELS: dict[Language, dict[str, str]] = {
    Language.PT: {
        "summary": "Resumo",
        "experience": "Experiência",
        "education": "Formação",
        "skills": "Habilidades",
        "skill.languages": "Linguagens de programação",
        "skill.frameworks": "Frameworks e bibliotecas",
        "skill.databases": "Bancos de dados",
        "skill.cloud": "Cloud e DevOps",
        "skill.tools": "Ferramentas",
        "skill.practices": "Metodologias e práticas",
        "languages": "Idiomas",
        "certifications": "Certificações",
        "present": "Atual",
    },
    Language.EN: {
        "summary": "Summary",
        "experience": "Experience",
        "education": "Education",
        "skills": "Skills",
        "skill.languages": "Programming languages",
        "skill.frameworks": "Frameworks and libraries",
        "skill.databases": "Databases",
        "skill.cloud": "Cloud and DevOps",
        "skill.tools": "Tools",
        "skill.practices": "Methodologies and practices",
        "languages": "Languages",
        "certifications": "Certifications",
        "present": "Present",
    },
}
