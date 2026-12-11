from tailored.matching.keywords import MatchResult
from tailored.schemas import ApiModel


class MatchResponse(ApiModel):
    score: int
    matched_terms: list[str]
    missing_terms: list[str]

    @classmethod
    def of(cls, result: MatchResult) -> "MatchResponse":
        return cls(score=result.score, matched_terms=result.matched, missing_terms=result.missing)
