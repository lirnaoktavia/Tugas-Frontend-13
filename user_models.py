import datetime

from werkzeug.security import check_password_hash, generate_password_hash

from app.models.category_product_models import db


class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(30), nullable=False, unique=True)
    email = db.Column(db.String(120), nullable=False, unique=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='user')
    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.datetime.now(datetime.UTC)
    )

    def set_password(self, raw_password):
        self.password_hash = generate_password_hash(raw_password)

    def check_password(self, raw_password):
        return check_password_hash(self.password_hash, raw_password)

    def to_dict(self):
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "role": self.role
        }


class AuditLog(db.Model):
    __tablename__ = 'audit_logs'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    event = db.Column(db.String(50), nullable=False, default='LOGIN_ATTEMPT')
    username = db.Column(db.String(50), nullable=False)
    status = db.Column(db.String(20), nullable=False)  # 'SUCCESS' atau 'FAILED'
    message = db.Column(db.String(255), nullable=False)
    ip_address = db.Column(db.String(45))
    timestamp = db.Column(
        db.DateTime,
        default=lambda: datetime.datetime.now(datetime.UTC)
    )
