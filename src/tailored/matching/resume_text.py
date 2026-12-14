from tailored.resumes.schemas import ResumeContent


def resume_text(content: ResumeContent) -> str:
    parts: list[str] = [content.headline, content.summary]
    for experience in content.experiences:
        parts.extend([experience.title, experience.company, *experience.highlights])
    for education in content.education:
        parts.extend([education.degree, education.institution])
    parts.extend(content.skills.all())
    parts.extend(f"{language.name} {language.level}" for language in content.languages)
    parts.extend(content.certifications)
    return "\n".join(part for part in parts if part)
