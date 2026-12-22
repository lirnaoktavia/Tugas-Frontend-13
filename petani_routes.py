from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from werkzeug.exceptions import BadRequest

from app.repositories.petani_repo import PetaniRepository
from app.routes.auth_jwt_routes import role_required
from app.schemas.petani_schema import PetaniSchema
from app.services.petani_service import PetaniService
from app.utils.response_helper import error_response, fail_response, success_response

petani_bp = Blueprint('petani', __name__, url_prefix='/api/v1/petani')
service = PetaniService(PetaniRepository())


# --- OPERASI BACA (GET): Diizinkan untuk role 'user' dan 'admin' ---
@petani_bp.route('', methods=['GET'])
@jwt_required()
def get_all_petani():
    search = request.args.get('search', '', type=str)
    data = service.list_petani(search)
    return success_response(data=data)


@petani_bp.route('/<int:petani_id>', methods=['GET'])
@jwt_required()
def get_petani_by_id(petani_id):
    data, err, code = service.detail_petani(petani_id)
    if code == 404:
        return fail_response({"id": err}, 404)
    return success_response(data=data)


# --- OPERASI MUTASI (POST, PUT, DELETE): Hanya diizinkan untuk role 'admin' ---
@petani_bp.route('', methods=['POST'])
@jwt_required()
@role_required('admin')
def create_petani():
    if not request.is_json:
        return fail_response({"content_type": "Header harus application/json"}, 400)
    raw_data = request.get_json()
    if not isinstance(raw_data, dict):
        raise BadRequest("Permintaan tidak valid atau format JSON rusak")

    validated_data = PetaniSchema().load(raw_data)

    data, msg_or_err, code = service.tambah_petani(validated_data)
    if code in (400, 404):
        return fail_response(msg_or_err, code)
    if code == 500:
        return error_response(msg_or_err, 500)
    return success_response(data=data, message=msg_or_err, code=201)


@petani_bp.route('/<int:petani_id>', methods=['PUT'])
@jwt_required()
@role_required('admin')
def update_petani(petani_id):
    if not request.is_json:
        return fail_response({"content_type": "Header harus application/json"}, 400)
    raw_data = request.get_json()
    if not isinstance(raw_data, dict):
        raise BadRequest("Permintaan tidak valid atau format JSON rusak")

    validated_data = PetaniSchema().load(raw_data)

    data, msg_or_err, code = service.ubah_petani(petani_id, validated_data)
    if code == 404:
        return fail_response({"id": msg_or_err}, 404)
    if code == 500:
        return error_response(msg_or_err, 500)
    return success_response(data=data, message=msg_or_err, code=200)


@petani_bp.route('/<int:petani_id>', methods=['DELETE'])
@jwt_required()
@role_required('admin')
def delete_petani(petani_id):
    msg, code = service.hapus_petani(petani_id)
    if code == 404:
        return fail_response({"id": msg}, 404)
    if code == 500:
        return error_response(msg, 500)
    return success_response(message=msg, code=200)
