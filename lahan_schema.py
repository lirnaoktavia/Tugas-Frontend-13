from marshmallow import EXCLUDE, Schema, fields, validate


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
