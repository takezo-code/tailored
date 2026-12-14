from pathlib import Path

from fpdf import FPDF
from fpdf.enums import XPos, YPos

from tailored.documents.labels import LABELS
from tailored.documents.models import Language
from tailored.resumes.schemas import ResumeContent

FONTS = Path(__file__).parent / "fonts"
FONT = "DejaVu"
TEXT = (17, 17, 17)
LINE = 1.4
BULLET_INDENT = 5.0


class ResumePdf(FPDF):
    def __init__(self) -> None:
        super().__init__(format="A4", unit="mm")
        self.set_margins(18, 16, 18)
        self.set_auto_page_break(auto=True, margin=16)
        self.add_font(FONT, "", str(FONTS / "DejaVuSans.ttf"))
        self.add_font(FONT, "B", str(FONTS / "DejaVuSans-Bold.ttf"))
        self.set_text_color(*TEXT)
        self.set_draw_color(*TEXT)
        self.add_page()

    def line_height(self, size: float) -> float:
        return size * LINE * 25.4 / 72

    def text_block(self, text: str, size: float = 10, bold: bool = False, after: float = 1.4) -> None:
        self.set_font(FONT, "B" if bold else "", size)
        self.multi_cell(0, self.line_height(size), text, align="L", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.ln(after)

    def section(self, title: str) -> None:
        self.ln(3)
        self.set_font(FONT, "B", 11.5)
        self.multi_cell(0, self.line_height(11.5), title, align="L", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.set_line_width(0.26)
        self.line(self.l_margin, self.get_y() + 0.6, self.w - self.r_margin, self.get_y() + 0.6)
        self.ln(2.2)

    def entry(self, title: str) -> None:
        self.ln(1.6)
        self.text_block(title, size=10.5, bold=True, after=0)

    def bullets(self, items: list[str]) -> None:
        self.set_font(FONT, "", 10)
        height = self.line_height(10)
        for item in items:
            self.set_x(self.l_margin)
            self.cell(BULLET_INDENT, height, "•")
            self.multi_cell(0, height, item, align="L", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
            self.ln(0.6)

    def labeled(self, label: str, text: str) -> None:
        height = self.line_height(10)
        self.set_x(self.l_margin)
        self.set_font(FONT, "B", 10)
        self.write(height, f"{label}: ")
        self.set_font(FONT, "", 10)
        self.write(height, text)
        self.ln(height + 1.4)


def joined(parts: list[str | None], separator: str = " | ") -> str:
    return separator.join(part for part in parts if part)


def render_pdf(content: ResumeContent, language: Language) -> bytes:
    labels = LABELS[language]
    pdf = ResumePdf()
    pdf.set_title(content.name)
    pdf.set_author(content.name)
    pdf.set_lang(language.value)

    pdf.text_block(content.name, size=18, bold=True, after=0.6)
    if content.headline:
        pdf.text_block(content.headline, size=11, after=1)
    contact = content.contact
    contact_line = joined(
        [contact.email, contact.phone, contact.location, *(link.url for link in contact.links)]
    )
    if contact_line:
        pdf.text_block(contact_line, after=2)

    if content.summary:
        pdf.section(labels["summary"])
        pdf.text_block(content.summary)

    if content.experiences:
        pdf.section(labels["experience"])
        for experience in content.experiences:
            pdf.entry(f"{experience.title} | {experience.company}")
            period = f"{experience.start} - {experience.end or labels['present']}"
            pdf.text_block(joined([period, experience.location]), after=0.8)
            pdf.bullets(experience.highlights)

    if content.projects:
        pdf.section(labels["projects"])
        for project in content.projects:
            pdf.entry(joined([project.name, project.url]))
            if project.technologies:
                pdf.text_block(f"{labels['technologies']}: {', '.join(project.technologies)}", after=0.8)
            pdf.bullets(project.highlights)

    if content.education:
        pdf.section(labels["education"])
        for education in content.education:
            pdf.entry(f"{education.degree} | {education.institution}")
            if education.start or education.end:
                pdf.text_block(joined([education.start, education.end], " - "), after=0.8)

    groups = content.skills.groups()
    if groups:
        pdf.section(labels["skills"])
        for category, items in groups:
            pdf.labeled(labels[f"skill.{category}"], ", ".join(items))

    if content.championships:
        pdf.section(labels["championships"])
        for championship in content.championships:
            pdf.entry(joined([championship.name, championship.organizer]))
            if championship.result or championship.date:
                pdf.text_block(joined([championship.result, championship.date]), after=0.8)
            pdf.bullets(championship.highlights)

    if content.languages:
        pdf.section(labels["languages"])
        spoken = [
            f"{item.name} ({labels['level.native'] if item.level == 'native' else item.level})"
            for item in content.languages
        ]
        pdf.text_block(", ".join(spoken))

    if content.certifications:
        pdf.section(labels["certifications"])
        pdf.bullets(
            [joined([item.name, item.issuer, item.date, item.url]) for item in content.certifications]
        )

    return bytes(pdf.output())
