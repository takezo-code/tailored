from datetime import UTC, datetime
from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from tailored.database import get_session
from tailored.errors import BusinessRuleError
from tailored.resumes.models import BaseResume
from tailored.resumes.schemas import ResumeContent, ResumeResponse

SINGLETON_ID = 1


class ResumeService:
    def __init__(self, session: Session) -> None:
        self.session = session

    def current(self) -> ResumeResponse:
        resume = self.session.get(BaseResume, SINGLETON_ID)
        if resume is None:
            return ResumeResponse(content=None, source_text=None, updated_at=None)
        return self._response(resume)

    def require_content(self) -> ResumeContent:
        content = self.current().content
        if content is None:
            raise BusinessRuleError("Cadastre o currículo base antes de continuar")
        return content

    def save_content(self, content: ResumeContent) -> ResumeResponse:
        resume = self._load_or_create()
        resume.content = content.model_dump(mode="json")
        return self._save(resume)

    def save_source_text(self, text: str) -> ResumeResponse:
        resume = self._load_or_create()
        resume.source_text = text
        return self._save(resume)

    def _load_or_create(self) -> BaseResume:
        resume = self.session.get(BaseResume, SINGLETON_ID)
        if resume is None:
            resume = BaseResume(id=SINGLETON_ID)
            self.session.add(resume)
        return resume

    def _save(self, resume: BaseResume) -> ResumeResponse:
        resume.updated_at = datetime.now(UTC)
        self.session.commit()
        return self._response(resume)

    @staticmethod
    def _response(resume: BaseResume) -> ResumeResponse:
        content = None if resume.content is None else ResumeContent.model_validate(resume.content)
        return ResumeResponse(content=content, source_text=resume.source_text, updated_at=resume.updated_at)


def get_resume_service(session: Annotated[Session, Depends(get_session)]) -> ResumeService:
    return ResumeService(session)


ResumeServiceDep = Annotated[ResumeService, Depends(get_resume_service)]
