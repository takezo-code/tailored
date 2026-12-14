from fastapi import APIRouter, UploadFile

from tailored.resumes.catalog import SKILL_CATEGORIES
from tailored.resumes.parsing import parse_resume
from tailored.resumes.pdf_text import extract_text
from tailored.resumes.schemas import (
    CatalogResponse,
    ImportResponse,
    ResumeContent,
    ResumeResponse,
    SkillCategoryResponse,
)
from tailored.resumes.service import ResumeServiceDep

router = APIRouter(prefix="/api/resume", tags=["resume"])


@router.get("")
def get_resume(service: ResumeServiceDep) -> ResumeResponse:
    return service.current()


@router.get("/catalog")
def get_catalog() -> CatalogResponse:
    return CatalogResponse(
        skill_categories=[
            SkillCategoryResponse(key=category.key, label=category.label, options=list(category.options))
            for category in SKILL_CATEGORIES
        ]
    )


@router.put("")
def save_resume(content: ResumeContent, service: ResumeServiceDep) -> ResumeResponse:
    return service.save_content(content)


@router.post("/source")
async def upload_source(file: UploadFile, service: ResumeServiceDep) -> ResumeResponse:
    return service.save_source_text(extract_text(await file.read()))


@router.post("/import")
async def import_resume(file: UploadFile, service: ResumeServiceDep) -> ImportResponse:
    text = extract_text(await file.read())
    service.save_source_text(text)
    draft, filled = parse_resume(text)
    return ImportResponse(source_text=text, draft=draft, filled=filled)
