from typing import Annotated

from fastapi import Depends
from sqlalchemy import exists, select
from sqlalchemy.orm import Session

from tailored.database import get_session
from tailored.documents.models import GeneratedResume
from tailored.errors import BusinessRuleError, InvalidRequestError, NotFoundError
from tailored.jobs.models import JobPosting, JobSource
from tailored.jobs.ocr import image_to_text
from tailored.jobs.schemas import MAX_DESCRIPTION, JobPostingRequest


class JobPostingService:
    def __init__(self, session: Session) -> None:
        self.session = session

    def list(self) -> list[JobPosting]:
        query = select(JobPosting).order_by(JobPosting.created_at.desc(), JobPosting.id.desc())
        return list(self.session.scalars(query))

    def get(self, job_id: int) -> JobPosting:
        job = self.session.get(JobPosting, job_id)
        if job is None:
            raise NotFoundError(f"Vaga {job_id} não encontrada")
        return job

    def create_from_text(self, request: JobPostingRequest) -> JobPosting:
        return self._create(request.title, request.company, request.description, JobSource.TEXT)

    def create_from_image(self, title: str, company: str | None, image: bytes) -> JobPosting:
        description = image_to_text(image)
        if len(description) > MAX_DESCRIPTION:
            raise InvalidRequestError("O texto lido da imagem é longo demais para uma vaga")
        return self._create(title, company, description, JobSource.IMAGE)

    def delete(self, job_id: int) -> None:
        job = self.get(job_id)
        if self.session.scalar(select(exists().where(GeneratedResume.job_posting_id == job_id))):
            raise BusinessRuleError("A vaga tem currículos gerados. Exclua esses currículos antes da vaga")
        self.session.delete(job)
        self.session.commit()

    def _create(self, title: str, company: str | None, description: str, source: JobSource) -> JobPosting:
        job = JobPosting(
            title=title.strip(),
            company=company.strip() if company and company.strip() else None,
            description=description.strip(),
            source=source,
        )
        self.session.add(job)
        self.session.commit()
        self.session.refresh(job)
        return job


def get_job_posting_service(session: Annotated[Session, Depends(get_session)]) -> JobPostingService:
    return JobPostingService(session)


JobPostingServiceDep = Annotated[JobPostingService, Depends(get_job_posting_service)]
