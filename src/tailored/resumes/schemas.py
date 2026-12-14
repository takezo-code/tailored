from datetime import datetime
from enum import StrEnum
from typing import Annotated, Any

from pydantic import ConfigDict, Field, StringConstraints, field_validator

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


class Project(ApiModel):
    name: str = Field(min_length=1, max_length=120)
    url: str | None = Field(default=None, max_length=200)
    technologies: list[str] = Field(default_factory=list)
    highlights: list[str] = Field(default_factory=list)


class Certification(ApiModel):
    name: str = Field(min_length=1, max_length=160)
    issuer: str | None = Field(default=None, max_length=120)
    date: str | None = Field(default=None, max_length=30)
    url: str | None = Field(default=None, max_length=200)


class Championship(ApiModel):
    name: str = Field(min_length=1, max_length=160)
    organizer: str | None = Field(default=None, max_length=120)
    date: str | None = Field(default=None, max_length=30)
    result: str | None = Field(default=None, max_length=80)
    highlights: list[str] = Field(default_factory=list)


class LanguageLevel(StrEnum):
    NATIVE = "native"
    C2 = "C2"
    C1 = "C1"
    B2 = "B2"
    B1 = "B1"
    A2 = "A2"
    A1 = "A1"


class LanguageSkill(ApiModel):
    name: str = Field(min_length=1, max_length=40)
    level: LanguageLevel


SkillItem = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=60)]


class Skills(ApiModel):
    model_config = ConfigDict(extra="forbid")

    languages: list[SkillItem] = Field(default_factory=list)
    frameworks: list[SkillItem] = Field(default_factory=list)
    databases: list[SkillItem] = Field(default_factory=list)
    cloud: list[SkillItem] = Field(default_factory=list)
    tools: list[SkillItem] = Field(default_factory=list)
    practices: list[SkillItem] = Field(default_factory=list)

    @field_validator("*")
    @classmethod
    def without_duplicates(cls, items: list[str]) -> list[str]:
        unique: dict[str, str] = {}
        for item in items:
            unique.setdefault(item.casefold(), item)
        return list(unique.values())

    def groups(self) -> list[tuple[str, list[str]]]:
        return [(name, items) for name, items in self if items]

    def all(self) -> list[str]:
        return [item for _, items in self.groups() for item in items]


class ResumeContent(ApiModel):
    name: str = Field(min_length=1, max_length=120)
    headline: str = Field(default="", max_length=160)
    contact: Contact = Field(default_factory=Contact)
    summary: str = Field(default="", max_length=2000)
    experiences: list[Experience] = Field(default_factory=list)
    projects: list[Project] = Field(default_factory=list)
    education: list[Education] = Field(default_factory=list)
    skills: Skills = Field(default_factory=Skills)
    languages: list[LanguageSkill] = Field(default_factory=list)
    certifications: list[Certification] = Field(default_factory=list)
    championships: list[Championship] = Field(default_factory=list)


class ResumeResponse(ApiModel):
    content: ResumeContent | None
    source_text: str | None
    updated_at: datetime | None


class SkillCategoryResponse(ApiModel):
    key: str
    label: str
    options: list[str]


class CatalogResponse(ApiModel):
    skill_categories: list[SkillCategoryResponse]


class ImportResponse(ApiModel):
    source_text: str
    draft: dict[str, Any]
    filled: list[str]
