from datetime import datetime
from enum import StrEnum

from pydantic import Field

from tailored.schemas import ApiModel


class LinkKind(StrEnum):
    GITHUB = "github"
    GITLAB = "gitlab"
    LINKEDIN = "linkedin"
    PORTFOLIO = "portfolio"
    WEBSITE = "website"
    OTHER = "other"


class Link(ApiModel):
    kind: LinkKind
    url: str = Field(min_length=1, max_length=200)


class Contact(ApiModel):
    email: str | None = Field(default=None, max_length=120)
    phone: str | None = Field(default=None, max_length=40)
    location: str | None = Field(default=None, max_length=120)
    links: list[Link] = Field(default_factory=list)


class Experience(ApiModel):
    title: str = Field(min_length=1, max_length=120)
    company: str = Field(min_length=1, max_length=120)
    location: str | None = Field(default=None, max_length=120)
    start: str = Field(min_length=1, max_length=30)
    end: str | None = Field(default=None, max_length=30)
    highlights: list[str] = Field(default_factory=list)


class Education(ApiModel):
    degree: str = Field(min_length=1, max_length=160)
    institution: str = Field(min_length=1, max_length=160)
    start: str | None = Field(default=None, max_length=30)
    end: str | None = Field(default=None, max_length=30)


class LanguageSkill(ApiModel):
    name: str = Field(min_length=1, max_length=40)
    level: str = Field(min_length=1, max_length=40)


class ResumeContent(ApiModel):
    name: str = Field(min_length=1, max_length=120)
    headline: str = Field(default="", max_length=160)
    contact: Contact = Field(default_factory=Contact)
    summary: str = Field(default="", max_length=2000)
    experiences: list[Experience] = Field(default_factory=list)
    education: list[Education] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    languages: list[LanguageSkill] = Field(default_factory=list)
    certifications: list[str] = Field(default_factory=list)


class ResumeResponse(ApiModel):
    content: ResumeContent | None
    source_text: str | None
    updated_at: datetime | None
