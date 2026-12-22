from flask import Blueprint, jsonify, request
from marshmallow import Schema, ValidationError, fields, validate, validates

val_bp = Blueprint("val_bp", __name__, url_prefix="/api/v1/auth-val")


class RegisterSchema(Schema):
    username = fields.Str(required=True, validate=validate.Length(min=4, max=20))
    email = fields.Email(required=True)
    password = fields.Str(required=True, validate=validate.Length(min=8), load_only=True)
    nama_lengkap = fields.Str(required=True, validate=validate.Length(min=3))
    no_telepon = fields.Str(required=True, validate=validate.Regexp(r"^\d+$"))

    @validates("username")
    def validate_username(self, value, **kwargs):
        if value.lower() == "admin":
            raise ValidationError("Username 'admin' tidak diperbolehkan (reserved name).")


register_schema = RegisterSchema()


@val_bp.route("/register", methods=["POST"])
def register():
    json_data = request.get_json()
    if json_data is None:
        return jsonify({
            "status": "fail",
            "code": 400,
            "error": "Bad Request",
            "message": "Payload JSON tidak boleh kosong."
        }), 400

    try:
        data = register_schema.load(json_data)
    except ValidationError as err:
        return jsonify({
            "status": "fail",
            "code": 422,
            "error": "Unprocessable Entity",
            "message": "Validasi data gagal.",
            "errors": err.messages
        }), 422

    return jsonify({
        "status": "success",
        "code": 201,
        "message": "Registrasi pengguna berhasil.",
        "data": {
            "username": data["username"],
            "email": data["email"],
            "nama_lengkap": data["nama_lengkap"],
            "no_telepon": data["no_telepon"],
            "role": "user"
        }
    }), 201


@val_bp.route("/trigger-500-demo", methods=["GET"])
def trigger_500_demo():
    # Sengaja memicu ZeroDivisionError untuk pengujian SS-07 & SS-08
    hasil = 100 / 0
    return jsonify({"hasil": hasil})
