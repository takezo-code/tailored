from jinja2 import Environment, PackageLoader, select_autoescape
from weasyprint import HTML

from tailored.documents.labels import LABELS
from tailored.documents.models import Language
from tailored.resumes.schemas import ResumeContent

environment = Environment(
    loader=PackageLoader("tailored.documents", "templates"),
    autoescape=select_autoescape(["html"]),
    trim_blocks=True,
    lstrip_blocks=True,
)


def render_html(content: ResumeContent, language: Language) -> str:
    template = environment.get_template("resume.html")
    return template.render(resume=content, labels=LABELS[language], language=language.value)


def render_pdf(content: ResumeContent, language: Language) -> bytes:
    pdf: bytes = HTML(string=render_html(content, language)).write_pdf()
    return pdf
