import re
import unicodedata
from typing import Annotated

from fastapi import Depends
from sqlalchemy import select
from sqlalchemy.orm import Session, undefer

from tailored.database import get_session
from tailored.documents.models import GeneratedResume, Language
from tailored.documents.renderer import render_pdf
from tailored.errors import NotFoundError
from tailored.jobs.service import JobPostingService
from tailored.matching.service import MatchingService
from tailored.resumes.schemas import ResumeContent
from tailored.resumes.service import ResumeService


class DocumentService:
    def __init__(self, session: Session) -> None:
        self.session = session
        self.jobs = JobPostingService(session)
        self.resumes = ResumeService(session)
        self.matching = MatchingService(session)

    def generate(self, job_id: int, language: Language, content: ResumeContent | None) -> GeneratedResume:
        base = self.resumes.require_content()
        job = self.jobs.get(job_id)
        final = content or base
        before = self.matching.match(job.id, base)
        after = self.matching.match(job.id, final)

        document = GeneratedResume(
            job_posting=job,
            language=language,
            content=final.model_dump(mode="json"),
            score_before=before.score,
            score_after=after.score,
            missing_terms=after.missing,
            file_name=file_name(final.name, job.title, language),
            pdf=render_pdf(final, language),
        )
        self.session.add(document)
        self.session.commit()
        self.session.refresh(document)
        return document

    def list(self) -> list[GeneratedResume]:
        query = select(GeneratedResume).order_by(GeneratedResume.created_at.desc(), GeneratedResume.id.desc())
        return list(self.session.scalars(query))

    def get(self, document_id: int) -> GeneratedResume:
        document = self.session.get(GeneratedResume, document_id)
        if document is None:
            raise NotFoundError(f"Currículo gerado {document_id} não encontrado")
        return document

    def pdf(self, document_id: int) -> tuple[str, bytes]:
        query = (
            select(GeneratedResume)
            .where(GeneratedResume.id == document_id)
            .options(undefer(GeneratedResume.pdf))
        )
        document = self.session.scalars(query).first()
        if document is None:
            raise NotFoundError(f"Currículo gerado {document_id} não encontrado")
        return document.file_name, document.pdf

    def delete(self, document_id: int) -> None:
        self.session.delete(self.get(document_id))
        self.session.commit()


def slug(text: str) -> str:
    plain = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", plain.lower()).strip("-")


def file_name(name: str, job_title: str, language: Language) -> str:
    parts = [slug(name), slug(job_title), language.value]
    return "-".join(part for part in parts if part)[:190] + ".pdf"


def get_document_service(session: Annotated[Session, Depends(get_session)]) -> DocumentService:
    return DocumentService(session)


DocumentServiceDep = Annotated[DocumentService, Depends(get_document_service)]
