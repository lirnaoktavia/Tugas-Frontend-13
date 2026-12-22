from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from werkzeug.exceptions import BadRequest

from app.repositories.tanaman_repo import TanamanRepository
from app.routes.auth_jwt_routes import role_required
from app.schemas.tanaman_schema import TanamanSchema
from app.services.tanaman_service import TanamanService
from app.utils.response_helper import error_response, fail_response, success_response

tanaman_bp = Blueprint('tanaman', __name__, url_prefix='/api/v1/tanaman')
service = TanamanService(TanamanRepository())


# --- OPERASI BACA (GET): Publik & Terautentikasi ---
@tanaman_bp.route('', methods=['GET'])
def get_all_tanaman():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 5, type=int)
    search = request.args.get('search', '', type=str)
    lahan_id = request.args.get('lahan_id', None, type=int)
    data, meta = service.list_tanaman(page, per_page, search, lahan_id)
    return success_response(data=data, pagination=meta)


@tanaman_bp.route('/<int:tanaman_id>', methods=['GET'])
@jwt_required()
@role_required('user', 'admin')
def get_tanaman_by_id(tanaman_id):
    data, err, code = service.detail_tanaman(tanaman_id)
    if code == 404:
        return fail_response({"id": err}, 404)
    return success_response(data=data)


# --- OPERASI TAMBAH (POST): Diizinkan untuk role 'user' dan 'admin' ---
@tanaman_bp.route('', methods=['POST'])
@jwt_required()
@role_required('user', 'admin')
def create_tanaman():
    if not request.is_json:
        return fail_response({"content_type": "Header harus application/json"}, 400)
    raw_data = request.get_json()
    if not isinstance(raw_data, dict):
        raise BadRequest("Permintaan tidak valid atau format JSON rusak")

    validated_data = TanamanSchema().load(raw_data)

    data, msg_or_err, code = service.tambah_tanaman(validated_data)
    if code in (400, 404):
        return fail_response(msg_or_err, code)
    if code == 500:
        return error_response(msg_or_err, 500)
    return success_response(data=data, message=msg_or_err, code=201)


# --- OPERASI UBAH & HAPUS (PUT, DELETE): Khusus role 'admin' ---
@tanaman_bp.route('/<int:tanaman_id>', methods=['PUT'])
@jwt_required()
@role_required('admin')
def update_tanaman(tanaman_id):
    if not request.is_json:
        return fail_response({"content_type": "Header harus application/json"}, 400)
    raw_data = request.get_json()
    if not isinstance(raw_data, dict):
        raise BadRequest("Permintaan tidak valid atau format JSON rusak")

    validated_data = TanamanSchema().load(raw_data)

    data, msg_or_err, code = service.ubah_tanaman(tanaman_id, validated_data)
    if code == 404:
        return fail_response({"id": msg_or_err}, 404)
    if code == 500:
        return error_response(msg_or_err, 500)
    return success_response(data=data, message=msg_or_err, code=200)


@tanaman_bp.route('/<int:tanaman_id>', methods=['DELETE'])
@jwt_required()
@role_required('admin')
def delete_tanaman(tanaman_id):
    msg, code = service.hapus_tanaman(tanaman_id)
    if code == 404:
        return fail_response({"id": msg}, 404)
    if code == 500:
        return error_response(msg, 500)
    return success_response(message=msg, code=200)
