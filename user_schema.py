from marshmallow import EXCLUDE, Schema, ValidationError, fields, validate, validates


class UserRegisterSchema(Schema):
    class Meta:
        unknown = EXCLUDE

    username = fields.Str(
        required=True,
        validate=[
            validate.Length(min=4, max=30, error="Username harus 4 hingga 30 karakter."),
            validate.Regexp(r'^[a-zA-Z0-9_]+$', error="Username hanya boleh huruf, angka, dan underscore.")
        ]
    )
    email = fields.Email(required=True)
    password = fields.Str(
        required=True,
        load_only=True,
        validate=validate.Length(min=8, error="Password minimal harus 8 karakter.")
    )
    role = fields.Str(
        load_default="user",
        validate=validate.OneOf(["user", "admin"], error="Role hanya 'user' atau 'admin'.")
    )

    @validates("username")
    def validate_reserved(self, value, **kwargs):
        if value.lower() in {"root", "superuser", "system"}:
            raise ValidationError(f"Username '{value}' tidak diperbolehkan.")


class UserLoginSchema(Schema):
    class Meta:
        unknown = EXCLUDE

    username = fields.Str(required=True)
    password = fields.Str(required=True, load_only=True)
