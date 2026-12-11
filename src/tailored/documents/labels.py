from tailored.documents.models import Language

LABELS: dict[Language, dict[str, str]] = {
    Language.PT: {
        "summary": "Resumo",
        "experience": "Experiência",
        "education": "Formação",
        "skills": "Habilidades",
        "languages": "Idiomas",
        "certifications": "Certificações",
        "present": "Atual",
    },
    Language.EN: {
        "summary": "Summary",
        "experience": "Experience",
        "education": "Education",
        "skills": "Skills",
        "languages": "Languages",
        "certifications": "Certifications",
        "present": "Present",
    },
}
