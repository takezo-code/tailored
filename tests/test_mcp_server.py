import asyncio
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

import pytest
from mcp.server.mcpserver.exceptions import ToolError
from sqlalchemy import delete
from sqlalchemy.orm import Session

from tailored import mcp_server
from tailored.config import get_settings
from tailored.resumes.models import BaseResume
from tests.factories import resume_payload

TOOLS = {
    "get_base_resume",
    "save_base_resume",
    "list_job_postings",
    "get_job_posting",
    "save_job_posting",
    "score_match",
    "generate_resume",
}


@pytest.fixture(autouse=True)
def use_test_session(session: Session, monkeypatch: pytest.MonkeyPatch) -> None:
    @contextmanager
    def test_session() -> Iterator[Session]:
        yield session

    session.execute(delete(BaseResume))
    monkeypatch.setattr(mcp_server, "open_session", test_session)


def call(name: str, arguments: dict[str, Any]) -> Any:
    result = asyncio.run(mcp_server.server.call_tool(name, arguments))
    return result.structured_content


def test_exposes_the_resume_tailoring_tools() -> None:
    tools = asyncio.run(mcp_server.server.list_tools())

    assert {tool.name for tool in tools} == TOOLS


def test_runs_the_whole_tailoring_flow(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(get_settings(), "output_dir", tmp_path)
    call("save_base_resume", {"resume": resume_payload()})
    job = call(
        "save_job_posting",
        {"title": "Backend Python", "description": "Python, FastAPI, Kubernetes e AWS.", "company": "Acme"},
    )

    before = call("score_match", {"job_posting_id": job["id"]})
    tailored = resume_payload(
        skills={"languages": ["Python"], "frameworks": ["FastAPI"], "cloud": ["Kubernetes", "AWS"]}
    )
    generated = call("generate_resume", {"job_posting_id": job["id"], "language": "en", "resume": tailored})

    assert "Kubernetes" in before["missingTerms"]
    assert generated["scoreBefore"] == before["score"]
    assert generated["scoreAfter"] == 100
    assert generated["language"] == "en"
    saved = Path(generated["filePath"])
    assert saved.parent == tmp_path
    assert saved.name == generated["fileName"]
    assert saved.read_bytes().startswith(b"%PDF")


def test_keeps_an_existing_pdf_with_the_same_name(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(get_settings(), "output_dir", tmp_path)
    (tmp_path / "resume.pdf").write_bytes(b"old")

    saved = mcp_server.save_pdf("resume.pdf", 7, b"%PDF-new")

    assert saved == tmp_path / "resume-7.pdf"
    assert (tmp_path / "resume.pdf").read_bytes() == b"old"


def test_reports_business_errors_as_tool_errors() -> None:
    with pytest.raises(ToolError, match="Vaga 999999 não encontrada"):
        call("get_job_posting", {"job_posting_id": 999999})
