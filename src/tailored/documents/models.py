from datetime import datetime
from enum import StrEnum
from typing import Any

from sqlalchemy import JSON, ForeignKey, LargeBinary, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from tailored.database import Base, UtcDateTime, utc_now
from tailored.jobs.models import JobPosting


class Language(StrEnum):
    PT = "pt"
    EN = "en"


class GeneratedResume(Base):
    __tablename__ = "generated_resumes"

    id: Mapped[int] = mapped_column(primary_key=True)
    job_posting_id: Mapped[int] = mapped_column(ForeignKey("job_postings.id"))
    job_posting: Mapped[JobPosting] = relationship(lazy="joined")
    language: Mapped[Language] = mapped_column(String(2))
    content: Mapped[dict[str, Any]] = mapped_column(JSON)
    score_before: Mapped[int]
    score_after: Mapped[int]
    missing_terms: Mapped[list[str]] = mapped_column(JSON)
    file_name: Mapped[str] = mapped_column(String(200))
    pdf: Mapped[bytes] = mapped_column(LargeBinary, deferred=True)
    created_at: Mapped[datetime] = mapped_column(UtcDateTime, default=utc_now)
