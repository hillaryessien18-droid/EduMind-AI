"""Downloadable PDF study notes for a lesson or a whole course: the lesson text (Markdown),
its video link and the tools for its topic. DejaVu fonts cover accented and non-Latin
letters (e.g. Yoruba ẹ, ọ) that the PDF core fonts can't print."""
import logging
import re
from pathlib import Path

import markdown
from django.utils.text import slugify
from fpdf import FPDF
from fpdf.fonts import TextStyle
from fpdf.html import DEFAULT_TAG_STYLES

# Font subsetting logs a line per PDF ("name pruned"); it's noise in the server log.
logging.getLogger("fontTools").setLevel(logging.ERROR)

FONTS = Path(__file__).resolve().parent / "fonts"
BRAND = (79, 70, 229)
MUTED = (100, 116, 139)
INK = (30, 41, 59)
# Images and raw HTML are dropped: the PDF engine would otherwise fetch any <img> URL a lesson names.
UNSAFE_TAGS = re.compile(r"<img\b[^>]*>|<(script|style|iframe)\b.*?</\1>", re.IGNORECASE | re.DOTALL)
# The site's viewer (CommonMark) starts a list right after a paragraph line; Python-Markdown needs
# a blank line first, so add one outside code blocks.
LIST_AFTER_TEXT = re.compile(r"^(?!\s*(?:[-*+]|\d+\.)\s)(\S.*)\n(?=\s*(?:[-*+]|\d+\.)\s)", re.MULTILINE)


def to_html(text: str) -> str:
    parts = re.split(r"(^```.*?^```)", text or "", flags=re.MULTILINE | re.DOTALL)
    text = "".join(p if p.startswith("```") else LIST_AFTER_TEXT.sub(r"\1\n\n", p) for p in parts)
    html = markdown.markdown(text, extensions=["fenced_code", "sane_lists"])
    return UNSAFE_TAGS.sub("", html)


def filename(title: str) -> str:
    return f"{slugify(title)[:60] or 'notes'}-notes.pdf"


class NotesPDF(FPDF):
    def __init__(self, course_title: str):
        super().__init__(format="A4")
        self.course_title = course_title
        self.set_margins(18, 18, 18)
        self.set_auto_page_break(True, margin=18)
        self.add_font("DejaVu", "", FONTS / "DejaVuSans.ttf")
        self.add_font("DejaVu", "B", FONTS / "DejaVuSans-Bold.ttf")
        self.add_font("DejaVu", "I", FONTS / "DejaVuSans-Oblique.ttf")
        self.add_font("DejaVu", "BI", FONTS / "DejaVuSans-BoldOblique.ttf")
        self.add_font("DejaVuMono", "", FONTS / "DejaVuSansMono.ttf")
        self.set_title(course_title)
        self.set_creator("EduMind AI")

    def header(self):
        self.set_font("DejaVu", "", 8)
        self.set_text_color(*MUTED)
        self.cell(0, 6, f"EduMind AI  ·  {self.course_title}", new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(226, 232, 240)
        self.line(self.l_margin, self.get_y(), self.w - self.r_margin, self.get_y())
        self.ln(4)

    def footer(self):
        self.set_y(-12)
        self.set_font("DejaVu", "", 8)
        self.set_text_color(*MUTED)
        self.cell(0, 6, f"Page {self.page_no()}", align="R")

    def heading(self, text: str, size: float, color=INK, space_after: float = 2):
        self.set_font("DejaVu", "B", size)
        self.set_text_color(*color)
        self.multi_cell(0, size * 0.5, text, new_x="LMARGIN", new_y="NEXT")
        self.ln(space_after)

    def meta(self, text: str):
        self.set_font("DejaVu", "", 9)
        self.set_text_color(*MUTED)
        self.multi_cell(0, 5, text, new_x="LMARGIN", new_y="NEXT")

    def link_line(self, label: str, url: str):
        self.set_font("DejaVu", "", 9)
        self.set_text_color(*MUTED)
        self.write(5, f"{label} ")
        self.set_text_color(*BRAND)
        self.write(5, url, link=url)
        self.ln(6)

    def body(self, text: str):
        self.set_text_color(*INK)
        self.write_html(
            to_html(text),
            font_family="DejaVu",
            li_prefix_color=BRAND,
            tag_styles={
                "code": DEFAULT_TAG_STYLES["code"].replace(family="DejaVuMono"),
                "pre": DEFAULT_TAG_STYLES["pre"].replace(font_family="DejaVuMono"),
                "h1": TextStyle(font_family="DejaVu", font_style="B", font_size_pt=15, color=INK, t_margin=4, b_margin=2),
                "h2": TextStyle(font_family="DejaVu", font_style="B", font_size_pt=13, color=INK, t_margin=4, b_margin=2),
                "h3": TextStyle(font_family="DejaVu", font_style="B", font_size_pt=11.5, color=INK, t_margin=3, b_margin=1),
                "a": TextStyle(color=BRAND),
            },
        )
        self.ln(2)

    def tools(self, tools: list[dict], title: str = "Tools for this topic"):
        if not tools:
            return
        self.ln(2)
        self.heading(title, 11.5, BRAND)
        for t in tools:
            self.set_font("DejaVu", "B", 10)
            self.set_text_color(*INK)
            self.write(5.5, t["name"], link=t["url"])
            if t.get("description"):
                self.set_font("DejaVu", "", 9.5)
                self.write(5.5, f"  –  {t['description']}")
            self.ln(5.5)
            self.set_font("DejaVu", "", 8.5)
            self.set_text_color(*BRAND)
            self.write(4.5, t["url"], link=t["url"])
            self.ln(7)

    def divider(self):
        # Start a lesson on a fresh page rather than leave its heading stranded at the bottom.
        if self.get_y() > self.h - 70:
            self.add_page()
            return
        self.ln(4)
        self.set_draw_color(226, 232, 240)
        self.line(self.l_margin, self.get_y(), self.w - self.r_margin, self.get_y())
        self.ln(6)

    def lesson(self, lesson, number: str = ""):
        title = f"{number} {lesson.title}".strip()
        self.heading(title, 17 if not number else 15)
        self.meta(f"Topic: {lesson.module.title}   ·   About {lesson.estimated_minutes} min")
        if lesson.video_url:
            self.link_line("Video:", lesson.video_url)
        self.ln(3)
        self.body(lesson.content or "_This lesson has no written notes yet._")


def lesson_pdf(lesson) -> bytes:
    pdf = NotesPDF(lesson.module.course.title)
    pdf.add_page()
    pdf.lesson(lesson)
    pdf.tools(lesson.module.tools)
    return bytes(pdf.output())


def course_pdf(course) -> bytes:
    modules = list(course.modules.prefetch_related("lessons"))
    pdf = NotesPDF(course.title)
    pdf.add_page()
    pdf.heading(course.title, 22, BRAND, space_after=3)
    if course.instructor_id:
        pdf.meta(f"Instructor: {course.instructor.display_name}")
    pdf.ln(3)
    if course.description:
        pdf.body(course.description)
    pdf.heading("Contents", 13)
    pdf.set_font("DejaVu", "", 10)
    pdf.set_text_color(*INK)
    for m, module in enumerate(modules, start=1):
        pdf.set_font("DejaVu", "B", 10)
        pdf.multi_cell(0, 6, f"{m}. {module.title}", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("DejaVu", "", 10)
        for n, lesson in enumerate(module.lessons.all(), start=1):
            pdf.multi_cell(0, 5.5, f"     {m}.{n}  {lesson.title}", new_x="LMARGIN", new_y="NEXT")
    # Each topic starts a page with its tools; its lessons follow on, divided by a rule.
    for m, module in enumerate(modules, start=1):
        pdf.add_page()
        pdf.heading(f"Topic {m}: {module.title}", 19, BRAND, space_after=1)
        pdf.tools(module.tools)
        for n, lesson in enumerate(module.lessons.all(), start=1):
            pdf.divider()
            pdf.lesson(lesson, f"{m}.{n}")
    return bytes(pdf.output())
