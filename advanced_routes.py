from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from sqlalchemy.exc import SQLAlchemyError

from app.models.pertanian_models import (  # Sesuaikan nama class model Anda
    Lahan,
    Tanaman,
    db,
)
from app.routes.auth_jwt_routes import role_required

advanced_bp = Blueprint('advanced', __name__, url_prefix='/api/v1/advanced')


# Endpoint GET: Diizinkan untuk role 'user' dan 'admin'
@advanced_bp.route('/tanaman', methods=['GET'])
@jwt_required()
@role_required('user', 'admin')
def get_paginated_tanaman():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 5, type=int)

    pagination = Tanaman.query.paginate(page=page, per_page=per_page, error_out=False)
    items = [t.to_dict() for t in pagination.items]

    return jsonify({
        "status": "success",
        "data": items,
        "meta": {
            "page": pagination.page,
            "per_page": pagination.per_page,
            "total_items": pagination.total,
            "total_pages": pagination.pages
        }
    }), 200


# Endpoint POST Transaksi: Dikunci khusus untuk role 'admin'
@advanced_bp.route('/transaction-demo', methods=['POST'])
@jwt_required()
@role_required('admin')
def create_lahan_with_tanaman_transaction():
    data = request.get_json(silent=True) or {}
    try:
        # Contoh transaksi menyimpan Lahan sekaligus Tanaman dalam 1 commit atomik
        lahan_baru = Lahan(
            nama_lahan=data['nama_lahan'],
            luas=data['luas'],
            lokasi=data['lokasi']
        )
        db.session.add(lahan_baru)
        db.session.flush()  # Mendapatkan ID lahan sebelum commit

        tanaman_baru = Tanaman(
            nama_tanaman=data['nama_tanaman'],
            jenis=data['jenis'],
            lahan_id=lahan_baru.id
        )
        db.session.add(tanaman_baru)
        db.session.commit()

        return jsonify({
            "status": "success",
            "message": "Transaksi lahan & tanaman berhasil disimpan",
            "data": {
                "lahan": lahan_baru.to_dict(),
                "tanaman": tanaman_baru.to_dict()
            }
        }), 201
    except (SQLAlchemyError, KeyError) as e:
        db.session.rollback()
        return jsonify({"status": "fail", "message": f"Transaksi dibatalkan: {e!s}"}), 400
