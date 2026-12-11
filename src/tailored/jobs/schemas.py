from datetime import datetime

from pydantic import Field

from tailored.jobs.models import JobSource
from tailored.schemas import ApiModel

MAX_DESCRIPTION = 20_000


class JobPostingRequest(ApiModel):
    title: str = Field(min_length=1, max_length=160)
    company: str | None = Field(default=None, max_length=120)
    description: str = Field(min_length=1, max_length=MAX_DESCRIPTION)


class JobPostingSummary(ApiModel):
    id: int
    title: str
    company: str | None
    source: JobSource
    created_at: datetime


class JobPostingResponse(JobPostingSummary):
    description: str
