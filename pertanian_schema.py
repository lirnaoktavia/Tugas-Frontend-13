from datetime import datetime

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


class LahanSchema(Schema):
    class Meta:
        unknown = EXCLUDE

    nama_lahan = fields.Str(
        required=True,
        validate=validate.Length(min=3, max=100, error="Nama lahan harus antara 3 hingga 100 karakter."),
        error_messages={"required": "Field nama_lahan wajib diisi."}
    )
    lokasi = fields.Str(
        required=True,
        validate=validate.Length(min=3, max=150, error="Lokasi lahan harus antara 3 hingga 150 karakter."),
        error_messages={"required": "Field lokasi wajib diisi."}
    )
    luas_hektar = fields.Float(
        required=True,
        validate=validate.Range(min=0.01, max=10000, error="Luas lahan harus lebih dari 0 dan maksimal 10.000 hektar."),
        error_messages={
            "required": "Field luas_hektar wajib diisi.",
            "invalid": "Field luas_hektar harus berupa angka."
        }
    )
    petani_id = fields.Int(
        required=True,
        validate=validate.Range(min=1, error="petani_id harus berupa bilangan bulat positif."),
        error_messages={
            "required": "Field petani_id wajib diisi.",
            "invalid": "Field petani_id harus berupa angka."
        }
    )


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


class TransaksiLahanLengkapSchema(Schema):
    class Meta:
        unknown = EXCLUDE

    # Data Petani
    nama_petani = fields.Str(
        required=True,
        validate=[
            validate.Length(min=3, max=100, error="Nama petani harus antara 3 hingga 100 karakter."),
            validate.Regexp(r'^[a-zA-Z\s\.]+$', error="Nama petani hanya boleh berisi huruf, spasi, dan titik.")
        ],
        error_messages={"required": "Field nama_petani wajib diisi."}
    )
    no_hp = fields.Str(
        load_default="080000000000",
        validate=validate.Regexp(
            r'^(08|\+62)[0-9]{8,13}$',
            error="Format nomor HP tidak valid (harus diawali 08 atau +62, panjang 10-15 digit)."
        )
    )
    alamat = fields.Str(
        load_default="Banyuwangi",
        validate=validate.Length(min=5, max=200, error="Alamat harus antara 5 hingga 200 karakter.")
    )

    # Data Lahan
    nama_lahan = fields.Str(
        required=True,
        validate=validate.Length(min=3, max=100, error="Nama lahan harus antara 3 hingga 100 karakter."),
        error_messages={"required": "Field nama_lahan wajib diisi."}
    )
    lokasi = fields.Str(
        required=True,
        validate=validate.Length(min=3, max=150, error="Lokasi lahan harus antara 3 hingga 150 karakter."),
        error_messages={"required": "Field lokasi wajib diisi."}
    )
    luas_hektar = fields.Float(
        required=True,
        validate=validate.Range(min=0.01, max=10000, error="Luas lahan harus lebih dari 0 dan maksimal 10.000 hektar."),
        error_messages={
            "required": "Field luas_hektar wajib diisi.",
            "invalid": "Field luas_hektar harus berupa angka."
        }
    )

    # Data Tanaman
    nama_tanaman = fields.Str(
        required=True,
        validate=validate.Length(min=2, max=100, error="Nama tanaman harus antara 2 hingga 100 karakter."),
        error_messages={"required": "Field nama_tanaman wajib diisi."}
    )
    varietas = fields.Str(
        load_default="Unggul Lokal",
        validate=validate.Length(min=2, max=100, error="Varietas harus antara 2 hingga 100 karakter.")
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

    @validates("tanggal_tanam")
    def validate_tanggal_tanam(self, value, **kwargs):
        try:
            datetime.strptime(value, "%Y-%m-%d")
        except ValueError:
            raise ValidationError("Format tanggal_tanam tidak valid. Gunakan format YYYY-MM-DD (contoh: 2026-11-25).")
