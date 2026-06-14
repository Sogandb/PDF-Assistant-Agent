import os
import sys
from flask import Blueprint, request, jsonify

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'core'))
import agents

from routes.upload import pdf_sessions

chat_bp = Blueprint('chat', __name__)


@chat_bp.route('/chat', methods=['POST'])
def chat():
    data = request.get_json()

    # ── Validation ───────────────────────────────────
    if not data:
        return jsonify({
            "error": True,
            "message": "Request body is required.",
            "code": "NO_BODY"
        }), 400

    session_id = data.get("session_id", "").strip()
    question = data.get("question", "").strip()

    if not session_id:
        return jsonify({
            "error": True,
            "message": "session_id is required.",
            "code": "NO_SESSION_ID"
        }), 400

    if not question:
        return jsonify({
            "error": True,
            "message": "Question cannot be empty.",
            "code": "EMPTY_QUESTION"
        }), 400

    if session_id not in pdf_sessions:
        return jsonify({
            "error": True,
            "message": "Session not found. Please upload a PDF first.",
            "code": "SESSION_NOT_FOUND"
        }), 404

    # ── AI Pipeline ──────────────────────────────────
    try:
        pdf_data = pdf_sessions[session_id]["pdf_data"]

        answer = agents.planner(
            question=question,
            pdf_data=pdf_data
        )

        return jsonify({
            "error": False,
            "data": {
                "question": question,
                "answer": answer
            }
        }), 200

    except Exception as e:
        import traceback
        print("❌ FULL ERROR:")
        print(traceback.format_exc())
        return jsonify({
            "error": True,
            "message": f"Failed to generate answer: {str(e)}",
            "code": "AI_ERROR"
        }), 500
