from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from tailored.documents.router import router as document_router
from tailored.errors import install_error_handlers
from tailored.extension_router import router as extension_router
from tailored.jobs.router import router as job_router
from tailored.matching.router import router as matching_router
from tailored.resumes.router import router as resume_router

STATIC_DIR = Path(__file__).parent / "static"


def create_app() -> FastAPI:
    app = FastAPI(
        title="Tailored API",
        version="0.2.0",
        description="Adapta um currículo para uma vaga e gera um PDF pronto para ATS.",
        docs_url="/api/docs",
        openapi_url="/api/openapi.json",
    )
    install_error_handlers(app)
    app.include_router(resume_router)
    app.include_router(job_router)
    app.include_router(matching_router)
    app.include_router(document_router)
    app.include_router(extension_router)

    @app.get("/api/health", tags=["health"])
    def health() -> dict[str, str]:
        return {"status": "UP"}

    app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")
    return app


app = create_app()
