from typing import Annotated

from fastapi import APIRouter, Form, Response, UploadFile, status

from tailored.jobs.models import JobPosting
from tailored.jobs.schemas import JobPostingRequest, JobPostingResponse, JobPostingSummary
from tailored.jobs.service import JobPostingServiceDep

router = APIRouter(prefix="/api/job-postings", tags=["job postings"])


@router.get("")
def list_job_postings(service: JobPostingServiceDep) -> list[JobPostingSummary]:
    return [JobPostingSummary.model_validate(job) for job in service.list()]


@router.get("/{job_id}")
def get_job_posting(job_id: int, service: JobPostingServiceDep) -> JobPostingResponse:
    return JobPostingResponse.model_validate(service.get(job_id))


@router.post("", status_code=status.HTTP_201_CREATED)
def create_job_posting(request: JobPostingRequest, service: JobPostingServiceDep) -> JobPostingResponse:
    return response(service.create_from_text(request))


@router.post("/image", status_code=status.HTTP_201_CREATED)
async def create_job_posting_from_image(
    title: Annotated[str, Form(min_length=1, max_length=160)],
    file: UploadFile,
    service: JobPostingServiceDep,
    company: Annotated[str | None, Form(max_length=120)] = None,
) -> JobPostingResponse:
    return response(service.create_from_image(title, company, await file.read()))


@router.delete("/{job_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_job_posting(job_id: int, service: JobPostingServiceDep) -> Response:
    service.delete(job_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


def response(job: JobPosting) -> JobPostingResponse:
    return JobPostingResponse.model_validate(job)
