from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from sqlalchemy.orm import Session

from tailored.config import get_settings
from tailored.database import get_session_factory
from tailored.documents.models import Language
from tailored.documents.service import DocumentService
from tailored.errors import AppError
from tailored.jobs.schemas import JobPostingRequest, JobPostingResponse, JobPostingSummary
from tailored.jobs.service import JobPostingService
from tailored.matching.schemas import MatchResponse
from tailored.matching.service import MatchingService
from tailored.migrate import upgrade_database
from tailored.resumes.schemas import ResumeContent
from tailored.resumes.service import ResumeService

INSTRUCTIONS = """
Tailored adapta o currículo da pessoa para uma vaga e gera um PDF pronto para ATS.

Fluxo:
1. Chame get_base_resume. Se não houver conteúdo estruturado, mas houver sourceText, monte o currículo a
   partir desse texto, confirme com a pessoa e salve com save_base_resume.
2. Encontre a vaga com list_job_postings ou cadastre o texto que a pessoa colou com save_job_posting.
   Se a pessoa mandar um print ou foto da vaga, leia o texto da imagem e salve com save_job_posting.
3. Chame score_match para ver a nota atual e os termos que faltam.
4. Reescreva o currículo para a vaga no idioma escolhido pela pessoa (pt ou en). Use os termos da vaga
   somente quando forem verdade para a pessoa. Nunca invente cargos, empresas, datas, formações ou
   habilidades.
5. Opcionalmente, confira a nova nota com score_match passando o currículo reescrito.
6. Chame generate_resume e entregue o caminho do PDF salvo (filePath), a nota antes e depois e os termos
   que ainda faltam.
"""

server = MCPServer("Tailored", instructions=INSTRUCTIONS, version="0.3.0")


@contextmanager
def open_session() -> Iterator[Session]:
    with get_session_factory()() as session:
        yield session


@contextmanager
def tool_errors() -> Iterator[None]:
    try:
        yield
    except AppError as error:
        raise ToolError(error.detail) from error


def dump(model: Any) -> dict[str, Any]:
    data: dict[str, Any] = model.model_dump(mode="json", by_alias=True)
    return data


@server.tool(
    description="Returns the base resume: structured content (or null) and the text extracted from the PDF."
)
def get_base_resume() -> dict[str, Any]:
    with open_session() as session:
        return dump(ResumeService(session).current())


@server.tool(
    description="Saves the structured base resume, usually built from the text extracted from the PDF."
)
def save_base_resume(resume: ResumeContent) -> dict[str, Any]:
    with open_session() as session, tool_errors():
        return dump(ResumeService(session).save_content(resume))


@server.tool(description="Lists the saved job postings, newest first, without their descriptions.")
def list_job_postings() -> list[dict[str, Any]]:
    with open_session() as session:
        return [dump(JobPostingSummary.model_validate(job)) for job in JobPostingService(session).list()]


@server.tool(description="Returns a job posting with its full description.")
def get_job_posting(job_posting_id: int) -> dict[str, Any]:
    with open_session() as session, tool_errors():
        return dump(JobPostingResponse.model_validate(JobPostingService(session).get(job_posting_id)))


@server.tool(
    description="Saves a job posting from text the person pasted or that you read from a screenshot."
)
def save_job_posting(title: str, description: str, company: str | None = None) -> dict[str, Any]:
    with open_session() as session, tool_errors():
        request = JobPostingRequest(title=title, company=company, description=description)
        return dump(JobPostingResponse.model_validate(JobPostingService(session).create_from_text(request)))


@server.tool(
    description="Scores a resume against a job posting (0-100) by keywords. Defaults to the base resume."
)
def score_match(job_posting_id: int, resume: ResumeContent | None = None) -> dict[str, Any]:
    with open_session() as session, tool_errors():
        service = MatchingService(session)
        if resume is None:
            return dump(MatchResponse.of(service.match_base_resume(job_posting_id)))
        return dump(MatchResponse.of(service.match(job_posting_id, resume)))


@server.tool(
    description="Generates the ATS-friendly PDF for the tailored resume in the chosen language (pt or en)."
)
def generate_resume(job_posting_id: int, language: Language, resume: ResumeContent) -> dict[str, Any]:
    with open_session() as session, tool_errors():
        document = DocumentService(session).generate(job_posting_id, language, resume)
        return {
            "id": document.id,
            "fileName": document.file_name,
            "language": document.language,
            "scoreBefore": document.score_before,
            "scoreAfter": document.score_after,
            "missingTerms": document.missing_terms,
            "filePath": str(save_pdf(document.file_name, document.id, document.pdf)),
        }


def save_pdf(file_name: str, document_id: int, pdf: bytes) -> Path:
    folder = get_settings().output_dir
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / file_name
    if target.exists():
        target = folder / f"{target.stem}-{document_id}{target.suffix}"
    target.write_bytes(pdf)
    return target


@server.prompt(description="Adapts the base resume to a saved job posting.")
def tailor_resume(job_posting_id: int, language: Language) -> str:
    idiom = "português" if language is Language.PT else "inglês"
    return (
        f"Adapte meu currículo base para a vaga {job_posting_id}, em {idiom}. "
        "Siga o fluxo do Tailored: veja a nota atual, reescreva sem inventar nada e gere o PDF."
    )


def main() -> None:
    upgrade_database()
    server.run()


if __name__ == "__main__":
    main()
