from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from tailored.database import get_session
from tailored.jobs.service import JobPostingService
from tailored.matching.keywords import MatchResult, extract_terms, score
from tailored.matching.resume_text import resume_text
from tailored.resumes.schemas import ResumeContent
from tailored.resumes.service import ResumeService


class MatchingService:
    def __init__(self, session: Session) -> None:
        self.jobs = JobPostingService(session)
        self.resumes = ResumeService(session)

    def match_base_resume(self, job_id: int) -> MatchResult:
        return self.match(job_id, self.resumes.require_content())

    def match(self, job_id: int, content: ResumeContent) -> MatchResult:
        job = self.jobs.get(job_id)
        return score(resume_text(content), extract_terms(f"{job.title}\n{job.description}"))


def get_matching_service(session: Annotated[Session, Depends(get_session)]) -> MatchingService:
    return MatchingService(session)


MatchingServiceDep = Annotated[MatchingService, Depends(get_matching_service)]
