from fastapi import APIRouter, UploadFile

from tailored.resumes.pdf_text import extract_text
from tailored.resumes.schemas import ResumeContent, ResumeResponse
from tailored.resumes.service import ResumeServiceDep

router = APIRouter(prefix="/api/resume", tags=["resume"])


@router.get("")
def get_resume(service: ResumeServiceDep) -> ResumeResponse:
    return service.current()


@router.put("")
def save_resume(content: ResumeContent, service: ResumeServiceDep) -> ResumeResponse:
    return service.save_content(content)


@router.post("/source")
async def upload_source(file: UploadFile, service: ResumeServiceDep) -> ResumeResponse:
    return service.save_source_text(extract_text(await file.read()))
