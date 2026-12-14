from datetime import datetime
from enum import StrEnum

from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column

from tailored.database import Base, UtcDateTime, utc_now


class JobSource(StrEnum):
    TEXT = "TEXT"
    IMAGE = "IMAGE"


class JobPosting(Base):
    __tablename__ = "job_postings"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(160))
    company: Mapped[str | None] = mapped_column(String(120))
    description: Mapped[str] = mapped_column(Text)
    source: Mapped[JobSource] = mapped_column(String(10))
    created_at: Mapped[datetime] = mapped_column(UtcDateTime, default=utc_now)
