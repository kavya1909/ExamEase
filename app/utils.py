import io
import os
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
from weasyprint import HTML, CSS

CATEGORY_TITLES = {
    "mcq": "I. Choose the correct answer from the given options",
    "fill_blank": "II. Fill in the blanks",
    "short": "III. Answer in one sentence",
    "long": "IV. Answer in detail"
}

CATEGORY_ORDER = ["mcq", "fill_blank", "short", "long"]

def _add_centered_paragraph(doc, text, size=12, bold=False, underline=False):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = bold
    r.underline = underline
    r.font.size = Pt(size)
    p.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
    return p

def build_docx_bytes(payload, upload_folder):
    doc = Document()

    school = payload.get("school_name")
    exam_name = payload.get("exam_name") or f"{payload.get('standard')} {payload.get('subject')} - Question Paper"
    total_time = payload.get("total_time")
    total_marks = payload.get("total_marks")
    subject = payload.get("subject") or ""
    date = payload.get("exam_date") or ""

    # --- Title Section ---
    if school:
        _add_centered_paragraph(doc, school, size=16, bold=True)
    _add_centered_paragraph(doc, exam_name, size=14, bold=True, underline=True)
    doc.add_paragraph("")  # spacing

    # --- Meta Info Table (like PDF header) ---
    table = doc.add_table(rows=2, cols=2)
    table.autofit = False
    table.allow_autofit = True
    table.columns[0].width = Inches(3)
    table.columns[1].width = Inches(3)

    # Left cell (Subject + Time Allowed)
    left_cell = table.cell(0, 0)
    left_cell.text = f"Subject: {subject}\nTime Allowed: {total_time or ''}"
    for p in left_cell.paragraphs:
        p.runs[0].font.bold = True

    # Right cell (Date + Max Marks)
    right_cell = table.cell(0, 1)
    right_cell.text = f"Date: {date}\nMax. Marks: {total_marks or ''}"
    for p in right_cell.paragraphs:
        p.alignment = WD_PARAGRAPH_ALIGNMENT.RIGHT
        p.runs[0].font.bold = True

    # --- Class line below the table ---
    doc.add_paragraph("")
    class_para = doc.add_paragraph(f"CLASS: {payload.get('standard', '')}")
    class_para.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
        # --- Horizontal line before General Instructions ---
    p = doc.add_paragraph()
    p.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
    p.add_run("_________________________________________________________________________________________________________")

    doc.add_paragraph("")  # small space

    # --- General Instructions ---
    doc.add_paragraph("1. GENERAL INSTRUCTIONS").runs[0].bold = True
    for line in [
        "All questions are compulsory unless stated otherwise.",
        "Read each question carefully and answer as instructed.",
        "Write your answers on the separate answer sheet where required.",
        "Marks for each question/section are indicated alongside.",
    ]:
        para = doc.add_paragraph()
        para.add_run("• ").bold = True
        para.add_run(line)

    doc.add_paragraph("")

    # --- Add Questions by Category ---
    ordered_cats = sorted(
        payload.get("categories", []),
        key=lambda c: CATEGORY_ORDER.index(c["category"]) if c["category"] in CATEGORY_ORDER else 99
    )

    for cat in ordered_cats:
        qs = cat.get("questions", [])
        if not qs:
            continue

        title = CATEGORY_TITLES.get(cat["category"], cat["category"].upper())
        doc.add_paragraph(title).runs[0].bold = True

        marks = cat.get("marks_per_question", 1)
        subtotal = marks * len(qs)
        doc.add_paragraph(f"{len(qs)} × {marks} = {subtotal}").runs[0].italic = True

        for i, q in enumerate(qs, 1):
            pq = doc.add_paragraph(f"{i}. {q.get('text','')}")
            if q.get("image_filename"):
                img_path = os.path.join(upload_folder, q["image_filename"])
                if os.path.exists(img_path):
                    doc.add_picture(img_path, width=Inches(4.5))
                elif q.get("image_data"):  # ✅ fallback to DB image
                    import base64
                    from io import BytesIO
                    img_bytes = base64.b64decode(q["image_data"])
                    doc.add_picture(BytesIO(img_bytes), width=Inches(4.5))

        doc.add_paragraph("")

    bio = io.BytesIO()
    doc.save(bio)
    return bio.getvalue()

from weasyprint import HTML
import os

def build_pdf_bytes(html):
    # 🧩 Use absolute path to the 'static/uploads' folder as base_url
    uploads_path = os.path.abspath(os.path.join(os.getcwd(), "app", "static", "uploads"))

    # ✅ Fall back to project root if that folder doesn't exist
    if not os.path.exists(uploads_path):
        uploads_path = os.path.abspath(os.getcwd())

    # Optional debug
    print("WeasyPrint base_url:", uploads_path)

    # ⚙️ Generate the PDF with correct base URL so images load properly
    return HTML(string=html, base_url=uploads_path).write_pdf()
