import os
import uuid
import sys
from flask import Blueprint, request, current_app, jsonify

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'core'))
import pdf_processor

upload_bp = Blueprint('upload', __name__)

# Session storage — در حافظه سرور
pdf_sessions: dict = {}


def allowed_file(filename: str) -> bool:
    """چک می‌کند فایل PDF است."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() == 'pdf'


@upload_bp.route('/upload', methods=['POST'])
def upload_pdf():
    """
    دریافت PDF، پردازش، و برگرداندن session_id.
    """

    # ── Validation ───────────────────────────────────
    if 'file' not in request.files:
        return jsonify({
            "error": True,
            "message": "No file provided.",
            "code": "NO_FILE"
        }), 400

    file = request.files['file']

    if file.filename == '':
        return jsonify({
            "error": True,
            "message": "No file selected.",
            "code": "EMPTY_FILENAME"
        }), 400

    if not allowed_file(file.filename):
        return jsonify({
            "error": True,
            "message": "Only PDF files are allowed.",
            "code": "INVALID_FILE_TYPE"
        }), 400

    # ── ذخیره فایل ───────────────────────────────────
    try:
        session_id = str(uuid.uuid4())
        filename = f"{session_id}.pdf"
        upload_folder = current_app.config["UPLOAD_FOLDER"]
        images_folder = current_app.config["IMAGES_FOLDER"]
        file_path = os.path.join(upload_folder, filename)
        file.save(file_path)

        # ── پردازش PDF ───────────────────────────────
        pdf_data = pdf_processor.process_pdf(
            pdf_path=file_path,
            output_folder=images_folder
        )

        # ── ذخیره در session ─────────────────────────
        pdf_sessions[session_id] = {
            "pdf_data": pdf_data,
            "filename": file.filename
        }

        return jsonify({
            "error": False,
            "data": {
                "session_id": session_id,
                "filename": file.filename,
                "page_count": pdf_data["text"].count("--- Page "),
                "image_count": len(pdf_data["image_paths"])
            }
        }), 200

    except Exception as e:
        return jsonify({
            "error": True,
            "message": f"Failed to process PDF: {str(e)}",
            "code": "PROCESSING_ERROR"
        }), 500
