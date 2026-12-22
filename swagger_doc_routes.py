from datetime import datetime
from flask import Blueprint, jsonify, request
from flask_jwt_extended import create_access_token, jwt_required
from flasgger import swag_from

from app.models.pertanian_models import Lahan, Petani, Tanaman, db
from app.models.user_models import AuditLog, User
from app.routes.auth_jwt_routes import role_required

doc_bp = Blueprint('swagger_doc', __name__, url_prefix='/api/v1/docs')

# ==============================================================================
# 1. MODUL AUTENTIKASI (REGISTER & LOGIN JWT)
# ==============================================================================
@doc_bp.route('/auth/register', methods=['POST'])
@swag_from({
    'tags': ['1. Authentication (Register & Login JWT)'],
    'summary': 'Registrasi akun pengguna baru (Admin atau User/Petani)',
    'requestBody': {
        'required': True,
        'content': {
            'application/json': {
                'schema': {
                    'type': 'object',
                    'required': ['username', 'email', 'password'],
                    'properties': {
                        'username': {'type': 'string', 'example': 'petani_baru'},
                        'email': {'type': 'string', 'example': 'petani.baru@gmail.com'},
                        'password': {'type': 'string', 'example': 'Petani123!'},
                        'role': {'type': 'string', 'example': 'user'}
                    }
                }
            }
        }
    },
    'responses': {
        201: {'description': 'Registrasi akun berhasil'},
        400: {'description': 'Payload JSON tidak valid'},
        409: {'description': 'Username atau email sudah terdaftar'}
    }
})
def docs_register():
    data = request.get_json(silent=True) or {}
    username = data.get('username', '').strip()
    email = data.get('email', '').strip()
    password = data.get('password', '')
    role = data.get('role', 'user')

    if not username or not email or len(password) < 8:
        return jsonify({"status": "fail", "message": "Username, email, dan password (min 8 karakter) wajib diisi"}), 400

    if User.query.filter((User.username == username) | (User.email == email)).first():
        return jsonify({"status": "fail", "message": "Username atau email sudah terdaftar"}), 409

    new_user = User(username=username, email=email, role=role if role in ('admin', 'user') else 'user')
    new_user.set_password(password)
    db.session.add(new_user)
    db.session.commit()

    return jsonify({"status": "success", "message": "Registrasi akun berhasil", "data": new_user.to_dict()}), 201


@doc_bp.route('/auth/login', methods=['POST'])
@swag_from({
    'tags': ['1. Authentication (Register & Login JWT)'],
    'summary': 'Login akun dan dapatkan Bearer JWT Token',
    'description': 'Salin nilai access_token dari respons, lalu tempelkan ke tombol Authorize di kanan atas.',
    'requestBody': {
        'required': True,
        'content': {
            'application/json': {
                'schema': {
                    'type': 'object',
                    'required': ['username', 'password'],
                    'properties': {
                        'username': {'type': 'string', 'example': 'admin_tani'},
                        'password': {'type': 'string', 'example': 'Admin123!'}
                    }
                }
            }
        }
    },
    'responses': {
        200: {'description': 'Login berhasil, token JWT diterbitkan'},
        401: {'description': 'Username atau password salah'}
    }
})
def docs_login():
    data = request.get_json(silent=True) or {}
    username = data.get('username', '')
    password = data.get('password', '')
    user = User.query.filter_by(username=username).first()
    if not user or not user.check_password(password):
        return jsonify({"status": "fail", "message": "Kredensial username atau password salah"}), 401

    token = create_access_token(
        identity=str(user.id),
        additional_claims={"username": user.username, "role": user.role}
    )
    return jsonify({
        "status": "success",
        "message": "Login berhasil",
        "access_token": token,
        "token_type": "Bearer",
        "user": user.to_dict()
    }), 200


# ==============================================================================
# 2. MODUL UTAMA MYSQL: KATALOG TANAMAN (CRUD + PAGINATION + SEARCH)
# ==============================================================================
@doc_bp.route('/tanaman', methods=['GET'])
@swag_from({
    'tags': ['2. Modul Utama MySQL: Katalog Tanaman (CRUD + Pagination)'],
    'summary': 'Mengambil daftar tanaman dengan dukungan Pagination & Search',
    'parameters': [
        {'name': 'page', 'in': 'query', 'required': False, 'schema': {'type': 'integer', 'default': 1}, 'description': 'Nomor halaman'},
        {'name': 'per_page', 'in': 'query', 'required': False, 'schema': {'type': 'integer', 'default': 5}, 'description': 'Jumlah item per halaman'},
        {'name': 'search', 'in': 'query', 'required': False, 'schema': {'type': 'string'}, 'description': 'Kata kunci nama tanaman (contoh: Tebu, Kopi)'}
    ],
    'responses': {
        200: {'description': 'Daftar tanaman berpaginasi berhasil diambil'}
    }
})
def docs_get_tanaman():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 5, type=int)
    search = request.args.get('search', '').strip()

    query = Tanaman.query
    if search:
        query = query.filter(Tanaman.nama_tanaman.ilike(f'%{search}%'))

    paginated = query.paginate(page=page, per_page=per_page, error_out=False)
    return jsonify({
        "status": "success",
        "pagination": {
            "current_page": paginated.page,
            "per_page": paginated.per_page,
            "total_items": paginated.total,
            "total_pages": paginated.pages
        },
        "data": [t.to_dict() for t in paginated.items]
    }), 200


@doc_bp.route('/tanaman', methods=['POST'])
@jwt_required()
@role_required('admin')
@swag_from('../docs/tanaman_create.yml')
def docs_create_tanaman():
    data = request.get_json(silent=True) or {}
    if not data.get('lahan_id') or not data.get('nama_tanaman'):
        return jsonify({"status": "fail", "message": "Field lahan_id dan nama_tanaman wajib diisi"}), 400

    lahan = db.session.get(Lahan, data['lahan_id'])
    if not lahan:
        return jsonify({"status": "fail", "message": f"Lahan ID {data['lahan_id']} tidak ditemukan"}), 404

    tgl = datetime.strptime(data.get('tanggal_tanam', '2026-12-22'), '%Y-%m-%d').date()
    tanaman = Tanaman(
        lahan_id=data['lahan_id'],
        nama_tanaman=data['nama_tanaman'],
        varietas=data.get('varietas', 'Unggul'),
        tanggal_tanam=tgl,
        status_tumbuh=data.get('status_tumbuh', 'Masa Tanam')
    )
    db.session.add(tanaman)
    db.session.commit()
    return jsonify({"status": "success", "message": "Data tanaman berhasil ditambahkan", "data": tanaman.to_dict()}), 201


@doc_bp.route('/tanaman/<int:tanaman_id>', methods=['PUT'])
@jwt_required()
@role_required('admin')
@swag_from({
    'tags': ['2. Modul Utama MySQL: Katalog Tanaman (CRUD + Pagination)'],
    'summary': 'Memperbarui data/status tumbuh tanaman berdasarkan ID (Khusus Admin)',
    'security': [{'BearerAuth': []}],
    'parameters': [
        {'name': 'tanaman_id', 'in': 'path', 'required': True, 'schema': {'type': 'integer'}, 'description': 'ID numerik tanaman'}
    ],
    'requestBody': {
        'required': True,
        'content': {
            'application/json': {
                'schema': {
                    'type': 'object',
                    'properties': {
                        'nama_tanaman': {'type': 'string', 'example': 'Tebu Super'},
                        'varietas': {'type': 'string', 'example': 'BL Unggul'},
                        'status_tumbuh': {'type': 'string', 'example': 'Siap Panen'}
                    }
                }
            }
        }
    },
    'responses': {
        200: {'description': 'Data tanaman berhasil diperbarui'},
        401: {'description': 'Token JWT diperlukan'},
        403: {'description': 'Akses ditolak (bukan admin)'},
        404: {'description': 'Tanaman tidak ditemukan'}
    }
})
def docs_update_tanaman(tanaman_id):
    tanaman = db.session.get(Tanaman, tanaman_id)
    if not tanaman:
        return jsonify({"status": "fail", "message": "Tanaman tidak ditemukan"}), 404

    data = request.get_json(silent=True) or {}
    if 'nama_tanaman' in data:
        tanaman.nama_tanaman = data['nama_tanaman']
    if 'varietas' in data:
        tanaman.varietas = data['varietas']
    if 'status_tumbuh' in data:
        tanaman.status_tumbuh = data['status_tumbuh']

    db.session.commit()
    return jsonify({"status": "success", "message": f"Data tanaman ID {tanaman_id} berhasil diperbarui", "data": tanaman.to_dict()}), 200


@doc_bp.route('/tanaman/<int:tanaman_id>', methods=['DELETE'])
@jwt_required()
@role_required('admin')
@swag_from({
    'tags': ['2. Modul Utama MySQL: Katalog Tanaman (CRUD + Pagination)'],
    'summary': 'Menghapus data tanaman berdasarkan ID (Khusus Admin)',
    'security': [{'BearerAuth': []}],
    'parameters': [
        {'name': 'tanaman_id', 'in': 'path', 'required': True, 'schema': {'type': 'integer'}, 'description': 'ID numerik tanaman yang akan dihapus'}
    ],
    'responses': {
        200: {'description': 'Data tanaman berhasil dihapus'},
        401: {'description': 'Token JWT diperlukan'},
        403: {'description': 'Akses ditolak (bukan admin)'},
        404: {'description': 'Tanaman tidak ditemukan'}
    }
})
def docs_delete_tanaman(tanaman_id):
    tanaman = db.session.get(Tanaman, tanaman_id)
    if not tanaman:
        return jsonify({"status": "fail", "message": "Tanaman tidak ditemukan"}), 404

    db.session.delete(tanaman)
    db.session.commit()
    return jsonify({"status": "success", "message": f"Tanaman ID {tanaman_id} berhasil dihapus"}), 200


# ==============================================================================
# 3. MODUL DATA INDUK PETANI & LAHAN
# ==============================================================================
@doc_bp.route('/petani', methods=['GET'])
@swag_from({
    'tags': ['3. Data Induk Petani & Lahan'],
    'summary': 'Mengambil daftar seluruh petani terdaftar',
    'responses': {200: {'description': 'Daftar petani berhasil diambil'}}
})
def docs_get_petani():
    items = Petani.query.all()
    return jsonify({"status": "success", "total": len(items), "data": [p.to_dict() for p in items]}), 200


@doc_bp.route('/lahan', methods=['GET'])
@swag_from({
    'tags': ['3. Data Induk Petani & Lahan'],
    'summary': 'Mengambil daftar seluruh lahan pertanian',
    'responses': {200: {'description': 'Daftar lahan berhasil diambil'}}
})
def docs_get_lahan():
    items = Lahan.query.all()
    return jsonify({"status": "success", "total": len(items), "data": [l.to_dict() for l in items]}), 200


# ==============================================================================
# 4. MODUL LOG AKTIVITAS AUTENTIKASI (AUDIT LOGS)
# ==============================================================================
@doc_bp.route('/logs', methods=['GET'])
@jwt_required()
@role_required('admin')
@swag_from({
    'tags': ['4. Modul Log Aktivitas (Audit Logs)'],
    'summary': 'Melihat riwayat log aktivitas login (Khusus Admin)',
    'security': [{'BearerAuth': []}],
    'responses': {
        200: {'description': 'Daftar log aktivitas berhasil diambil'},
        401: {'description': 'Token JWT diperlukan'},
        403: {'description': 'Akses ditolak (bukan admin)'}
    }
})
def docs_get_audit_logs():
    logs = AuditLog.query.order_by(AuditLog.id.desc()).limit(20).all()
    data_logs = []
    for log in logs:
        if hasattr(log, 'to_dict'):
            data_logs.append(log.to_dict())
        elif hasattr(log, 'to_mongo'):
            item = log.to_mongo().to_dict()
            if '_id' in item:
                item['_id'] = str(item['_id'])
            data_logs.append(item)
        else:
            item = {k: str(v) for k, v in vars(log).items() if not k.startswith('_')}
            data_logs.append(item)

    return jsonify({"status": "success", "total": len(data_logs), "data": data_logs}), 200
