import os
from dotenv import load_dotenv

# load_dotenv اول از همه — قبل از هر import دیگری
load_dotenv()
os.environ["GRPC_DNS_RESOLVER"] = os.getenv("GRPC_DNS_RESOLVER", "native")

from flask import Flask, jsonify
from flask_cors import CORS
from routes.upload import upload_bp
from routes.chat import chat_bp


def create_app() -> Flask:
    """Application factory pattern."""
    app = Flask(__name__)

    # ── Config ───────────────────────────────────────
    app.config["MAX_CONTENT_LENGTH"] = (
        int(os.getenv("MAX_UPLOAD_SIZE_MB", 10)) * 1024 * 1024
    )
    app.config["UPLOAD_FOLDER"] = os.path.join(
        os.path.dirname(__file__), "storage", "uploads"
    )
    app.config["IMAGES_FOLDER"] = os.path.join(
        os.path.dirname(__file__), "storage", "extracted_images"
    )

    # ── CORS ─────────────────────────────────────────
    CORS(app, resources={r"/api/*": {"origins": ["http://localhost:3000", "http://127.0.0.1:3000"]}})

    # ── Blueprints ───────────────────────────────────
    app.register_blueprint(upload_bp, url_prefix="/api")
    app.register_blueprint(chat_bp, url_prefix="/api")

    # ── Health Check ─────────────────────────────────
    @app.route("/api/health")
    def health():
        return {"error": False, "data": {"status": "ok"}}

    # ── Error Handlers ───────────────────────────────
    @app.errorhandler(413)
    def file_too_large(e):
        return jsonify({
            "error": True,
            "message": "File is too large. Maximum allowed size is 10MB. Please upload a smaller PDF.",
            "code": "FILE_TOO_LARGE"
        }), 413

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, port=5000)

