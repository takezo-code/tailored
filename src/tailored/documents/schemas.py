from datetime import datetime

from tailored.documents.models import Language
from tailored.resumes.schemas import ResumeContent
from tailored.schemas import ApiModel


class GenerateRequest(ApiModel):
    job_posting_id: int
    language: Language
    content: ResumeContent | None = None


class JobReference(ApiModel):
    id: int
    title: str
    company: str | None


class GeneratedResumeSummary(ApiModel):
    id: int
    job_posting: JobReference
    language: Language
    score_before: int
    score_after: int
    missing_terms: list[str]
    file_name: str
    created_at: datetime
    download_url: str


class GeneratedResumeResponse(GeneratedResumeSummary):
    content: ResumeContent
