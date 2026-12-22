from marshmallow import EXCLUDE, Schema, ValidationError, fields, validate, validates


class PetaniSchema(Schema):
    class Meta:
        unknown = EXCLUDE

    nama_petani = fields.Str(
        required=True,
        validate=[
            validate.Length(min=3, max=100, error="Nama petani harus antara 3 hingga 100 karakter."),
            validate.Regexp(r'^[a-zA-Z\s\.]+$', error="Nama petani hanya boleh berisi huruf, spasi, dan titik.")
        ],
        error_messages={"required": "Field nama_petani wajib diisi."}
    )
    no_hp = fields.Str(
        required=True,
        validate=validate.Regexp(
            r'^(08|\+62)[0-9]{8,13}$',
            error="Format nomor HP tidak valid (harus diawali 08 atau +62, panjang 10-15 digit)."
        ),
        error_messages={"required": "Field no_hp wajib diisi."}
    )
    alamat = fields.Str(
        required=True,
        validate=validate.Length(min=5, max=200, error="Alamat harus antara 5 hingga 200 karakter."),
        error_messages={"required": "Field alamat wajib diisi."}
    )

    @validates("nama_petani")
    def validate_nama_petani(self, value, **kwargs):
        if value.strip().lower() in {"admin", "system", "unknown", "test"}:
            raise ValidationError(f"Nama '{value}' tidak diperbolehkan sebagai nama petani.")
