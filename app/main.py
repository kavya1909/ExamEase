import os, io
from flask import Blueprint, render_template, request, redirect, url_for, current_app, jsonify, send_file, flash
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from .utils import build_docx_bytes, build_pdf_bytes
from . import mongo
from bson import ObjectId
import pandas as pd
import base64

main_bp = Blueprint("main", __name__, template_folder="templates")

@main_bp.route("/")
@login_required
def dashboard():
    school = current_user.school_name

    standards = mongo.db.questions.distinct("standard", {"school_name": school})
    subjects = mongo.db.questions.distinct("subject", {"school_name": school})

    return render_template(
        "dashboard.html",
        user=current_user.username,
        school=school,
        standards=sorted(standards),
        subjects=sorted(subjects)
    )

@main_bp.route("/editor", methods=["POST"])
@login_required
def editor():
    standard = request.form.get("standard")
    subject = request.form.get("subject")
    school = current_user.school_name

    chapters = mongo.db.questions.distinct(
        "chapter",
        {"standard": standard, "subject": subject, "school_name": school}
    )

    return render_template(
        "editor.html",
        standard=standard,
        subject=subject,
        chapters=sorted(chapters)
    )

@main_bp.route("/api/questions")
@login_required
def api_questions():
    standard = request.args.get("standard")
    subject = request.args.get("subject")
    chapter = request.args.get("chapter")

    query = {
        "standard": standard,
        "subject": subject,
        "school_name": current_user.school_name  # ✅ restrict to same school
    }
    if chapter and chapter != "__all__":
        query["chapter"] = chapter

    questions = list(mongo.db.questions.find(query))
    out = []
    for q in questions:
        out.append({
            "id": str(q["_id"]),
            "standard": q["standard"],
            "subject": q["subject"],
            "chapter": q["chapter"],
            "category": q["category"],
            "text": q["text"],
            "image_filename": q.get("image_filename")
        })
    return jsonify(out)
@main_bp.route("/api/add_question", methods=["POST"])
@login_required
def api_add_question():
    std = request.form.get("standard")
    sub = request.form.get("subject")
    chap = request.form.get("chapter") or "Misc"
    cat = request.form.get("category") or "short"
    text = request.form.get("text") or ""
    f = request.files.get("file")
    filename = None
    image_data = None

    if f and f.filename:
        # save to disk as before
        filename = f"{int(pd.Timestamp.now().timestamp())}_{secure_filename(f.filename)}"
        f.save(os.path.join(current_app.config["UPLOAD_FOLDER"], filename))

        # ✅ store image content as base64
        f.seek(0)
        image_data = base64.b64encode(f.read()).decode('utf-8')

    mongo.db.questions.insert_one({
        "standard": std,
        "subject": sub,
        "chapter": chap,
        "category": cat,
        "text": text,
        "image_filename": filename,
        "image_data": image_data,  # ✅ added
        "school_name": current_user.school_name
    })

    return jsonify({"success": True})
@main_bp.route("/import", methods=["GET", "POST"])
@login_required
def import_questions():
    import base64

    if request.method == "POST":
        # Uploaded Excel/CSV
        f = request.files.get("file")
        if not f:
            flash("No file uploaded.")
            return redirect(url_for("main.import_questions"))

        # All uploaded images (optional)
        uploaded_images = request.files.getlist("images")
        image_map = {}

        # ✅ Preload all uploaded images into a dict
        for img in uploaded_images:
            filename = secure_filename(img.filename)
            image_map[filename] = base64.b64encode(img.read()).decode("utf-8")

        # Read the spreadsheet
        ext = f.filename.rsplit(".", 1)[-1].lower()
        try:
            df = pd.read_excel(f) if ext in ("xls", "xlsx") else pd.read_csv(f)
        except Exception as e:
            flash(f"Could not read file: {e}")
            return redirect(url_for("main.import_questions"))

        # Build question records
        records = []
        for _, row in df.iterrows():
            std = str(row.get("standard", "")).strip()
            sub = str(row.get("subject", "")).strip()
            chap = str(row.get("chapter", "Misc")).strip() or "Misc"
            cat = str(row.get("category", "short")).strip() or "short"
            text = str(row.get("text", "")).strip()
            img_filename = str(row.get("image_filename", "")).strip() or None
            image_data = None

            # ✅ Match uploaded image by filename
            if img_filename and img_filename in image_map:
                image_data = image_map[img_filename]

            records.append({
                "standard": std,
                "subject": sub,
                "chapter": chap,
                "category": cat,
                "text": text,
                "image_filename": img_filename,
                "image_data": image_data,
                "school_name": current_user.school_name
            })

        if records:
            mongo.db.questions.insert_many(records)
            flash(f"Imported {len(records)} questions successfully!")
        else:
            flash("No valid records found.")

        return redirect(url_for("main.dashboard"))

    return render_template("import.html")

@main_bp.route("/questions")
@login_required
def manage_questions():
    school = current_user.school_name

    questions = list(
        mongo.db.questions.find({"school_name": school})
        .sort([("standard", 1), ("subject", 1), ("chapter", 1)])
    )

    return render_template("manage_questions.html", questions=questions)

@main_bp.route("/questions/delete/<string:question_id>", methods=["POST"])
@login_required
def delete_question(question_id):
    q = mongo.db.questions.find_one({"_id": ObjectId(question_id)})
    if not q:
        flash("Question not found")
        return redirect(url_for("main.manage_questions"))

    if q.get("image_filename"):
        try:
            os.remove(os.path.join(current_app.config["UPLOAD_FOLDER"], q["image_filename"]))
        except Exception:
            pass

    mongo.db.questions.delete_one({"_id": ObjectId(question_id)})
    flash("Question deleted.")
    return redirect(url_for("main.manage_questions"))

@main_bp.route("/download/docx", methods=["POST"])
@login_required
def download_docx():
    payload = request.get_json()
    upload_folder = os.path.abspath(current_app.config["UPLOAD_FOLDER"])
    docx_bytes = build_docx_bytes(payload, upload_folder)
    return send_file(io.BytesIO(docx_bytes),
                     as_attachment=True,
                     download_name="question_paper.docx",
                     mimetype="application/vnd.openxmlformats-officedocument.wordprocessingml.document")

@main_bp.route("/download/pdf", methods=["POST"])
@login_required
def download_pdf():
    payload = request.get_json()
    upload_folder = os.path.abspath(current_app.config["UPLOAD_FOLDER"])
    html = render_template("paper.html", payload=payload, upload_folder=upload_folder)
    pdf_bytes = build_pdf_bytes(html)
    return send_file(io.BytesIO(pdf_bytes),
                     as_attachment=True,
                     download_name="question_paper.pdf",
                     mimetype="application/pdf")
