import os
from datetime import timedelta

from dotenv import load_dotenv

load_dotenv()


class Config:
    SECRET_KEY = os.getenv('SECRET_KEY')
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY')
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=2)

    if not SECRET_KEY or not JWT_SECRET_KEY:
        raise RuntimeError("FATAL SECURITY ERROR: SECRET_KEY dan JWT_SECRET_KEY wajib diatur di berkas .env!")

    # Konfigurasi RDBMS MySQL
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL')
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Konfigurasi NoSQL MongoDB
    MONGO_URI = os.getenv('MONGO_URI')
    MONGO_DB_NAME = os.getenv('MONGO_DB_NAME', 'db_backend_logs')

    # Parsing aman daftar origin CORS
    raw_origins = os.getenv('ALLOWED_ORIGINS', '')
    ALLOWED_ORIGINS = [origin.strip() for origin in raw_origins.split(',') if origin.strip()]

    # [UPDATE Pertemuan 13] Konfigurasi Flasgger Swagger UI dengan Standar OpenAPI 3.0.2
    SWAGGER = {
        "title": "REST API Manajemen Data Lahan & Tanaman Pertanian",
        "uiversion": 3,
        "openapi": "3.0.2",
        "specs_route": "/apidocs/",
        "info": {
            "title": "REST API Manajemen Data Lahan & Tanaman Pertanian",
            "version": "1.0.0",
            "description": "Dokumentasi interaktif OpenAPI 3.0 untuk integrasi MySQL (Petani, Lahan, Tanaman), Autentikasi JWT & RBAC, serta Audit Logs."
        },
        "components": {
            "securitySchemes": {
                "BearerAuth": {
                    "type": "http",
                    "scheme": "bearer",
                    "bearerFormat": "JWT",
                    "description": "Masukkan token JWT dari endpoint /api/v1/docs/auth/login (cukup tempel token tanpa kata 'Bearer')."
                }
            }
        }
    }
