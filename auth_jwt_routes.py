from functools import wraps

from flask import Blueprint, jsonify, request
from flask_jwt_extended import (
    create_access_token,
    get_jwt,
    get_jwt_identity,
    jwt_required,
)
from marshmallow import ValidationError
from sqlalchemy.exc import SQLAlchemyError

from app.extensions import limiter
from app.models.user_models import AuditLog, User, db
from app.schemas.user_schema import UserLoginSchema, UserRegisterSchema

auth_bp = Blueprint('auth_jwt', __name__, url_prefix='/api/v1/auth')

register_schema = UserRegisterSchema()
login_schema = UserLoginSchema()


def log_auth_activity(username, status, message):
    """Mencatat aktivitas login berhasil/gagal ke tabel audit_logs MySQL."""
    try:
        new_log = AuditLog(
            event="LOGIN_ATTEMPT",
            username=username,
            status=status,
            message=message,
            ip_address=request.remote_addr
        )
        db.session.add(new_log)
        db.session.commit()
    except SQLAlchemyError as e:
        db.session.rollback()
        print(f"[WARNING] Gagal menulis audit log ke MySQL: {e}")


# Custom Decorator Multi-Role
def role_required(*allowed_roles):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            claims = get_jwt()
            user_role = claims.get("role")
            if user_role not in allowed_roles:
                return jsonify({
                    "status": "fail",
                    "code": 403,
                    "message": f"Akses ditolak: Memerlukan hak akses {list(allowed_roles)}"
                }), 403
            return fn(*args, **kwargs)
        return wrapper
    return decorator


# 1. REGISTER: Pendaftaran Akun Baru ke MySQL dengan Rate Limiter
@auth_bp.route('/register', methods=['POST'])
@limiter.limit("5 per minute")
def register():
    raw_data = request.get_json(silent=True)
    if not raw_data:
        return jsonify({"status": "fail", "message": "Request body harus berformat JSON"}), 400

    try:
        valid_data = register_schema.load(raw_data)
    except ValidationError as err:
        return jsonify({"status": "fail", "message": "Validasi gagal", "errors": err.messages}), 422

    if User.query.filter(
        (User.username == valid_data['username']) | (User.email == valid_data['email'])
    ).first():
        return jsonify({"status": "fail", "message": "Username atau email sudah terdaftar"}), 409

    try:
        new_user = User(
            username=valid_data['username'],
            email=valid_data['email'],
            role=valid_data.get('role', 'user')
        )
        new_user.set_password(valid_data['password'])
        db.session.add(new_user)
        db.session.commit()

        return jsonify({
            "status": "success",
            "message": "Registrasi akun berhasil",
            "data": new_user.to_dict()
        }), 201
    except SQLAlchemyError as e:
        db.session.rollback()
        return jsonify({"status": "error", "message": f"Gagal menyimpan akun: {e!s}"}), 500


# 2. LOGIN: Verifikasi Kredensial, Rate Limiter, & Penerbitan JWT Bearer Token
@auth_bp.route('/login', methods=['POST'])
@limiter.limit("5 per minute")
def login():
    raw_data = request.get_json(silent=True)
    if not raw_data:
        return jsonify({"status": "fail", "message": "Request body harus berformat JSON"}), 400

    try:
        valid_data = login_schema.load(raw_data)
    except ValidationError as err:
        return jsonify({"status": "fail", "message": "Validasi login gagal", "errors": err.messages}), 422

    user = User.query.filter_by(username=valid_data['username']).first()

    if not user or not user.check_password(valid_data['password']):
        log_auth_activity(valid_data['username'], "FAILED", "Kredensial username atau password salah")
        return jsonify({"status": "fail", "message": "Kredensial username atau password salah"}), 401

    additional_claims = {"username": user.username, "role": user.role}
    access_token = create_access_token(
        identity=str(user.id),
        additional_claims=additional_claims
    )

    log_auth_activity(user.username, "SUCCESS", f"Login berhasil dengan role '{user.role}'")

    return jsonify({
        "status": "success",
        "message": "Login berhasil",
        "access_token": access_token,
        "token_type": "Bearer",
        "user": user.to_dict()
    }), 200


# 3. PROFILE: Endpoint Terproteksi untuk Semua Pengguna Terautentikasi (User & Admin)
@auth_bp.route('/profile', methods=['GET'])
@jwt_required()
def user_profile():
    user_id = get_jwt_identity()
    claims = get_jwt()
    return jsonify({
        "status": "success",
        "data": {
            "user_id": user_id,
            "username": claims.get("username"),
            "role": claims.get("role")
        }
    }), 200


# 4. ADMIN PANEL: Endpoint Terproteksi Khusus Role 'admin'
@auth_bp.route('/admin-only', methods=['GET', 'POST'])
@jwt_required()
@role_required('admin')
def admin_dashboard():
    return jsonify({
        "status": "success",
        "message": "Selamat datang di Panel Kontrol Administrator",
        "method_used": request.method
    }), 200


# 5. Lihat Semua Daftar Akun User
@auth_bp.route('/users', methods=['GET'])
@jwt_required()
@role_required('admin')
def get_all_users():
    users = User.query.all()
    return jsonify({
        "status": "success",
        "total": len(users),
        "data": [u.to_dict() for u in users]
    }), 200


# 6. Ubah Role, Email, atau Password User
@auth_bp.route('/users/<int:user_id>', methods=['PUT'])
@jwt_required()
@role_required('admin')
def update_user_by_admin(user_id):
    user = db.session.get(User, user_id)
    if not user:
        return jsonify({"status": "fail", "message": "User tidak ditemukan"}), 404

    data = request.get_json(silent=True) or {}
    if 'role' in data:
        if data['role'] not in ('user', 'admin'):
            return jsonify({"status": "fail", "message": "Role hanya boleh 'user' atau 'admin'"}), 422
        user.role = data['role']
    if 'email' in data:
        user.email = data['email']
    if 'password' in data and len(data['password']) >= 8:
        user.set_password(data['password'])

    try:
        db.session.commit()
        return jsonify({
            "status": "success",
            "message": "Data user berhasil diperbarui oleh Administrator",
            "data": user.to_dict()
        }), 200
    except SQLAlchemyError as e:
        db.session.rollback()
        return jsonify({"status": "error", "message": f"Gagal memperbarui user: {e!s}"}), 500


# 7. Hapus Akun User
@auth_bp.route('/users/<int:user_id>', methods=['DELETE'])
@jwt_required()
@role_required('admin')
def delete_user_by_admin(user_id):
    user = db.session.get(User, user_id)
    if not user:
        return jsonify({"status": "fail", "message": "User tidak ditemukan"}), 404

    if str(user.id) == get_jwt_identity():
        return jsonify({"status": "fail", "message": "Administrator tidak dapat menghapus akunnya sendiri"}), 400

    try:
        db.session.delete(user)
        db.session.commit()
        return jsonify({
            "status": "success",
            "message": f"Akun '{user.username}' berhasil dihapus"
        }), 200
    except SQLAlchemyError as e:
        db.session.rollback()
        return jsonify({"status": "error", "message": f"Gagal menghapus user: {e!s}"}), 500
