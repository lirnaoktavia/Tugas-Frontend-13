import logging
import traceback

from flask import request
from marshmallow import ValidationError
from werkzeug.exceptions import HTTPException

from app.utils.response_helper import error_response, fail_response

logger = logging.getLogger("backend_error_logger")


def register_error_handlers(app):
    @app.errorhandler(ValidationError)
    def validation_error_handler(error):
        return fail_response(errors=error.messages, code=422)

    @app.errorhandler(400)
    def bad_request_handler(error):
        msg = getattr(error, "description", "Permintaan tidak valid atau format JSON rusak")
        return fail_response(errors={"request": msg}, code=400)

    @app.errorhandler(404)
    def not_found_handler(error):
        return error_response(
            message=f"Endpoint URI '{request.path}' tidak ditemukan pada server",
            code=404
        )

    @app.errorhandler(405)
    def method_not_allowed_handler(error):
        return error_response(
            message=f"Metode HTTP '{request.method}' tidak diizinkan untuk endpoint '{request.path}'",
            code=405
        )

    @app.errorhandler(Exception)
    def unhandled_exception_handler(error):
        # Jika error adalah HTTPException lain (misal 401/403), pertahankan kode statusnya
        if isinstance(error, HTTPException):
            return error_response(message=error.description, code=error.code)

        # Cetak stack trace lengkap ke terminal & file log
        traceback.print_exc()
        logger.exception(f"Unhandled Server Error pada {request.method} {request.path}: {error!s}")

        # Kembalikan detail error agar mudah diperbaiki
        return error_response(
            message=f"Server Error: {error!s}",
            code=500
        )
