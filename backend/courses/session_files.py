"""Downloadable files for a study session, built from the lesson's own text: a printable
handout (PDF) and a practice worksheet students fill in (Word). Lessons are Markdown with a
"### Key ideas" list and a "### Try it" activity; both files are built around those."""
import io
import re

from django.utils.text import slugify
from docx import Document
from docx.shared import Pt, RGBColor

from .notes_pdf import BRAND, NotesPDF

HANDOUT_TITLE = "Session handout (PDF)"
WORKSHEET_TITLE = "Practice worksheet (Word)"

SECTION = re.compile(r"^#{2,3}\s+(.+?)\s*$", re.MULTILINE)
BULLET = re.compile(r"^\s*(?:[-*+]|\d+\.)\s+(.+)$", re.MULTILINE)
INLINE = re.compile(r"\*\*(.+?)\*\*|\*(.+?)\*|`(.+?)`|\[(.+?)\]\([^)]*\)")


def plain(text: str) -> str:
    """Markdown emphasis, code and links reduced to their words."""
    return INLINE.sub(lambda m: next(g for g in m.groups() if g is not None), text).strip()


def sections(content: str) -> dict[str, str]:
    """Body text under each ### heading, keyed by the lower-cased heading."""
    parts = SECTION.split(content or "")
    return {parts[i].strip().lower(): parts[i + 1].strip() for i in range(1, len(parts) - 1, 2)}


def key_ideas(content: str) -> list[str]:
    return [plain(b) for b in BULLET.findall(sections(content).get("key ideas", ""))]


def activity(content: str) -> str:
    body = sections(content).get("try it", "")
    return plain(re.sub(r"```.*?```", "", body, flags=re.DOTALL)).strip()


def file_stem(lesson) -> str:
    return slugify(lesson.title)[:50] or "session"


def handout_pdf(lesson) -> bytes:
    pdf = NotesPDF(lesson.module.course.title)
    pdf.add_page()
    pdf.lesson(lesson)
    pdf.tools(lesson.module.tools)
    pdf.ln(4)
    pdf.heading("My notes", 13, BRAND)
    pdf.set_draw_color(203, 213, 225)
    for _ in range(8):
        pdf.ln(9)
        pdf.line(pdf.l_margin, pdf.get_y(), pdf.w - pdf.r_margin, pdf.get_y())
    return bytes(pdf.output())


def worksheet_docx(lesson) -> bytes:
    doc = Document()
    doc.styles["Normal"].font.name = "Calibri"
    doc.styles["Normal"].font.size = Pt(11)
    course = lesson.module.course
    doc.add_heading(lesson.title, level=1)
    meta = doc.add_paragraph(f"{course.title}  ·  Topic: {lesson.module.title}  ·  About {lesson.estimated_minutes} min")
    meta.runs[0].font.color.rgb = RGBColor(100, 116, 139)
    doc.add_paragraph("Name: ______________________________    Date: ______________")

    doc.add_heading("Before you start", level=2)
    doc.add_paragraph("Read the session notes and watch the session video on EduMind.")
    if lesson.video_url:
        doc.add_paragraph(f"Video: {lesson.video_url}")

    ideas = key_ideas(lesson.content)
    if ideas:
        doc.add_heading("Check your understanding", level=2)
        doc.add_paragraph("Explain each idea in your own words, with an example of your own.")
        for n, idea in enumerate(ideas, start=1):
            doc.add_paragraph(f"{n}. {idea}").runs[0].bold = True
            for _ in range(3):
                doc.add_paragraph("_" * 80)

    task = activity(lesson.content)
    if task:
        doc.add_heading("Practice activity", level=2)
        doc.add_paragraph(task)
        doc.add_paragraph("My work:")
        for _ in range(6):
            doc.add_paragraph("_" * 80)

    doc.add_heading("Reflection", level=2)
    for prompt in ("What was the most useful thing you learned in this session?",
                   "What is still unclear? Write a question to ask your tutor or the AI tutor."):
        doc.add_paragraph(prompt).runs[0].italic = True
        for _ in range(2):
            doc.add_paragraph("_" * 80)

    out = io.BytesIO()
    doc.save(out)
    return out.getvalue()


# (resource title, file name suffix, builder) for each file every demo session gets.
SESSION_FILES = [
    (HANDOUT_TITLE, "handout.pdf", handout_pdf),
    (WORKSHEET_TITLE, "worksheet.docx", worksheet_docx),
]
