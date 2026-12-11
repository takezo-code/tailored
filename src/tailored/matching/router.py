from fastapi import APIRouter

from tailored.matching.schemas import MatchResponse
from tailored.matching.service import MatchingServiceDep

router = APIRouter(prefix="/api/job-postings", tags=["matching"])


@router.get("/{job_id}/match")
def match_base_resume(job_id: int, service: MatchingServiceDep) -> MatchResponse:
    return MatchResponse.of(service.match_base_resume(job_id))
