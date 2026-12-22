import logging
import os

from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended.exceptions import JWTExtendedException
from jwt.exceptions import PyJWTError

import app.models.pertanian_models
from app.config import Config
from app.extensions import jwt, limiter, swagger
from app.models.category_product_models import (
    ItemKategori,
    Kategori,
    SubKategori,
    db,
)
from app.models.user_models import User
from app.routes.auth_jwt_routes import auth_bp
from app.routes.lahan_routes import lahan_bp
from app.routes.petani_routes import petani_bp
from app.routes.swagger_doc_routes import doc_bp
from app.routes.tanaman_routes import tanaman_bp
from app.routes.validation_routes import val_bp
from app.utils.error_handlers import register_error_handlers


def register_jwt_callbacks(jwt_manager):
    @jwt_manager.unauthorized_loader
    def missing_token_callback(reason):
        return jsonify({
            "status": "fail",
            "code": 401,
            "message": f"Token otorisasi diperlukan: {reason}"
        }), 401

    @jwt_manager.invalid_token_loader
    def invalid_token_callback(reason):
        return jsonify({
            "status": "fail",
            "code": 401,
            "message": f"Token JWT tidak valid: {reason}"
        }), 401

    @jwt_manager.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        return jsonify({
            "status": "fail",
            "code": 401,
            "message": "Token JWT telah kedaluwarsa, silakan login ulang"
        }), 401


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # 1. Inisialisasi Database, JWT, Rate Limiter, & Swagger UI
    db.init_app(app)
    jwt.init_app(app)
    limiter.init_app(app)
    swagger.init_app(app)  # [UPDATE Pertemuan 13] Mengaktifkan portal /apidocs/
    register_jwt_callbacks(jwt)

    # 2. Konfigurasi Whitelist CORS khusus untuk rute /api/*
    CORS(
        app,
        resources={r"/api/*": {"origins": app.config["ALLOWED_ORIGINS"]}},
        methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        allow_headers=["Content-Type", "Authorization"],
        supports_credentials=False
    )

    # 3. HTTP Security Response Headers (OWASP Hardening)
    @app.after_request
    def apply_security_headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Cache-Control"] = "no-store"
        return response

    # 4. Handler Khusus HTTP 429 (Rate Limit Exceeded)
    @app.errorhandler(429)
    def ratelimit_handler(error):
        return jsonify({
            "status": "fail",
            "code": 429,
            "message": f"Terlalu banyak permintaan. Silakan coba lagi nanti ({error.description})."
        }), 429

    @app.errorhandler(JWTExtendedException)
    @app.errorhandler(PyJWTError)
    def handle_jwt_error(e):
        return jsonify({
            "status": "fail",
            "code": 401,
            "message": f"Autentikasi gagal: {e!s}"
        }), 401

    # Registrasi seluruh Blueprint proyek Anda
    app.register_blueprint(lahan_bp)
    app.register_blueprint(petani_bp)
    app.register_blueprint(tanaman_bp)
    app.register_blueprint(val_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(doc_bp)  # [UPDATE Pertemuan 13] Blueprint Dokumentasi Swagger

    register_error_handlers(app)

    with app.app_context():
        db.create_all()

    return app
