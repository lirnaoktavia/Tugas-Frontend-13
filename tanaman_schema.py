from datetime import datetime

from marshmallow import EXCLUDE, Schema, ValidationError, fields, validate, validates


class TanamanSchema(Schema):
    class Meta:
        unknown = EXCLUDE

    nama_tanaman = fields.Str(
        required=True,
        validate=validate.Length(min=2, max=100, error="Nama tanaman harus antara 2 hingga 100 karakter."),
        error_messages={"required": "Field nama_tanaman wajib diisi."}
    )
    varietas = fields.Str(
        required=True,
        validate=validate.Length(min=2, max=100, error="Varietas harus antara 2 hingga 100 karakter."),
        error_messages={"required": "Field varietas wajib diisi."}
    )
    tanggal_tanam = fields.Str(
        required=True,
        error_messages={"required": "Field tanggal_tanam wajib diisi."}
    )
    status_tumbuh = fields.Str(
        load_default="Masa Tanam",
        validate=validate.OneOf(
            ["Masa Tanam", "Perawatan", "Siap Panen", "Panen", "Gagal Panen"],
            error="Status tumbuh harus salah satu dari: Masa Tanam, Perawatan, Siap Panen, Panen, atau Gagal Panen."
        )
    )
    lahan_id = fields.Int(
        required=True,
        validate=validate.Range(min=1, error="lahan_id harus berupa bilangan bulat positif."),
        error_messages={
            "required": "Field lahan_id wajib diisi.",
            "invalid": "Field lahan_id harus berupa angka."
        }
    )

    @validates("tanggal_tanam")
    def validate_tanggal_tanam(self, value, **kwargs):
        try:
            datetime.strptime(value, "%Y-%m-%d")
        except ValueError:
            raise ValidationError("Format tanggal_tanam tidak valid. Gunakan format YYYY-MM-DD (contoh: 2026-11-25).")
