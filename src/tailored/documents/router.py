from fastapi import APIRouter, Response, status

from tailored.documents.models import GeneratedResume
from tailored.documents.schemas import (
    GeneratedResumeResponse,
    GeneratedResumeSummary,
    GenerateRequest,
    JobReference,
)
from tailored.documents.service import DocumentServiceDep
from tailored.resumes.schemas import ResumeContent

router = APIRouter(prefix="/api/generated-resumes", tags=["generated resumes"])


@router.get("")
def list_generated(service: DocumentServiceDep) -> list[GeneratedResumeSummary]:
    return [summary(document) for document in service.list()]


@router.post("", status_code=status.HTTP_201_CREATED)
def generate(request: GenerateRequest, service: DocumentServiceDep) -> GeneratedResumeResponse:
    return detail(service.generate(request.job_posting_id, request.language, request.content))


@router.get("/{document_id}")
def get_generated(document_id: int, service: DocumentServiceDep) -> GeneratedResumeResponse:
    return detail(service.get(document_id))


@router.get("/{document_id}/pdf", response_class=Response)
def download(document_id: int, service: DocumentServiceDep) -> Response:
    name, pdf = service.pdf(document_id)
    headers = {"Content-Disposition": f'attachment; filename="{name}"'}
    return Response(pdf, media_type="application/pdf", headers=headers)


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_generated(document_id: int, service: DocumentServiceDep) -> Response:
    service.delete(document_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


def summary(document: GeneratedResume) -> GeneratedResumeSummary:
    return GeneratedResumeSummary(**fields(document))


def detail(document: GeneratedResume) -> GeneratedResumeResponse:
    return GeneratedResumeResponse(**fields(document), content=ResumeContent.model_validate(document.content))


def fields(document: GeneratedResume) -> dict[str, object]:
    return {
        "id": document.id,
        "job_posting": JobReference.model_validate(document.job_posting),
        "language": document.language,
        "score_before": document.score_before,
        "score_after": document.score_after,
        "missing_terms": document.missing_terms,
        "file_name": document.file_name,
        "created_at": document.created_at,
        "download_url": f"/api/generated-resumes/{document.id}/pdf",
    }
